"""Reproduce the v2 development comparison without opening candidate assay outcomes."""

import argparse
import csv
import hashlib
import json
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean, median

from fase2.datos import Record, SOURCES, load_column, stable_key, study_panels
from fase3.analisis import Panel, analyze_cohort
from fase4.desarrollo_v2.paneles import replay


ROOT = Path(__file__).resolve().parents[2]
INDEX_HASH = "f8bf7fb47302174b8137368c82c91e83bc784bd9ea5088360e82351f2c9fc0f6"


def blinded_feasibility():
    index = (ROOT / "fase1/indice_hek.tsv").read_bytes()
    if hashlib.sha256(index).hexdigest() != INDEX_HASH:
        raise ValueError("Unexpected blinded index")
    groups = Counter(row["position_if_simple"] for row in
                     csv.DictReader(index.decode().splitlines(), delimiter="\t"))
    unresolved = groups.pop("")
    eligible = [n for n in groups.values() if n >= 3]
    return dict(potential_panels=len(eligible), candidate_slots=3*len(eligible),
                excess_rows=sum(n-3 for n in eligible), small_groups=sum(n for n in groups.values() if n<3),
                unresolved_identifiers=unresolved, best_case_upper_95=1-0.05**(1/len(eligible)),
                minimum_error_free_passes=59, minimum_share=59/len(eligible))


def smoothed_probability(labels):
    return round(Fraction(100*(sum(labels)+1), len(labels)+2))


class Forecasts:
    def __init__(self, fit):
        self.cutoff = median(r.outcome for r in fit)
        self.proxies = sorted(r.proxy for r in fit)
        local, auxiliary = defaultdict(list), defaultdict(list)
        labels = []
        for r in fit:
            positive = int(r.outcome >= self.cutoff)
            labels.append(positive)
            local[r.variant[-1]].append(positive)
            auxiliary[self.bin(r.proxy)].append(positive)
        self.default = smoothed_probability(labels)
        self.local = {k: smoothed_probability(v) for k, v in local.items()}
        self.auxiliary = {k: smoothed_probability(v) for k, v in auxiliary.items()}

    def bin(self, value):
        ranks = bisect_left(self.proxies, value) + bisect_right(self.proxies, value)
        return min(4, (5*ranks) // (2*len(self.proxies)))

    def evaluate(self, records):
        local = [self.local.get(r.variant[-1], self.default) for r in records]
        aux = [self.auxiliary.get(self.bin(r.proxy), self.default) for r in records]
        outcomes = [int(r.outcome >= self.cutoff) for r in records]
        return replay(local, aux, outcomes)


def sparse_panels(study, data):
    proxy, _ = load_column(SOURCES[study][0], data)
    activity, _ = load_column(SOURCES[study][1], data)
    groups = defaultdict(list)
    for key in proxy.keys() & activity.keys():
        groups[int(key[1:-1])].append(Record(key, proxy[key], activity[key]))
    for pos, group in sorted(groups.items()):
        if 3 <= len(group) < 6:
            group.sort(key=lambda r: stable_key(study, "row", r.variant))
            yield stable_key(study, "panel", pos), group[:3]


def panel_row(study, stratum, key, size, result):
    row = dict(study=study, stratum=stratum, panel_id=key, size=size, reference=result["reference"])
    for policy in ("guided", "control"):
        for field, value in result[policy].items():
            row[f"{policy}_{field}"] = value
    return row


def summarize(study, stratum, size, rows):
    records = [Panel(r["panel_id"], r["guided_cost"], r["control_cost"], r["guided_decision"],
                     r["control_decision"], r["reference"]) for r in rows]
    stats = analyze_cohort(f"DEV-V2/{study}/{stratum}/{size}", records)
    for policy in ("guided", "control"):
        decisions = Counter(r[f"{policy}_decision_at_budget"] for r in rows)
        costs = [r[f"{policy}_cost"] for r in rows]
        stats[policy]["mean_cost"] = mean(costs)
        stats[policy]["at_budget"] = {
            "budget": 2*size//3,
            "passes": decisions["pass"], "rejects": decisions["reject"],
            "abstentions": decisions["abstain"],
            "resolved_share": 1-decisions["abstain"]/len(rows),
            "false_passes": sum(r[f"{policy}_decision_at_budget"]=="pass" and
                                r["reference"]=="reject" for r in rows),
            "false_rejects": sum(r[f"{policy}_decision_at_budget"]=="reject" and
                                 r["reference"]=="pass" for r in rows),
        }
    return stats


def main(data, output):
    data.mkdir(parents=True, exist_ok=True)
    report = {"hek_blinded": blinded_feasibility(), "studies": {}}
    all_rows = []
    with (ROOT / "fase2/paneles.csv").open() as source:
        frozen = defaultdict(set)
        for row in csv.DictReader(source):
            frozen[row["study"], row["split"]].add(row["panel_id"])
    for study in SOURCES:
        fit, original, inventory = study_panels(study, data)
        model = Forecasts(fit)
        study_rows, transitions = [], Counter()
        for split, key, six in original:
            if split != "check":
                continue
            three_result, six_result = model.evaluate(six[:3]), model.evaluate(six)
            transitions[(six_result["reference"], three_result["reference"])] += 1
            study_rows.append(panel_row(study, "check", key, 3, three_result))
            study_rows.append(panel_row(study, "check", key, 6, six_result))
        check_ids = {r["panel_id"] for r in study_rows}
        if check_ids != frozen[study, "check"]:
            raise AssertionError("Development check roster differs from phase 2")
        fit_ids = {stable_key(study, "panel", int(r.variant[1:-1])) for r in fit}
        used = fit_ids | frozen[study, "selection"] | check_ids
        if len(used) != inventory["eligible_positions"]:
            raise AssertionError("Phase 2 position split is not disjoint")
        for key, three in sparse_panels(study, data):
            if key in used:
                raise AssertionError("Additional position overlaps a previous set")
            used.add(key)
            study_rows.append(panel_row(study, "additional", key, 3, model.evaluate(three)))
        summaries = {}
        for stratum, size in (("check", 3), ("check", 6), ("additional", 3)):
            subset = [r for r in study_rows if r["stratum"]==stratum and r["size"]==size]
            summaries[f"{stratum}_{size}"] = summarize(study, stratum, size, subset)
        report["studies"][study] = dict(
            fit_positions=len(fit_ids), fit_rows=len(fit), activity_cutoff=model.cutoff,
            groups=summaries, transitions_six_to_three={
                f"{a}_to_{b}": transitions[a,b] for a in ("pass","reject") for b in ("pass","reject")})
        all_rows.extend(study_rows)
    output.mkdir(parents=True, exist_ok=True)
    with (output / "paneles.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(all_rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(all_rows)
    (output / "resultados.json").write_text(json.dumps(report, indent=2, sort_keys=True,
                                                      allow_nan=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path, required=True)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    main(args.datos, args.salida)
