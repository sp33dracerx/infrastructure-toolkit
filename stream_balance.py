"""Offline two-stream sensible-duty comparison. Original MIT; no equipment access."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def _duty(stream, hot):
    keys={'mass_flow_kg_s','cp_kj_kg_k','in_c','out_c','properties_note'}
    if not isinstance(stream,dict) or set(stream)!=keys:
        raise ValueError('invalid stream schema')
    mass=finite(stream['mass_flow_kg_s'],'mass_flow_kg_s',allow_zero=True)
    cp=finite(stream['cp_kj_kg_k'],'cp_kj_kg_k')
    note=stream['properties_note']
    if not isinstance(note,str) or not note.strip() or len(note)>2000 or any(ord(c)<32 or ord(c)==127 for c in note):
        raise ValueError('invalid property note')
    temperatures=[]
    for key in ('in_c','out_c'):
        value=stream[key]
        if type(value) not in (int,float):
            raise ValueError('invalid Celsius temperature')
        try:
            value=float(value)
        except OverflowError:
            raise ValueError('temperature exceeds range') from None
        if not math.isfinite(value) or value < -273.15:
            raise ValueError('invalid Celsius temperature')
        temperatures.append(value)
    inlet,outlet=temperatures
    delta=inlet-outlet if hot else outlet-inlet
    if not math.isfinite(delta) or delta<0:
        raise ValueError('hot must cool and cold must warm, or remain equal')
    # Explicit zero states avoid meaningless intermediate overflow.
    if mass==0 or delta==0:
        return 0.0
    capacity=mass*cp
    heat=capacity*delta
    if any(not math.isfinite(x) or x<=0 for x in (capacity,heat)):
        raise ValueError('duty exceeds finite positive range')
    return heat


def calculate(document):
    if not isinstance(document,dict) or set(document)!={'hot','cold','tolerance_kw'}:
        raise ValueError('invalid balance schema')
    tolerance=finite(document['tolerance_kw'],'tolerance_kw',allow_zero=True)
    hot=_duty(document['hot'],True)
    cold=_duty(document['cold'],False)
    residual=hot-cold
    return dict(schema_version=1,hot_heat_kw=hot,cold_heat_kw=cold,
                residual_kw=residual,tolerance_kw=tolerance,
                within_tolerance=abs(residual)<=tolerance,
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
        parser.exit(2,'error: invalid or unreadable stream balance\n')
    print(json.dumps(result,sort_keys=True,allow_nan=False))
    return 0


if __name__=='__main__':
    sys.exit(main())
