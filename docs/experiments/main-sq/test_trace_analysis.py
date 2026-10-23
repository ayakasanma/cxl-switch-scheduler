"""Independent hand-derived controls for the offline trace audit/design screen."""
from collections import deque
from copy import deepcopy
import unittest

from analyze_trace import observed, shadow, stats


def simultaneous():
    queues = [deque() for _ in range(4)]
    pending = [deque() for _ in range(4)]
    rows = []
    sources = [0,1,2,3,1,2,3,1,2,3]
    for k,source in enumerate(sources):
        gen = [[h,10*h+i] for h in (1,2,3) for i in range(3)] if k==0 else []
        for h,t in gen:
            pending[h].append(t)
        acc = [[h,pending[h][0]] for h in (1,2,3) if pending[h]]
        row = dict(k=k,gen=gen,occ=[16 if k==0 else 15]+[len(queues[h]) for h in (1,2,3)],
                   pending=[1]+[len(pending[h]) for h in (1,2,3)],
                   heads=[999]+[queues[h][0] if queues[h] else None for h in (1,2,3)],
                   src=source,tag=queues[source][0] if source else 999,fire=1,acc=acc,in_ready=14,
                   ctx=dict(charged=['High',k-1] if source else ['Low',0]))
        rows.append(row)
        if source:
            queues[source].popleft()
        for h,t in acc:
            assert pending[h].popleft()==t
            queues[h].append(t)
    return rows


class TraceControls(unittest.TestCase):
    def test_simultaneous_generation_same_complete_histogram(self):
        rows = simultaneous()
        requests = observed(rows)
        self.assertEqual(stats([r['g2f'] for r in requests.values()]),stats(list(range(1,10))))
        for q in (1,2):
            for p in (1,2,3):
                with self.subTest(quantum=q,pointer=p):
                    result = shadow(rows,requests,q,p)
                    self.assertEqual(result['pooled'],stats(list(range(1,10))))
                    self.assertEqual([r['count'] for r in result['per_source'].values()],[3,3,3])

    def test_rejects_corrupt_heads_and_incomplete_population(self):
        for mutation in ('head','end'):
            with self.subTest(mutation=mutation):
                rows = deepcopy(simultaneous())
                if mutation=='head':
                    rows[1]['heads'][1]=999
                else:
                    rows.pop()
                with self.assertRaises(AssertionError):
                    observed(rows)

    def test_exact_nearest_rank(self):
        self.assertEqual(stats(list(range(100)))['p99'],98)
        self.assertEqual(stats([7])['p99'],7)


if __name__=='__main__':
    unittest.main()
