"""Development replay for complete three- and six-record panels."""

from itertools import permutations

from fase2.certificado import choose_query, decision


def replay(local, auxiliary, outcomes):
    """Compare joint-record audits at unit cost and validate every observation subset.

    Input order breaks record ties. Forecasts are integer scores in [0, 100],
    and assay calls are integers 0 or 1. The guided and uncertainty policies
    receive the same interval information. The oracle uses the full panel.
    """
    n = len(local)
    if n not in (3, 6) or len(auxiliary) != n or len(outcomes) != n:
        raise ValueError("Expected three or six records in each input")
    for forecasts in (local, auxiliary):
        if any(type(p) is not int or not 0 <= p <= 100 for p in forecasts):
            raise ValueError("Forecasts must be integers between 0 and 100")
    if any(type(y) is not int or y not in (0, 1) for y in outcomes):
        raise ValueError("Assay calls must be integer 0 or 1")

    delta = 15
    tolerance = n // 3
    budget = 2 * n // 3
    a = [(0, max(p, 100 - p)) for p in local]
    b = [(0, max(p, 100 - p)) for p in auxiliary]
    loss_a = [abs(p - 100 * y) for p, y in zip(local, outcomes)]
    loss_b = [abs(p - 100 * y) for p, y in zip(auxiliary, outcomes)]
    worst = max(
        sum(y - x > delta for x, y in zip(loss_a, order))
        for order in permutations(loss_b)
    )
    reference = "pass" if worst <= tolerance else "reject"

    def observed(intervals, losses, mask):
        return [(x, x) if mask & (1 << i) else interval
                for i, (x, interval) in enumerate(zip(losses, intervals))]

    states = {}
    for mask in range(1 << n):
        current_a = observed(a, loss_a, mask)
        current_b = observed(b, loss_b, mask)
        state = decision(current_a, current_b, delta, tolerance)
        if state != "abstain" and state != reference:
            raise AssertionError("Subset decision disagrees with the permutation oracle")
        states[mask] = (current_a, current_b, state)
    if states[(1 << n) - 1][2] != reference:
        raise AssertionError("The complete panel must recover the oracle")

    def run(policy):
        mask = 0
        while True:
            current_a, current_b, state = states[mask]
            if state != "abstain":
                break
            if policy == "guided":
                index = choose_query(current_a, current_b, delta, tolerance)
            else:
                widths = [
                    a_hi - a_lo + b_hi - b_lo
                    for (a_lo, a_hi), (b_lo, b_hi) in zip(current_a, current_b)
                ]
                index = max(range(n), key=widths.__getitem__)
            if index is None or mask & (1 << index):
                raise AssertionError("Expected a previously unobserved record")
            mask |= 1 << index
        cost = mask.bit_count()
        return dict(cost=cost, decision=state,
                    decision_at_budget=state if cost <= budget else "abstain")

    return dict(reference=reference, guided=run("guided"), control=run("control"))
