"""Independent trace audit and fixed-service-slot SQ design screen, NOT candidate RTL evidence."""
import argparse
from collections import Counter, deque
import gzip
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def stats(values):
    values = sorted(values)
    assert values
    n = len(values)
    return dict(count=n, mean=sum(values)/n, max=values[-1],
                **{f'p{p}':values[(p*n+99)//100-1] for p in (50,95,99)},
                histogram=dict(sorted(Counter(values).items())))


def observed(rows):
    queues = [deque() for _ in range(4)]
    producers = [deque() for _ in range(4)]
    requests = {}
    for row in rows:
        k = row['k']
        for h,t in row['gen']:
            assert t not in requests
            requests[t] = dict(source=h,tag=t,generation=k,head_low=0,head_other=0,
                               nonhead_low=0,nonhead_other=0,predecessor_fires=0)
            producers[h].append(t)
        for h in (1,2,3):
            assert len(queues[h]) == row['occ'][h]
            assert (queues[h][0] if queues[h] else None) == row['heads'][h]
            assert len(producers[h]) == row['pending'][h]
            for index,t in enumerate(queues[h]):
                r = requests[t]
                assert row['fire'] == 1
                src = row['src']
                if not index and src == h:
                    continue
                if index and src == h:
                    r['predecessor_fires'] += 1
                else:
                    r[('nonhead_' if index else 'head_')+('low' if src == 0 else 'other')] += 1
        if row['fire'] and row['src'] != 0:
            t = queues[row['src']].popleft()
            assert t == row['tag']
            requests[t]['fire'] = k
        for h,t in row['acc']:
            if h:
                assert row['in_ready'] >> h & 1 and row['occ'][h] < 16
                assert producers[h].popleft() == t
                requests[t]['acceptance'] = k
                queues[h].append(t)
    assert all(not q for q in queues+producers)
    for r in requests.values():
        r['g2a'] = r['acceptance']-r['generation']
        r['a2f'] = r['fire']-r['acceptance']
        r['g2f'] = r['fire']-r['generation']
        assert r['g2f'] == r['g2a']+r['head_low']+r['head_other']+r['nonhead_low']+r['nonhead_other']+r['predecessor_fires']+1
    return requests


def shadow(rows, requests, quantum, pointer):
    """Same observed High slots and sparse admissions; persistent RR source turn across visits.

    This intentionally isolates in-class order. It does NOT model training, new classification,
    a synthesizable implementation, or any claim of five-policy RTL performance.
    """
    assert quantum in (1,2) and pointer in (1,2,3)
    queues = [deque() for _ in range(4)]
    used, finished, peak = 0, {}, [0]*4
    for row in rows:
        k = row['k']
        chosen = None
        if row['ctx']['charged'] and row['ctx']['charged'][0] == 'High':
            assert row['fire'] == 1
            choices = [1+(pointer-1+i)%3 for i in range(3)]
            chosen = next((h for h in choices if queues[h]),None)
            assert chosen is not None, 'observed High slot unavailable in shadow'
            if chosen != pointer:
                used = 0
            t = queues[chosen].popleft()
            assert t not in finished
            finished[t] = k
            used += 1
        # Ready is pre-edge: same-edge pop does not permit an otherwise-full admission.
        for h,t in row['acc']:
            if h:
                pre = len(queues[h])+int(chosen == h)
                assert pre < 16, 'fixed-admission assumption invalid: shadow FIFO full'
                queues[h].append(t)
                peak[h] = max(peak[h],len(queues[h]))
        if chosen is not None:
            if used == quantum or not queues[chosen]:
                pointer,used = 1+chosen%3,0
            else:
                pointer = chosen
    assert set(finished) == set(requests) and all(not q for q in queues)
    assert sum(finished.values()) == sum(r['fire'] for r in requests.values()), 'slot-sum invariant failed'
    result = dict(quantum=quantum, fifo_peak=peak, pooled=stats([f-requests[t]['generation'] for t,f in finished.items()]),
                  per_source={h:stats([f-requests[t]['generation'] for t,f in finished.items() if requests[t]['source']==h]) for h in (1,2,3)})
    return result


def audit(run,output):
    summary = json.loads((run/'summary.json').read_text())
    assert summary['overall'] == 'PASS' and not summary['sim_build_relaxations']
    for step in summary['steps']:
        assert step['status'] == 'PASS'
        if 'exit_codes' in step:
            assert step['exit_codes'] and all(v == 0 for v in step['exit_codes'].values())
        if 'junit' in step:
            xml = ET.parse(run/step['junit'])
            cases = xml.findall('.//testcase')
            assert cases and not xml.findall('.//failure') and not xml.findall('.//error') and not xml.findall('.//skipped')
    assert json.loads((run/'source_hashes_before.json').read_text()) == json.loads((run/'source_hashes_after.json').read_text())
    output.mkdir(parents=True,exist_ok=False)
    results,inputs = [],[]
    for policy in range(3):
        files = list((run/'results').glob(f'cocotb_msq_p{policy}_w*_seed509__main_sq_diagnosis.json'))
        assert len(files) == 1
        path = files[0]
        diag = json.loads(path.read_text())
        metrics_path = path.with_name(path.name.replace('main_sq_diagnosis.json','hog_sparse_metrics.json'))
        metrics = json.loads(metrics_path.read_text())
        root = Path(__file__).resolve().parents[3]
        old_scope,old_id = ('HS-pilot','20261022T034155Z_369') if diag['window']==256 else ('HS-main','20261022T034507Z_311')
        original_path = root/'artifacts/implementation'/old_scope/old_id/'results'/f"cocotb_hs_p{policy}_w{diag['window']}_seed509__hog_sparse_metrics.json"
        original = json.loads(original_path.read_text())
        volatile = ('active_wall_s','total_wall_s','peak_rss_kib')
        assert {k:v for k,v in metrics.items() if k not in volatile} == {k:v for k,v in original.items() if k not in volatile}
        assert diag['trace_sha256'] == metrics['trace_sha256']
        trace = path.with_name(path.name.replace('main_sq_diagnosis.json','main_sq_trace.jsonl.gz'))
        with gzip.open(trace,'rb') as f:
            raw = f.read()
        assert hashlib.sha256(raw).hexdigest() == diag['trace']['sha256_uncompressed']
        rows = [json.loads(line) for line in raw.splitlines()]
        assert len(rows) == diag['trace']['rows'] == diag['trace_end']-diag['b_start']
        assert [r['k'] for r in rows] == list(range(diag['b_start'],diag['trace_end']))
        req = observed(rows)
        bytag = {r['tag']:r for r in diag['per_request']}
        assert set(req) == set(bytag) and len(req) == 2400
        for t,r in req.items():
            native = bytag[t]
            assert all(r[k] == native[k] for k in ('source','generation','acceptance','fire'))
            assert r['head_low'] == native['head_fires_heavy']
            assert r['head_other'] == native['head_fires_other_sparse']
            assert r['nonhead_low'] == native['nonhead_fires_heavy']
            assert r['nonhead_other'] == native['nonhead_fires_other_sparse']
            assert r['predecessor_fires'] == native['nonhead_fires_same_source']
        quant = stats([r['g2f'] for r in req.values()])
        assert quant['p99'] == diag['direct_g2f_p99_nearest_rank']
        assert {int(k):v for k,v in diag['pooled']['generation_to_fire']['histogram'].items()} == quant['histogram']
        tail = [r for r in req.values() if r['g2f'] >= quant['p99']]
        result = dict(policy=diag['policy'],actual_rtl=dict(pooled=quant,per_source={h:stats([r['g2f'] for r in req.values() if r['source']==h]) for h in (1,2,3)}),
                      tail_requests=len(tail),tail_components={k:sum(r[k] for r in tail) for k in ('g2a','head_low','head_other','nonhead_low','nonhead_other','predecessor_fires','g2f')},
                      representative_tail=sorted(tail,key=lambda r:(-r['g2f'],r['tag']))[:8])
        if policy == 2:
            assert all(r['ctx']['classes'] == ['L','H','H','H'] for r in rows), 'fixed-class screen invalid'
            assert all(r['ctx']['charged'][0] == ('Low' if r['src'] == 0 else 'High') for r in rows)
            result['software_fixed_slot_screen'] = [dict(initial_pointer=p,**shadow(rows,req,q,p)) for q in (1,2) for p in (1,2,3)]
        results.append(result)
        inputs.extend(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in (path,trace,metrics_path,original_path))
    out = dict(status='PASS',scope=summary['scope'],run_id=summary['run_id'],inputs=inputs,results=results,
               boundary='Actual RTL trace audit; SQ shadows are offline order-only design screens, NOT SQ RTL simulations.')
    (output/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',run_id=summary['run_id'],rtl_runs=len(results))))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',required=True,type=Path)
    ap.add_argument('--output',required=True,type=Path)
    args = ap.parse_args()
    audit(args.run,args.output)
