"""Reproduce the post-hoc binary-support audit on the two development studies."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations, product
from math import log2
from pathlib import Path

from fase2.certificado import choose_query, decision
from fase2.datos import study_panels
from fase3.analisis import Panel, analyze_cohort
from fase4.desarrollo_v2.evaluar import Forecasts
from fase4.desarrollo_v2.paneles import replay


DELTA = 15
PUBLISHED = Path(__file__).resolve().parents[1] / "fase4/desarrollo_v2/paneles.csv"


def intervals(scores, observed, tight):
    bounds = []
    for p, y in zip(scores, observed):
        if y is None:
            low = min(p, 100 - p) if tight else 0
            bounds.append((low, max(p, 100 - p)))
        else:
            loss = abs(p - 100 * y)
            bounds.append((loss, loss))
    return bounds


def box_state(a, b, observed, tight=False):
    return decision(intervals(a, observed, tight), intervals(b, observed, tight),
                    DELTA, len(a) // 3)


def box_minimum(a, b, actual, reference):
    """Smallest decisive subset on the realized panel, with hindsight."""
    best = len(actual)
    for observed in product(*[(None, y) for y in actual]):
        state = box_state(a, b, observed)
        if state != "abstain":
            assert state == reference
            best = min(best, len(actual) - observed.count(None))
    return best


def joint_rule(a, b):
    """Truth table for the permutation estimand, built without the realized labels."""
    decisions = {}
    for ys in product((0, 1), repeat=len(a)):
        la = [abs(p - 100 * y) for p, y in zip(a, ys)]
        lb = [abs(p - 100 * y) for p, y in zip(b, ys)]
        worst = max(sum(bj - ai > DELTA for ai, bj in zip(la, order))
                    for order in permutations(lb))
        decisions[ys] = "pass" if worst <= len(a) // 3 else "reject"

    @cache
    def rule(observed):
        states = {state for ys, state in decisions.items()
                  if all(v is None or v == y for v, y in zip(observed, ys))}
        return states.pop() if len(states) == 1 else "abstain"

    return rule


def reveal(observed, index, value):
    return observed[:index] + (value,) + observed[index + 1:]


def resolution_score(rule, observed, index, score_sum):
    done0, done1 = [rule(reveal(observed, index, y)) != "abstain" for y in (0, 1)]
    # Probability times 200, using the mean of the two integer forecasts.
    return (done0 and done1, (200 - score_sum) * done0 + score_sum * done1, done0 or done1)


def entropy(score):
    p = min(score, 100 - score) / 100
    return -p * log2(p) - (1 - p) * log2(1 - p) if p else 0.0


def run(rule, actual, priority, reference):
    observed = (None,) * len(actual)
    while rule(observed) == "abstain":
        available = (i for i, v in enumerate(observed) if v is None)
        selected = max(available, key=lambda i: priority(observed, i))
        observed = reveal(observed, selected, actual[selected])
    assert rule(observed) == reference
    return len(actual) - observed.count(None)


def audit_three(a, b, ys, reference, stats):
    joint = joint_rule(a, b)
    empty = (None,) * 3
    guided = lambda obs, i: resolution_score(joint, obs, i, a[i] + b[i])
    width = lambda obs, i: abs(a[i] - 50) + abs(b[i] - 50)
    priorities = {
        "guided": guided, "width": width, "near_50": lambda obs, i: -width(obs, i),
        "shannon": lambda obs, i: entropy(a[i]) + entropy(b[i]),
    }
    costs = {name: run(joint, ys, priority, reference) for name, priority in priorities.items()}
    tight = lambda obs: box_state(a, b, obs, tight=True)
    stats["tight_width"] += run(tight, ys, width, reference)
    stats["tight_zero"] += tight(empty) != "abstain"
    stats["joint_zero"] += joint(empty) != "abstain"
    for obs in product((None, 0, 1), repeat=3):
        box = tight(obs)
        assert box == "abstain" or box == joint(obs)
    a_box, b_box = intervals(a, empty, False), intervals(b, empty, False)
    first = choose_query(a_box, b_box, DELTA, 1)
    stats["first_index_zero"] += first == 0
    obs = reveal(empty, first, ys[first])
    second = choose_query(intervals(a, obs, False), intervals(b, obs, False), DELTA, 1)
    stats["second_first_available"] += second == obs.index(None)
    index_cost = run(lambda obs: box_state(a, b, obs), ys, lambda obs, i: -i, reference)
    return costs, index_cost


def audit(study, data, published):
    fit, panels, _ = study_panels(study, data)
    model = Forecasts(fit)
    stats = {3: Counter(), 6: Counter()}
    comparisons = defaultdict(list)
    seen = set()
    for split, key, six in panels:
        if split != "check":
            continue
        for n in (3, 6):
            records = six[:n]
            a = tuple(model.local.get(r.variant[-1], model.default) for r in records)
            b = tuple(model.auxiliary.get(model.bin(r.proxy), model.default) for r in records)
            ys = tuple(int(r.outcome >= model.cutoff) for r in records)
            original = replay(a, b, ys)
            ref = original["reference"]
            g, c = original["guided"]["cost"], original["control"]["cost"]
            row = published[key, n]
            assert (ref, g, c) == (row["reference"], int(row["guided_cost"]), int(row["control_cost"]))
            seen.add((key, n))
            counts = stats[n]
            counts.update(panels=1, box_guided=g, box_control=c, box_min=box_minimum(a, b, ys, ref))
            if n == 3:
                costs, index_cost = audit_three(a, b, ys, ref, counts)
                counts["box_guided_equals_index"] += g == index_cost
                counts.update({"joint_" + name: cost for name, cost in costs.items()})
                for name in ("width", "near_50", "shannon"):
                    comparisons[name].append(Panel(key, costs["guided"], costs[name], ref, ref, ref))
    assert seen == set(published)
    results = {}
    for name, pairs in comparisons.items():
        # Identical paired bootstrap draws for each comparator within a study.
        summary = analyze_cohort(f"DEV-V2/{study}/check/3", pairs)
        results[name] = {k: summary[k] for k in ("relative_saving", "relative_saving_lower_95")}
    return {"counts": stats, "paired_savings": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path, required=True)
    args = parser.parse_args()
    args.datos.mkdir(parents=True, exist_ok=True)
    with PUBLISHED.open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    report = {}
    for study in ("CYP2C9", "PTEN"):
        published = {(r["panel_id"], int(r["size"])): r for r in rows
                     if r["study"] == study and r["stratum"] == "check"}
        report[study] = audit(study, args.datos, published)
    print(json.dumps(report, indent=2))
