"""Replay a six-record panel in sealed roster order. No dataset reader."""

from itertools import permutations

from fase2.certificado import choose_query, decision


def replay_panel(local, auxiliary, outcomes):
    """Use pre-audit integer forecasts (0..100) and assay calls (0/1 or None).

    None in a forecast makes both policies abstain. A purchased indeterminate
    assay call stops that policy. Only the reference calculation uses all calls.
    """
    if not len(local) == len(auxiliary) == len(outcomes) == 6:
        raise ValueError("A panel requires six records per input")
    for arm in (local, auxiliary):
        if any(v is not None and (type(v) is not int or not 0 <= v <= 100) for v in arm):
            raise ValueError("Invalid forecast")
    if any(v is not None and (type(v) is not int or v not in (0, 1)) for v in outcomes):
        raise ValueError("Invalid assay call")

    def replay(policy):
        if None in local or None in auxiliary:
            return dict(cost=0, decision="abstain", decision_at_four="abstain")
        a = [(0, max(p, 100-p)) for p in local]
        b = [(0, max(p, 100-p)) for p in auxiliary]
        state = decision(a, b, 15, 2)
        used = 0
        while state == "abstain":
            if policy == "guided":
                index = choose_query(a, b, 15, 2)
            else:
                index = max(range(6), key=lambda i: a[i][1]-a[i][0]+b[i][1]-b[i][0])
            if index is None or a[index][0] == a[index][1] and b[index][0] == b[index][1]:
                raise AssertionError("Expected a new informative query")
            used += 1
            found = outcomes[index]
            if found is None:
                break
            err_a = abs(local[index] - 100 * found)
            err_b = abs(auxiliary[index] - 100 * found)
            a[index], b[index] = (err_a, err_a), (err_b, err_b)
            state = decision(a, b, 15, 2)
        return dict(cost=used, decision=state, decision_at_four=state if used <= 4 else "abstain")

    guided, control = replay("guided"), replay("control")
    reference = "indeterminate"
    if all(None not in values for values in (local, auxiliary, outcomes)):
        loss_a = [abs(p-100*y) for p, y in zip(local, outcomes)]
        loss_b = [abs(p-100*y) for p, y in zip(auxiliary, outcomes)]
        worst = max(sum(b-a > 15 for a, b in zip(loss_a, order)) for order in permutations(loss_b))
        reference = "pass" if worst <= 2 else "reject"
    return dict(reference=reference, guided=guided, control=control)
