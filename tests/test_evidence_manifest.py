import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import evidence_manifest as em

ABC = 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'


def manifest(path='a.txt', digest=ABC):
    return {'files': [{'path': path, 'sha256': digest}]}


@unittest.skipUnless(os.name == 'posix', 'POSIX evidence-file contract')
class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root/'a.txt').write_bytes(b'abc')

    def test_known_digest_binary_empty_and_no_mutation(self):
        (self.root/'empty').write_bytes(b'')
        (self.root/'binary').write_bytes(bytes(range(256)))
        p = {'files': [manifest()['files'][0], {'path':'empty','sha256':hashlib.sha256(b'').hexdigest()},
                        {'path':'binary','sha256':hashlib.sha256(bytes(range(256))).hexdigest()}]}
        before = copy.deepcopy(p)
        r = em.verify(p,self.root)
        self.assertTrue(r['all_match']); self.assertEqual(r['bytes_read'],259)
        self.assertEqual([x['path'] for x in r['files']],['a.txt','binary','empty'])
        self.assertFalse(r['manifest_authenticated']); self.assertFalse(r['evidence_truth_verified'])
        self.assertEqual(p,before); self.assertEqual((self.root/'a.txt').read_bytes(),b'abc')

    def test_missing_mismatch_and_nested_paths(self):
        (self.root/'nested').mkdir(); (self.root/'nested'/'b').write_bytes(b'abc')
        p = {'files':[manifest('missing/leaf')['files'][0],manifest('a.txt','0'*64)['files'][0],manifest('nested/b')['files'][0]]}
        r = em.verify(p,self.root)
        self.assertEqual([x['state'] for x in r['files']],['mismatch','missing','match'])
        self.assertIsNone(r['files'][1]['actual_sha256']); self.assertIsNone(r['files'][1]['bytes_read'])
        self.assertFalse(r['all_match'])

    def test_invalid_manifest_precedes_file_access(self):
        bad = [None,{}, {'files':[]}, {'files':[{}]}, {'files':manifest()['files']*2}]
        bad += [manifest(p) for p in ('/a','../a','a/../b','a//b','./a','a/','a:b','a\\b','a b','a'*65,'a/'*16+'b')]
        bad += [manifest(digest=d) for d in ('x'*64,ABC.upper(),None)]
        with patch.object(em.os,'open') as opened:
            for p in bad:
                with self.subTest(p=p), self.assertRaises(ValueError): em.verify(p,self.root)
            opened.assert_not_called()

    def test_symlink_components_and_nonregular_files_rejected(self):
        (self.root/'link').symlink_to(self.root/'a.txt')
        (self.root/'dirlink').symlink_to(self.root,target_is_directory=True)
        (self.root/'directory').mkdir(); os.mkfifo(self.root/'fifo')
        for path in ('link','dirlink/a.txt','directory','fifo'):
            with self.subTest(path=path), self.assertRaises((OSError,ValueError)):
                em.verify(manifest(path),self.root)

    def test_file_and_total_budgets(self):
        with patch.object(em,'MAX_FILE_BYTES',3): self.assertTrue(em.verify(manifest(),self.root)['all_match'])
        with patch.object(em,'MAX_FILE_BYTES',2), self.assertRaises(ValueError): em.verify(manifest(),self.root)
        (self.root/'b').write_bytes(b'abc')
        with patch.object(em,'MAX_TOTAL_BYTES',5), self.assertRaises(ValueError):
            em.verify({'files':[manifest()['files'][0],manifest('b')['files'][0]]},self.root)

    def test_mutation_detected_and_descriptors_closed(self):
        original_read = os.read
        original_open = os.open
        descriptors = []
        mutated = False
        def opened(*args,**kwargs):
            fd=original_open(*args,**kwargs); descriptors.append(fd); return fd
        def changed(fd,size):
            nonlocal mutated
            data=original_read(fd,size)
            if data and not mutated:
                mutated = True
                with (self.root/'a.txt').open('ab') as f: f.write(b'x')
            return data
        # A wrapped open must remain marked as supporting dir_fd for this injection.
        with patch.object(em.os,'open',opened), patch.object(em.os,'supports_dir_fd',{opened}), patch.object(em.os,'read',changed):
            with self.assertRaises(ValueError): em.verify(manifest(),self.root)
        for fd in descriptors:
            with self.assertRaises(OSError): os.fstat(fd)

    def test_unsupported_platform_fails_explicitly(self):
        with patch.object(em.os,'supports_dir_fd',set()), self.assertRaises(ValueError): em.verify(manifest(),self.root)

    def test_actual_cli_exit_codes_and_no_partial_error_output(self):
        path=self.root/'manifest.json'; script=Path(em.__file__).resolve()
        for raw,code in [(json.dumps(manifest()).encode(),0),(json.dumps(manifest('absent')).encode(),1),
                         (json.dumps(manifest(digest='0'*64)).encode(),1),(b'{"files":[],"files":[]}',2),
                         (json.dumps(manifest('fifo')).encode(),2),(b'\xff',2)]:
            if b'fifo' in raw and not (self.root/'fifo').exists(): os.mkfifo(self.root/'fifo')
            path.write_bytes(raw)
            r=subprocess.run([sys.executable,str(script),str(path),str(self.root)],capture_output=True,text=True,timeout=5)
            self.assertEqual(r.returncode,code,r.stderr); self.assertEqual(path.read_bytes(),raw)
            self.assertNotIn('Traceback',r.stderr)
            if code==2: self.assertEqual(r.stdout,'')
            else: self.assertEqual(json.loads(r.stdout)['all_match'],code==0)


if __name__ == '__main__': unittest.main()
