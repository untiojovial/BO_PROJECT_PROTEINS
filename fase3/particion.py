"""Rebuild the blinded HEK candidate roster from the pinned phase 1 index."""

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path


INDEX_DIGEST = "f8bf7fb47302174b8137368c82c91e83bc784bd9ea5088360e82351f2c9fc0f6"
ROOT = Path(__file__).resolve().parents[1]
PANEL_SIZE = 6
ALPHA = 0.05
MAX_FALSE_PASS_RATE = 0.05


def build(output):
    source = ROOT / "fase1/indice_hek.tsv"
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != INDEX_DIGEST:
        raise ValueError("Unexpected blinded HEK index")
    rows = list(csv.DictReader(data.decode().splitlines(), delimiter="\t"))
    positions = defaultdict(list)
    for row in rows:
        if row["position_if_simple"]:
            positions[int(row["position_if_simple"])].append(row)

    chosen = {}
    for pos, group in positions.items():
        if len(group) < PANEL_SIZE:
            continue
        def rank_key(row):
            message = f"PRISM-FOLD-F3-v1|panel|HEK|{pos}|{row['protein_text_sha256']}"
            return hashlib.sha256(message.encode("ascii")).hexdigest()

        for rank, row in enumerate(sorted(group, key=rank_key)[:PANEL_SIZE], start=1):
            chosen[row["table_1s_row"]] = rank
    counts = Counter()
    output.mkdir(parents=True, exist_ok=True)
    with (output / "particion_hek.tsv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(["table_1s_row", "protein_text_sha256", "position_if_simple",
                         "allocation", "order_in_panel"])
        for row in rows:
            pos = row["position_if_simple"]
            rank = chosen.get(row["table_1s_row"])
            if not pos:
                status = "unresolved_identifier"
            elif len(positions[int(pos)]) < PANEL_SIZE:
                status = "position_too_small"
            else:
                status = "candidate_test" if rank else "outside_panel"
            counts[status] += 1
            writer.writerow([row["table_1s_row"], row["protein_text_sha256"], pos, status,
                             rank if rank is not None else ""])
    sizes = Counter(map(len, positions.values()))
    panels = len(chosen) // PANEL_SIZE
    report = {
        "index_sha256": INDEX_DIGEST, "rows": len(rows), "allocation": counts,
        "positions_by_size": dict(sorted(sizes.items())), "max_independent_positions": panels,
        "upper_false_pass_95_if_all_pass_and_zero_errors": 1-ALPHA**(1/panels) if panels else None,
        "minimum_independent_error_free_passes_for_upper_below_5_percent":
            math.floor(math.log(ALPHA) / math.log1p(-MAX_FALSE_PASS_RATE)) + 1,
        "second_cohort_roster": None, "release_authorized": False,
    }
    (output / "viabilidad.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True)
    build(parser.parse_args().salida)
