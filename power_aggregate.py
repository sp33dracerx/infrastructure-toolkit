"""Offline common-reference sinusoidal import-load aggregation. Original MIT."""
import argparse
import json
import math
import re
import sys
from power_triangle import calculate
from readiness import MAX_INPUT_BYTES, _unique_object


def aggregate(document):
    required={'common_reference','sinusoidal','loads'}
    if not isinstance(document,dict) or set(document) not in (required,required|{'expected_load_ids'}):
        raise ValueError('invalid aggregation schema')
    if document['common_reference'] is not True or document['sinusoidal'] is not True:
        raise ValueError('explicit common-reference sinusoidal assumptions required')
    loads=document['loads']
    coverage='expected_load_ids' in document
    expected=None
    if coverage:
        values=document['expected_load_ids']
        if (not isinstance(values,list) or not 1<=len(values)<=1000
                or any(not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',x) for x in values)
                or len(set(values))!=len(values)):
            raise ValueError('invalid expected load ids')
        expected=set(values)
    if not isinstance(loads,list) or not (0 if coverage else 1)<=len(loads)<=1000:
        raise ValueError('provide 1 to 1000 loads')
    rows=[]
    seen=set()
    for load in loads:
        if not isinstance(load,dict) or set(load)!={'id','real_kw','displacement_pf','reactive_direction'}:
            raise ValueError('invalid load schema')
        identifier=load['id']
        if not isinstance(identifier,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',identifier) or identifier in seen:
            raise ValueError('invalid or duplicate load id')
        if coverage and identifier not in expected:
            raise ValueError('load id outside declared universe')
        seen.add(identifier)
        result=calculate(dict(real_kw=load['real_kw'],displacement_pf=load['displacement_pf'],
                              reactive_direction=load['reactive_direction'],sinusoidal=True))
        rows.append(dict(id=identifier,**{key:result[key] for key in ('real_kw','reactive_kvar','apparent_kva')}))
    rows.sort(key=lambda row:row['id'])
    try:
        power=math.fsum(row['real_kw'] for row in rows)
        reactive=math.fsum(row['reactive_kvar'] for row in rows)
        scalar=math.fsum(row['apparent_kva'] for row in rows)
    except OverflowError:
        raise ValueError('sum exceeds finite range') from None
    apparent=math.hypot(power,reactive)
    if not all(math.isfinite(x) for x in (power,reactive,scalar,apparent)):
        raise ValueError('aggregation exceeds finite range')
    pf=power/apparent if apparent else None
    if pf is not None and not 0<pf<=1:
        raise ValueError('aggregate power factor exceeds calculation range')
    direction='zero' if not apparent else 'lagging' if reactive>0 else 'leading' if reactive<0 else 'unity'
    result=dict(schema_version=1,loads=rows,real_kw=power,reactive_kvar=reactive,
                apparent_kva=apparent,scalar_sum_kva=scalar,displacement_pf_model=pf,
                net_reactive_direction=direction,measurement_verified=False,
                assumptions_verified=False,equipment_access=False)
    if coverage:
        missing=sorted(expected-seen)
        result.update(coverage_complete=not missing,missing_load_ids=missing,
                      expected_load_count=len(expected),included_load_count=len(rows))
        for key in ('real_kw','reactive_kvar','apparent_kva','scalar_sum_kva',
                    'displacement_pf_model','net_reactive_direction'):
            result['included_'+key]=result[key] if rows else None
            if missing:
                result[key]=None
    return result


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document',help='local UTF-8 JSON, maximum4MiB')
    args=parser.parse_args(argv)
    try:
        with open(args.document,'rb') as stream:
            raw=stream.read(MAX_INPUT_BYTES+1)
        if len(raw)>MAX_INPUT_BYTES:
            raise ValueError('input limit')
        result=aggregate(json.loads(raw.decode('utf-8'),object_pairs_hook=_unique_object))
    except (OSError,ValueError,RecursionError):
        parser.exit(2,'error: invalid or unreadable power aggregation\n')
    print(json.dumps(result,sort_keys=True,allow_nan=False))
    return 0


if __name__=='__main__':
    sys.exit(main())
