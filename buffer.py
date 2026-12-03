"""Exact discrete cyclic scheduling screen. Integer mass per slot."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    delivered: int
    shortfall: int
    cut_slots: tuple


def deficits(arrivals, service):
    a, s = tuple(arrivals), tuple(service)
    if not a or len(a) != len(s):
        raise ValueError("need two nonempty vectors of the same length")
    if any(type(v) is not int or v < 0 for v in a+s):
        raise ValueError("use nonnegative integers with consistent mass units")
    return sum(a), tuple(x-y for x,y in zip(a,s))


def optimal(arrivals, service, capacity):
    total, d = deficits(arrivals, service)
    if type(capacity) is not int or capacity < 0:
        raise ValueError("capacity must be a nonnegative integer")
    best, best_slots = -1, ()
    for first in (0, 1):
        scores = {first: first*d[0]}
        back = []
        for v in d[1:]:
            new, prev = {}, {}
            for y in (0, 1):
                new[y], prev[y] = max((score+y*v-capacity*(x==1 and y==0),x)
                                      for x,score in scores.items())
            scores = new
            back.append(prev)
        value, y = max((score-capacity*(last==1 and first==0),last)
                       for last,score in scores.items())
        if value > best:
            best = value
            path = [y]
            for prev in reversed(back):
                y = prev[y]
                path.append(y)
            best_slots = tuple(i for i,x in enumerate(reversed(path)) if x)
    return Result(total-best,best,best_slots)


def minimum_full_buffer(arrivals, service):
    _, d = deficits(arrivals, service)
    whole = sum(d)
    if whole > 0:
        return None
    high = low = high_end = low_end = 0
    for v in d:
        high_end = max(0,high_end+v)
        low_end = min(0,low_end+v)
        high = max(high,high_end)
        low = min(low,low_end)
    return max(high,whole-low)


if __name__ == "__main__":
    a = [5]*8
    for name,s in [('clustered',[0]*4+[10]*4),('alternating',[0,10]*4),
                   ('two gaps',[0,0,10,10]*2)]:
        print(name,'B_min=',minimum_full_buffer(a,s),'at B=5:',optimal(a,s,5))
