"""Offline sampled sensible thermal-buffer energy accounting. Original MIT."""
import argparse
import json
import math
import sys
from cooling import finite
from thermal_buffer import calculate
from readiness import MAX_INPUT_BYTES, _unique_object


def evaluate(document):
    if not isinstance(document,dict) or set(document)!={'storage','timestep_seconds','duties_kw'}:
        raise ValueError('invalid profile schema')
    storage=document['storage']
    keys={'volume_m3','density_kg_m3','cp_kj_kg_k','delta_t_k','usable_fraction','properties_note'}
    if not isinstance(storage,dict) or set(storage)!=keys:
        raise ValueError('invalid storage schema')
    budget=calculate(dict(storage,thermal_duty_kw=1))['usable_energy_kj']
    step=finite(document['timestep_seconds'],'timestep_seconds')
    duties=document['duties_kw']
    if not isinstance(duties,list) or not 1<=len(duties)<=1000:
        raise ValueError('provide 1 to 1000 duty samples')
    rows=[]
    demands=[]
    cumulative=0.0
    remaining=budget
    depletion=dict(index=None,start_seconds=0,end_seconds=0) if budget==0 else None
    for i,duty in enumerate(duties):
        duty=finite(duty,'duty_kw',allow_zero=True)
        start=i*step
        end=(i+1)*step
        demand=duty*step
        if not all(math.isfinite(x) for x in (start,end,demand)) or end<=start or (duty>0 and demand==0):
            raise ValueError('sample exceeds numerical range')
        demands.append(demand)
        try:
            total=math.fsum(demands)
        except OverflowError:
            raise ValueError('sum exceeds numerical range') from None
        if not math.isfinite(total) or (demand>0 and total<=cumulative):
            raise ValueError('cumulative demand loses numerical resolution')
        covered=min(remaining,demand)
        uncovered=demand-covered
        if depletion is None and demand>=remaining:
            depletion=dict(index=i,start_seconds=start,end_seconds=end)
        next_remaining=max(budget-total,0.0)
        if covered>0 and next_remaining>=remaining:
            raise ValueError('remaining energy loses numerical resolution')
        remaining=next_remaining
        rows.append(dict(index=i,start_seconds=start,end_seconds=end,requested_energy_kj=demand,
                         cumulative_requested_energy_kj=total,covered_energy_kj=covered,
                         uncovered_energy_kj=uncovered,remaining_energy_kj=remaining))
        cumulative=total
    return dict(schema_version=1,initial_energy_kj=budget,requested_energy_kj=cumulative,
                first_depletion_interval=depletion,energy_covered=all(r['uncovered_energy_kj']==0 for r in rows),
                rows=rows,model_applicability_verified=False,equipment_access=False)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document',help='local UTF-8 JSON, maximum4MiB')
    args=parser.parse_args(argv)
    try:
        with open(args.document,'rb') as stream:
            raw=stream.read(MAX_INPUT_BYTES+1)
        if len(raw)>MAX_INPUT_BYTES:
            raise ValueError('input limit')
        result=evaluate(json.loads(raw.decode('utf-8'),object_pairs_hook=_unique_object))
    except (OSError,ValueError,RecursionError):
        parser.exit(2,'error: invalid or unreadable thermal profile\n')
    print(json.dumps(result,sort_keys=True,allow_nan=False))
    return 0


if __name__=='__main__':
    sys.exit(main())
