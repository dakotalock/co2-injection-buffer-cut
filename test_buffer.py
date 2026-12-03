import itertools
import random
import unittest
from buffer import minimum_full_buffer, optimal


def inventory_oracle(a, s, b):
    """Independent enumeration of physical inventory transitions."""
    best = 0
    for start in range(b+1):
        states = {start: 0}
        for ai, si in zip(a,s):
            new = {}
            for stock, delivered in states.items():
                for accepted in range(ai+1):
                    for outflow in range(min(si,stock+accepted)+1):
                        end = stock+accepted-outflow
                        if end <= b:
                            new[end] = max(new.get(end,-1),delivered+outflow)
            states = new
        best = max(best,states.get(start,0))
    return best


class Schedule(unittest.TestCase):
    def test_order_and_multiple_windows(self):
        for s, minimum, delivery in [([0]*4+[10]*4,20,25),([0,10]*4,5,40),
                                     ([0,0,10,10]*2,10,30)]:
            self.assertEqual(minimum_full_buffer([5]*8,s),minimum)
            self.assertEqual(optimal([5]*8,s,5).delivered,delivery)

    def test_capacity_deficit(self):
        self.assertIsNone(minimum_full_buffer([5,5],[3,3]))
        self.assertEqual(optimal([5,5],[3,3],999).shortfall,4)

    def test_wrapping_and_single_slot(self):
        self.assertEqual(minimum_full_buffer([5]*4,[0,10,10,0]),10)
        self.assertEqual(optimal([5],[3],7).delivered,3)
        self.assertEqual(optimal([1],[3],0).delivered,1)

    def test_against_inventory_oracle(self):
        rng=random.Random(314)
        for _ in range(250):
            n=rng.randint(1,7)
            a=[rng.randrange(5) for _ in range(n)]
            s=[rng.randrange(5) for _ in range(n)]
            b=rng.randrange(5)
            got=optimal(a,s,b)
            self.assertEqual(got.delivered,inventory_oracle(a,s,b))
            S=set(got.cut_slots)
            self.assertEqual(got.shortfall,
                             sum(a[i]-s[i] for i in S)-b*sum((i+1)%n not in S for i in S))
            minimum=minimum_full_buffer(a,s)
            if minimum is not None:
                self.assertEqual(optimal(a,s,minimum).shortfall,0)
                if minimum:
                    self.assertGreater(optimal(a,s,minimum-1).shortfall,0)

    def test_worst_outage_order(self):
        for n in range(1,7):
            for k in range(n+1):
                for b in range(7):
                    worst=0
                    for off in itertools.combinations(range(n),k):
                        s=[0 if i in off else 4 for i in range(n)]
                        worst=max(worst,optimal([2]*n,s,b).shortfall)
                    self.assertEqual(worst,max(0,2*n-4*(n-k),2*k-b))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            optimal([],[],0)
        with self.assertRaises(ValueError):
            optimal([1],[2],-1)


if __name__ == "__main__":
    unittest.main()
