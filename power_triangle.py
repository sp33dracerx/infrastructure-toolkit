"""Offline sinusoidal load power triangle. Original MIT; no equipment access."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def calculate(document):
    keys={'real_kw','displacement_pf','reactive_direction','sinusoidal'}
    if not isinstance(document,dict) or set(document)!=keys:
        raise ValueError('invalid power schema')
    if document['sinusoidal'] is not True:
        raise ValueError('explicit sinusoidal assumption required')
    direction=document['reactive_direction']
    if not isinstance(direction,str) or direction not in ('leading','lagging'):
        raise ValueError('explicit reactive direction required')
    power=finite(document['real_kw'],'real_kw',allow_zero=True)
    pf=finite(document['displacement_pf'],'displacement_pf')
    if pf>1:
        raise ValueError('displacement_pf must be in (0,1]')
    apparent=power/pf
    # Factored form avoids cancellation from subtracting squared powers.
    reactive=apparent*math.sqrt((1-pf)*(1+pf))
    if not math.isfinite(apparent) or not math.isfinite(reactive) or (power>0 and (apparent<=0 or (pf<1 and reactive<=0))):
        raise ValueError('result exceeds finite calculation range')
    angle=math.degrees(math.acos(pf)) if power>0 else None
    if direction=='leading':
        reactive=-reactive if reactive else 0.0
        angle=-angle if angle else angle
    return dict(schema_version=1,real_kw=power,apparent_kva=apparent,
                reactive_kvar=reactive,phase_angle_deg_assumed=angle,
                displacement_pf_assumed=pf,reactive_direction_assumed=direction,
                zero_load=power==0,power_factor_inferred=False,
                measurement_verified=False,equipment_access=False)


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
        parser.exit(2,'error: invalid or unreadable power triangle\n')
    print(json.dumps(result,sort_keys=True,allow_nan=False))
    return 0


if __name__=='__main__':
    sys.exit(main())
