"""Finite-panel certificates for strict excess loss B - A under free coupling.

Adapted from the free-coupling thresholds and optimistic cut rule of PRISM-BO
(untiojovial/BO-Lifosomal-Illness, c09dca94eb0fd9a608880b5205640cb9fe0617aa).
Here a query purchases both entries of one record for one unit of cost.
"""

from collections.abc import Sequence

Interval = tuple[int, int]
Arm = Sequence[Interval]


def _max_harm(local: list[int], transferred: list[int], delta: int) -> int:
    """Match each ascending B to the smallest unmatched A whenever possible."""
    local.sort()
    matched = 0
    for value in sorted(transferred):
        if value - delta > local[matched]:
            matched += 1
    return matched


def harm_bounds(a: Arm, b: Arm, delta: int) -> tuple[int, int]:
    """Sharp min and max of the maximal harm count over the interval box."""
    if len(a) != len(b):
        raise ValueError("Both arms must contain the same number of records")
    if type(delta) is not int:
        raise ValueError("delta must be an integer")
    for arm in (a, b):
        for low, high in arm:
            if type(low) is not int or type(high) is not int or low > high:
                raise ValueError("Expected closed ordered integer intervals")
    lower = _max_harm([hi for _, hi in a], [lo for lo, _ in b], delta)
    upper = _max_harm([lo for lo, _ in a], [hi for _, hi in b], delta)
    return lower, upper


def decision(a: Arm, b: Arm, delta: int, h: int) -> str:
    """Classify a panel at tolerated harm count h (inclusive)."""
    if type(h) is not int or not 0 <= h <= len(a):
        raise ValueError("h must be an integer between zero and the panel size")
    lower, upper = harm_bounds(a, b, delta)
    if upper <= h:
        return "pass"
    if lower > h:
        return "reject"
    return "abstain"


def choose_query(a: Arm, b: Arm, delta: int, h: int) -> int | None:
    """Choose a record from a smallest optimistic passing certificate.

    At cut t, the number of B - delta > t plus the number of A < t covers
    every harmful edge. Minimizing this count over cuts gives maximal harm.
    At favourable endpoints a purchased record can remove one or two terms.
    For each cut, prioritize records removing two terms, then one, breaking
    ties by index. Across cuts retain the first one requiring fewest records.
    This unit-cost rule does not minimize sequential cost for hidden values.
    """
    if decision(a, b, delta, h) != "abstain":
        return None
    cuts = {v for interval in a for v in interval}
    cuts.update(v - delta for interval in b for v in interval)
    best_size = len(a) + 1
    best_query = None
    for cut in sorted(cuts):
        count = 0
        doubles = []
        singles = []
        for i, ((a_lo, a_hi), (b_lo, b_hi)) in enumerate(zip(a, b)):
            count += int(a_lo < cut) + int(b_hi - delta > cut)
            gain = int(a_lo < cut <= a_hi) + int(b_lo - delta <= cut < b_hi - delta)
            if gain == 2:
                doubles.append(i)
            elif gain == 1:
                singles.append(i)
        need = count - h
        if need > 2 * len(doubles) + len(singles):
            continue
        take_double = min(len(doubles), (need + 1) // 2)
        size = take_double + max(0, need - 2 * take_double)
        if size < best_size:
            best_size = size
            best_query = doubles[0] if doubles else singles[0]
    if best_query is None:
        raise AssertionError("An undecided panel must have a feasible favourable cut")
    return best_query
