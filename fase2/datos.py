"""Pinned public inputs and position-disjoint development panels."""

import csv
import hashlib
import io
import math
import re
import urllib.request
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


CYP = "https://raw.githubusercontent.com/dunhamlab/CYP2C9/e727ffe1e4746311d44c09b4f6ffa35ca3acf665/data/"
PTEN = ("https://raw.githubusercontent.com/lehner-lab/allostery_pathogenicity/"
        "96d4973126e80c5b4b4d93c668ce4d1dba4465ba/data/vampseq/vampseq_ddg/proteinGym/")
SOURCES = {
    "CYP2C9": (
        (CYP + "CYP2C9_computational_predictor_data.csv",
         "b088874be02743c74b1513537c289e4952c6081fe664dfeb0cfea416308a1fa1", "variant", "SIFT_score"),
        (CYP + "CYP2C9_activity_abundance_scores.csv",
         "283883889947e47c47b08f2f096feaf7ad5dd49d0f79432b8675c10150b61124", "variant", "activity_score"),
    ),
    "PTEN": (
        (PTEN + "PTEN_HUMAN_Matreyek_2021.csv",
         "1c52aba95950c6d3b1ac8320df4cb99a79ae97353bd43e24c87ef78dbb02e636", "mutant", "DMS_score"),
        (PTEN + "PTEN_HUMAN_Mighell_2018.csv",
         "d532bed24c80449936dd61cf303225d78e6e9963a58165c1c36dff92c89557e1", "mutant", "DMS_score"),
    ),
}
AA = "[ACDEFGHIKLMNPQRSTVWY]"
SIMPLE = re.compile(AA + r"([1-9]\d*)" + AA)
PANEL_SIZE = 6


@dataclass(frozen=True)
class Record:
    variant: str
    proxy: float
    outcome: float


def stable_key(*parts):
    return hashlib.sha256("|".join(("PRISM-FOLD-development-v1", *map(str, parts))).encode()).hexdigest()


def load_column(source, directory):
    url, digest, id_column, value_column = source
    path = directory / url.rsplit("/", 1)[1]
    cached = path.is_file()
    if cached:
        content = path.read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=60) as response:
            content = response.read()
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    if not cached:
        path.write_bytes(content)
    stats = dict(rows=0, simple_rows=0, missing_values=0, finite_unique=0, duplicate_rows=0)
    values = {}
    for row in csv.DictReader(io.StringIO(content.decode("utf-8-sig"))):
        stats["rows"] += 1
        key = row[id_column]
        if not SIMPLE.fullmatch(key) or key[0] == key[-1]:
            continue
        stats["simple_rows"] += 1
        try:
            value = float(row[value_column])
        except ValueError:
            value = math.nan
        if not math.isfinite(value):
            stats["missing_values"] += 1
            continue
        if key in values:
            if values[key] != value:
                raise ValueError(f"Conflicting duplicate for {key} in {path.name}")
            stats["duplicate_rows"] += 1
        values[key] = value
    stats["finite_unique"] = len(values)
    return values, stats


def study_panels(study, directory):
    proxy, proxy_counts = load_column(SOURCES[study][0], directory)
    outcome, outcome_counts = load_column(SOURCES[study][1], directory)
    by_position = defaultdict(list)
    for key in sorted(proxy.keys() & outcome.keys()):
        by_position[int(key[1:-1])].append(Record(key, proxy[key], outcome[key]))
    positions = sorted((p for p, rows in by_position.items() if len(rows) >= PANEL_SIZE),
                       key=lambda p: stable_key(study, "partition", p))
    n_fit, n_select = len(positions) * 4 // 10, len(positions) * 3 // 10
    training = [r for p in positions[:n_fit] for r in by_position[p]]
    panels = []
    for i, p in enumerate(positions[n_fit:]):
        rows = sorted(by_position[p], key=lambda r: stable_key(study, "row", r.variant))
        arm = "selection" if i < n_select else "check"
        panels.append((arm, stable_key(study, "panel", p), rows[:PANEL_SIZE]))
    stats = dict(proxy=proxy_counts, outcome=outcome_counts,
                 paired_rows=sum(map(len, by_position.values())), paired_positions=len(by_position),
                 eligible_positions=len(positions), fit_positions=n_fit, fit_rows=len(training),
                 selection_positions=n_select, check_positions=len(positions)-n_fit-n_select)
    return training, panels, stats
