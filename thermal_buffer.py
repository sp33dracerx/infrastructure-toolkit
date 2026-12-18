"""Offline constant-property sensible thermal buffer. Original MIT."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def calculate(document):
    keys={'volume_m3','density_kg_m3','cp_kj_kg_k','delta_t_k','usable_fraction','thermal_duty_kw','properties_note'}
    if not isinstance(document,dict) or set(document)!=keys:
        raise ValueError('invalid thermal buffer schema')
    values={key:finite(document[key],key,allow_zero=key in ('volume_m3','usable_fraction'))
            for key in keys-{'properties_note'}}
    if values['usable_fraction']>1:
        raise ValueError('usable fraction must be in [0,1]')
    note=document['properties_note']
    if not isinstance(note,str) or not note.strip() or len(note)>2000:
        raise ValueError('properties note required')
    mass=values['volume_m3']*values['density_kg_m3']
    capacity=values['cp_kj_kg_k']*values['delta_t_k']
    gross=mass*capacity
    usable=gross*values['usable_fraction']
    kwh=usable/3600
    seconds=usable/values['thermal_duty_kw']
    checks=((mass,values['volume_m3']>0),(capacity,True),(gross,values['volume_m3']>0))
    checks+=tuple((x,values['volume_m3']>0 and values['usable_fraction']>0) for x in (usable,kwh,seconds))
    if any(not math.isfinite(x) or x<0 or (nonzero and x==0) for x,nonzero in checks):
        raise ValueError('result exceeds finite range or underflows')
    return dict(schema_version=1,mass_kg=mass,gross_energy_kj=gross,usable_energy_kj=usable,
                usable_energy_kwh=kwh,runtime_seconds=seconds,properties_note=note.strip(),
                properties_verified=False,model_applicability_verified=False,equipment_access=False)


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
        parser.exit(2,'error: invalid or unreadable thermal buffer\n')
    print(json.dumps(result,sort_keys=True,allow_nan=False))
    return 0


if __name__=='__main__':
    sys.exit(main())
