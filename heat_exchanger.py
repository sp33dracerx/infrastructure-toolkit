"""Offline ideal sensible exchanger terminal LMTD and UA. Original MIT."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def calculate(document):
    """Calculate terminal differences and Q/LMTD; no physical validation."""
    keys={'arrangement','hot_in_c','hot_out_c','cold_in_c','cold_out_c','heat_kw'}
    if not isinstance(document,dict) or set(document)!=keys:
        raise ValueError('invalid exchanger schema')
    layout=document['arrangement']
    if not isinstance(layout,str) or layout not in ('parallel','counterflow'):
        raise ValueError('expected parallel or counterflow')
    temperatures=[]
    for key in ('hot_in_c','hot_out_c','cold_in_c','cold_out_c'):
        value=document[key]
        if type(value) not in (int,float):
            raise ValueError('temperature must be finite Celsius')
        try:
            value=float(value)
        except OverflowError:
            raise ValueError('temperature exceeds range') from None
        if not math.isfinite(value) or value < -273.15:
            raise ValueError('temperature below absolute zero or nonfinite')
        temperatures.append(value)
    hi,ho,ci,co=temperatures
    heat=finite(document['heat_kw'],'heat_kw')
    if hi<=ho or co<=ci:
        raise ValueError('sensible streams require hot cooling and cold warming')
    ends=[hi-co,ho-ci] if layout=='counterflow' else [hi-ci,ho-co]
    if any(not math.isfinite(x) or x<=0 for x in ends):
        raise ValueError('positive terminal approaches required')
    lo,high=sorted(ends)
    if lo==high:
        lmtd=lo
    else:
        relative=(high-lo)/lo
        if relative<=1:
            lmtd=lo*(relative/math.log1p(relative))
        else:
            lmtd=(high-lo)/(math.log(high)-math.log(lo))
    ua=heat/lmtd
    if any(not math.isfinite(x) or x<=0 for x in (lmtd,ua)):
        raise ValueError('result exceeds finite positive calculation range')
    return dict(schema_version=1,arrangement=layout,terminal_differences_k=ends,
                lmtd_k=lmtd,heat_kw=heat,ua_kw_per_k=ua,
                physical_validity_verified=False,equipment_access=False)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document',help='local UTF-8 JSON, maximum4MiB')
    args=parser.parse_args(argv)
    try:
        with open(args.document,'rb') as stream:
            raw=stream.read(MAX_INPUT_BYTES+1)
        if len(raw)>MAX_INPUT_BYTES:
            raise ValueError('input limit')
        result=calculate(json.loads(raw.decode('utf-8'),object_pairs_hook=_unique_object))
    except (OSError,ValueError,RecursionError):
        parser.exit(2,'error: invalid or unreadable exchanger scenario\n')
    print(json.dumps(result,sort_keys=True,allow_nan=False))
    return 0


if __name__=='__main__':
    sys.exit(main())
