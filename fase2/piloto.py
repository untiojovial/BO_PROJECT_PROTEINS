"""Replay four audit policies on position-disjoint development panels."""

import argparse
import csv
import json
import math
import random
from bisect import bisect_left, bisect_right
from collections import defaultdict
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from statistics import mean, median

from certificado import choose_query, decision
from datos import PANEL_SIZE, SOURCES, stable_key, study_panels


DELTA = 15
TOLERATED = 2
BUDGET = 4
BASELINES = ("local", "uncertainty", "random")
METHODS = ("certificate", *BASELINES)
RESAMPLES = 4000


def quantile_rank(sorted_values, value, scale):
    midrank = (bisect_left(sorted_values, value) + bisect_right(sorted_values, value)) / 2
    return scale * midrank / len(sorted_values)


class Predictions:
    def __init__(self, training):
        self.activities = sorted(r.outcome for r in training)
        self.proxies = sorted(r.proxy for r in training)
        local_groups, proxy_groups = defaultdict(list), defaultdict(list)
        for r in training:
            target = self.target(r.outcome)
            local_groups[r.variant[-1]].append(target)
            proxy_groups[self.bin(r.proxy)].append(target)
        self.default = round(median([self.target(y) for y in self.activities]))
        self.local = {k: round(median(v)) for k, v in local_groups.items()}
        self.auxiliary = {k: round(median(v)) for k, v in proxy_groups.items()}
        self.local_error = {k: mean(abs(y - self.local[k]) for y in group)
                            for k, group in local_groups.items()}
        self.default_error = mean(abs(self.target(y) - self.default) for y in self.activities)

    def bin(self, proxy):
        return min(4, int(quantile_rank(self.proxies, proxy, 5)))

    def target(self, y):
        return round(quantile_rank(self.activities, y, 100))

    def predict(self, variant, proxy):
        residue = variant[-1]
        return (self.local.get(residue, self.default),
                self.auxiliary.get(self.bin(proxy), self.default),
                self.local_error.get(residue, self.default_error))


def hidden_box(prediction):
    return 0, max(prediction, 100 - prediction)


def evaluate_panel(records, model):
    predictions = [model.predict(r.variant, r.proxy) for r in records]
    targets = [model.target(r.outcome) for r in records]
    real_a = [abs(y - a) for y, (a, _, _) in zip(targets, predictions)]
    real_b = [abs(y - b) for y, (_, b, _) in zip(targets, predictions)]
    boxes_a = [hidden_box(p[0]) for p in predictions]
    boxes_b = [hidden_box(p[1]) for p in predictions]
    harm = max(sum(b - a > DELTA for a, b in zip(real_a, order))
               for order in permutations(real_b))
    reference = "pass" if harm <= TOLERATED else "reject"

    def observed(mask):
        a = [(x, x) if mask & (1 << i) else boxes_a[i] for i, x in enumerate(real_a)]
        b = [(x, x) if mask & (1 << i) else boxes_b[i] for i, x in enumerate(real_b)]
        return a, b

    # For a uniform order, each subset at a given depth is equally likely.
    # Because decisions are monotone, P(T > k) is its abstention probability.
    undecided = [0] * (PANEL_SIZE + 1)
    for mask in range(1 << PANEL_SIZE):
        state = decision(*observed(mask), DELTA, TOLERATED)
        if state == "abstain":
            undecided[mask.bit_count()] += 1
        elif state != reference:
            raise AssertionError("Certificate disagrees with the permutation oracle")
    if undecided[-1]:
        raise AssertionError("Failure to decide a fully revealed panel")
    survival = [Fraction(u, math.comb(PANEL_SIZE, k)) for k, u in enumerate(undecided)]
    results = {"random": (sum(survival), 1-survival[BUDGET], sum(survival[:BUDGET]))}

    for policy in ("certificate", "uncertainty", "local"):
        mask = 0
        while True:
            a, b = observed(mask)
            if decision(a, b, DELTA, TOLERATED) != "abstain":
                break
            available = [i for i in range(PANEL_SIZE) if not mask & (1 << i)]
            if policy == "certificate":
                i = choose_query(a, b, DELTA, TOLERATED)
            elif policy == "uncertainty":
                i = max(available, key=lambda j: a[j][1]-a[j][0]+b[j][1]-b[j][0])
            else:
                i = max(available, key=lambda j: predictions[j][2])
            if i not in available:
                raise AssertionError("Invalid reveal")
            mask |= 1 << i
        cost = mask.bit_count()
        results[policy] = cost, int(cost <= BUDGET), min(cost, BUDGET)
    return reference, results


def summary(rows, policy):
    costs = [r[policy][0] for r in rows]
    coverage = mean(r[policy][1] for r in rows)
    passes = sum(r[policy][1] for r in rows if r["reference"] == "pass")
    rejects = sum(r[policy][1] for r in rows if r["reference"] == "reject")
    return dict(mean_full_cost=float(mean(costs)), at_budget_coverage=float(coverage),
                at_budget_abstention=float(1-coverage),
                at_budget_passes=float(passes), at_budget_rejects=float(rejects),
                at_budget_abstentions=float(len(rows)-passes-rejects),
                at_budget_false_passes=0, at_budget_false_rejects=0,
                at_budget_mean_cost=float(mean(r[policy][2] for r in rows)))


def paired_savings(rows, baseline, study):
    guided = [float(r["certificate"][0]) for r in rows]
    control = [float(r[baseline][0]) for r in rows]
    rng = random.Random(stable_key(study, "paired-bootstrap"))
    draws = []
    for _ in range(RESAMPLES):
        idx = rng.choices(range(len(rows)), k=len(rows))
        draws.append(1 - sum(guided[i] for i in idx) / sum(control[i] for i in idx))
    draws.sort()
    return dict(estimate=1-sum(guided)/sum(control),
                interval_95=[draws[99], draws[3899]], resamples=RESAMPLES)


def run(data_dir, output):
    data_dir.mkdir(parents=True, exist_ok=True)
    inventory, models, groups = {}, {}, {}
    panels_by_split = defaultdict(list)
    panel_rows = []
    for study in SOURCES:
        training, panels, inventory[study] = study_panels(study, data_dir)
        models[study] = Predictions(training)
        for split, panel_id, records in panels:
            panels_by_split[split].append((study, panel_id, records))

    def replay(split):
        for study, panel_id, records in panels_by_split[split]:
            reference, results = evaluate_panel(records, models[study])
            groups.setdefault((study, split), []).append(dict(reference=reference, **results))
            for name in METHODS:
                cost, covered, limited_cost = results[name]
                panel_rows.append([study, split, panel_id, reference, name,
                                   str(cost), str(covered), str(limited_cost)])

    def selection_cost(policy):
        return mean(mean(Fraction(r[policy][0]) for r in groups[study, "selection"])
                    for study in SOURCES)

    replay("selection")
    comparator = min(BASELINES, key=selection_cost)
    replay("check")
    report = dict(inventory=inventory, selected=comparator,
                  selection_cost_equal_study={p: float(selection_cost(p)) for p in BASELINES},
                  delta=DELTA, tolerated=TOLERATED, panel_size=PANEL_SIZE, budget=BUDGET, studies={})
    for study in SOURCES:
        study_report = {}
        for split in ("selection", "check"):
            rows = groups[study, split]
            passes = sum(r["reference"] == "pass" for r in rows)
            study_report[split] = dict(panels=len(rows), full_passes=passes,
                full_rejects=len(rows)-passes, full_abstentions=0, full_false_passes=0,
                full_false_rejects=0, checked_subsets=len(rows)*(1 << PANEL_SIZE),
                policies={p: summary(rows, p) for p in METHODS})
        check = study_report["check"]
        check["false_pass_upper_95_if_independent"] = (
            1-0.05**(1/check["full_passes"]) if check["full_passes"] else None)
        check["paired_relative_savings"] = paired_savings(groups[study, "check"], comparator, study)
        report["studies"][study] = study_report
    output.mkdir(parents=True, exist_ok=True)
    with (output / "paneles.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["study", "split", "panel_id", "full_reference", "policy",
                         "queries_to_decide", "decided_by_budget", "queries_at_budget"])
        writer.writerows(panel_rows)
    (output / "resultados.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path, required=True, help="Cache for the four pinned CSV inputs")
    parser.add_argument("--salida", type=Path, required=True, help="Output directory")
    config = parser.parse_args()
    print("Selected comparator:", run(config.datos, config.salida)["selected"])
