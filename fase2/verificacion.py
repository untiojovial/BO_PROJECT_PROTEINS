"""Exhaustive integer-box checks for the joint-record certificate."""

import json
from functools import lru_cache
from itertools import combinations, permutations, product

if __package__:
    from .certificado import choose_query, decision, harm_bounds
else:
    from certificado import choose_query, decision, harm_bounds


@lru_cache(maxsize=None)
def oracle(a, b, delta):
    """Enumerate all free couplings for fully observed arms."""
    return max(sum(y - x > delta for x, y in zip(a, order)) for order in permutations(b))


def completions(arm):
    return product(*(range(low, high + 1) for low, high in arm))


def first_queries_of_minimum_sets(a, b, delta, h):
    """Direct subset search at favourable revealed and adverse hidden endpoints."""
    for size in range(1, len(a) + 1):
        possible = set()
        for subset in combinations(range(len(a)), size):
            local = tuple(hi if i in subset else lo for i, (lo, hi) in enumerate(a))
            transferred = tuple(lo if i in subset else hi for i, (lo, hi) in enumerate(b))
            if oracle(local, transferred, delta) <= h:
                possible.update(subset)
        if possible:
            return possible
    raise AssertionError("Expected an optimistic passing certificate")


def verify():
    counts = dict(boxes_and_margins=0, completion_checks=0, decisions=0, query_checks=0)
    for n, support in [(0, (0,)), (1, (-1, 0, 1)), (2, (-1, 0, 1)), (3, (0, 1))]:
        intervals = [(lo, hi) for lo in support for hi in support if lo <= hi]
        for panel in product(intervals, repeat=2 * n):
            a, b = panel[:n], panel[n:]
            for delta in (-1, 0, 1):
                risks = [oracle(x, y, delta) for x in completions(a) for y in completions(b)]
                lower, upper = min(risks), max(risks)
                assert harm_bounds(a, b, delta) == (lower, upper)
                counts["boxes_and_margins"] += 1
                counts["completion_checks"] += len(risks)
                for h in range(n + 1):
                    expected = "abstain"
                    if upper <= h:
                        expected = "pass"
                    elif lower > h:
                        expected = "reject"
                    assert decision(a, b, delta, h) == expected
                    query = choose_query(a, b, delta, h)
                    if expected == "abstain":
                        assert query in first_queries_of_minimum_sets(a, b, delta, h)
                        assert a[query][0] != a[query][1] or b[query][0] != b[query][1]
                        counts["query_checks"] += 1
                    else:
                        assert query is None
                    counts["decisions"] += 1
    return counts


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are active")
    print(json.dumps(verify(), sort_keys=True))
