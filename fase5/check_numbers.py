"""Verify the development tables and audit binary panel references under three pairings."""

import argparse
import csv
import hashlib
import json
import re
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from pathlib import Path
from statistics import median, mean

from fase2.datos import SOURCES, load_column


ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def position_key(study, purpose, identifier):
    text = f"PRISM-FOLD-development-v1|{study}|{purpose}|{identifier}"
    return hashlib.sha256(text.encode()).hexdigest()


def read_csv(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def check_printed_row(path, label, fields):
    """Compare every printed number in a study's primary table at its published precision."""
    rows = [line for line in path.read_text().splitlines() if line.startswith(f"| {label} |")]
    require(len(rows) == 1, f"Missing or ambiguous primary row for {label} in {path.name}")
    printed = re.findall(r"[+−-]?\d+(?:,\d+)?", rows[0].split("|", 2)[2])
    expected = [f"{value:.{digits}f}".replace(".", ",") for value, digits in fields]
    normalized = [value.replace("−", "-").lstrip("+") for value in printed]
    require(normalized == expected, f"Printed numbers differ for {label} in {path}")


@lru_cache(maxsize=2)
def pairings(size):
    return [(p, sum(i != j for i, j in enumerate(p))) for p in permutations(range(size))]


def passes(local_loss, other_loss):
    """Fixed pairing, at most one swap, and all permutations, respectively."""
    n = len(local_loss)
    maximum = [0, 0, 0]
    for order, moved in pairings(n):
        excess = sum(other_loss[j]-local_loss[i] > 15 for i, j in enumerate(order))
        if moved == 0:
            maximum[0] = excess
        if moved <= 2:
            maximum[1] = max(maximum[1], excess)
        maximum[2] = max(maximum[2], excess)
    return [int(value <= n//3) for value in maximum]


def frequency(group):
    return round(Fraction(100*(1+sum(group)), 2+len(group)))


def audit_study(study, raw, binary_rows, continuous_rows, binary, continuous):
    proxies, _ = load_column(SOURCES[study][0], raw)
    activity, _ = load_column(SOURCES[study][1], raw)
    variants = defaultdict(list)
    for key in sorted(proxies.keys() & activity.keys()):
        variants[int(key[1:-1])].append(key)
    dense = sorted((p for p in variants if len(variants[p]) >= 6),
                   key=lambda p: position_key(study, "partition", p))
    nfit, nselect = 4*len(dense)//10, 3*len(dense)//10
    fit, selection, check = dense[:nfit], dense[nfit:nfit+nselect], dense[nfit+nselect:]
    sparse = sorted(p for p in variants if 3 <= len(variants[p]) < 6)
    for split, positions in (("selection", selection), ("check", check)):
        observed = {r["panel_id"] for r in continuous_rows if r["split"] == split}
        require(observed == {position_key(study, "panel", p) for p in positions},
                f"Unexpected phase 2 partition: {study}/{split}")
    all_sets = [set(group) for group in (fit, selection, check, sparse)]
    require(len(set.union(*all_sets)) == sum(map(len, all_sets)), "Position leakage")
    keys = [v for p in fit for v in variants[p]]
    cutoff = median(activity[v] for v in keys)
    require(cutoff == binary["activity_cutoff"], "Unexpected binary cutoff")
    sorted_proxy = sorted(proxies[v] for v in keys)

    def bin_index(v):
        mid = bisect_left(sorted_proxy, proxies[v]) + bisect_right(sorted_proxy, proxies[v])
        return min(4, mid*5//(2*len(keys)))

    labels = [int(activity[v] >= cutoff) for v in keys]
    default = frequency(labels)
    aa, aux = defaultdict(list), defaultdict(list)
    for v, label in zip(keys, labels):
        aa[v[-1]].append(label)
        aux[bin_index(v)].append(label)
    model_a = {k: frequency(g) for k, g in aa.items()}
    model_b = {k: frequency(g) for k, g in aux.items()}

    index = {(r["stratum"], r["panel_id"], int(r["size"])): r for r in binary_rows}
    require(len(index) == len(binary_rows) == 2*len(check)+len(sparse), "Panel-size roster mismatch")
    groups = {}
    for stratum, positions, size in (("check", check, 3), ("check", check, 6), ("additional", sparse, 3)):
        counts = Counter()
        for pos in positions:
            records = sorted(variants[pos], key=lambda v: position_key(study, "row", v))[:size]
            row = index[stratum, position_key(study, "panel", pos), size]
            y = [100*int(activity[v] >= cutoff) for v in records]
            local = [abs(model_a.get(v[-1], default)-target) for target, v in zip(y, records)]
            other = [abs(model_b.get(bin_index(v), default)-target) for target, v in zip(y, records)]
            fixed, swap, free = passes(local, other)
            p_fixed, _, p_free = passes(local, local)
            require(fixed >= swap >= free and p_fixed == 1, "Invalid pairing or placebo order")
            require(row["reference"] == ("pass" if free else "reject"), "Oracle discrepancy")
            for policy in ("guided", "control"):
                require(row[f"{policy}_decision"] == row["reference"], "Full decision discrepancy")
                cost = int(row[f"{policy}_cost"])
                require(0 <= cost <= size, "Cost outside budget")
                expected = row["reference"] if cost <= 2*size//3 else "abstain"
                require(row[f"{policy}_decision_at_budget"] == expected, "Partial decision discrepancy")
            g, c = int(row["guided_cost"]), int(row["control_cost"])
            counts.update({"positions": 1, "guided_queries": g, "control_queries": c,
                           "guided_cheaper": int(g<c), "equal": int(g==c), "guided_costlier": int(g>c),
                           "fixed_passes": fixed, "one_swap_passes": swap, "free_passes": free,
                           "placebo_fixed_rejects": 1-p_fixed, "placebo_free_rejects": 1-p_free})
        name = f"{stratum}_{size}"
        stats = binary["groups"][name]
        require(stats["eligible"] == counts["positions"] and stats["guided"]["passes"] == counts["free_passes"],
                f"Incorrect denominator: {study}/{name}")
        saving = 1-counts["guided_queries"]/counts["control_queries"]
        require(saving == stats["relative_saving"], f"Incorrect cost: {study}/{name}")
        groups[name] = dict(counts)

    check_rows = [r for r in continuous_rows if r["split"] == "check"]
    costs = [mean(Fraction(r["queries_to_decide"]) for r in check_rows if r["policy"] == name)
             for name in ("certificate", "uncertainty", "local", "random")]
    est = 1-costs[0]/costs[1]
    lower, upper = continuous["check"]["paired_relative_savings"]["interval_95"]
    check_printed_row(ROOT/"fase2/DICTAMEN.md", study, [(len(check), 0)] +
                      [(float(v), 3) for v in costs] + [(float(100*est), 2), (100*lower, 2), (100*upper, 2)])
    group = groups["check_3"]
    lower = binary["groups"]["check_3"]["relative_saving_lower_95"]
    g, c, n = group["guided_queries"], group["control_queries"], group["positions"]
    check_printed_row(ROOT/"fase4/DICTAMEN.md", study, [(n, 0), (group["free_passes"], 0),
                      (g/n, 3), (c/n, 3), (100*(1-g/c), 2), (100*lower, 2)])
    check_printed_row(ROOT/"fase5/DICTAMEN.md", f"{study} ({n} posiciones)",
                      [(group["guided_cheaper"], 0), (group["equal"], 0), (group["guided_costlier"], 0),
                       (g, 0), (c, 0), (100*(1-g/c), 2), (100*lower, 2)])
    return {"fit_positions": len(fit), "selection_positions": len(selection),
            "check_positions": len(check), "additional_positions": len(sparse), "groups": groups}


def audit(raw):
    raw.mkdir(parents=True, exist_ok=True)
    f2 = ROOT / "fase2"
    v2 = ROOT / "fase4/desarrollo_v2"
    continuous_rows, binary_rows = read_csv(f2/"paneles.csv"), read_csv(v2/"paneles.csv")
    binary = json.loads((v2/"resultados.json").read_text())["studies"]
    continuous = json.loads((f2/"resultados.json").read_text())["studies"]
    return {s: audit_study(s, raw, [r for r in binary_rows if r["study"] == s],
                           [r for r in continuous_rows if r["study"] == s], binary[s], continuous[s])
            for s in SOURCES}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path, required=True)
    print(json.dumps(audit(parser.parse_args().datos), sort_keys=True, indent=2))
