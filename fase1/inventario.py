"""Reproduce the phase 1 aggregate inventory without collecting outcome labels."""

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET


HEK_SHA = "7bb86dac78c8d3f08709a4195d10f12e86bd1739ff748cf087419501229d0f9c"
CATALOG_SHA = "a2c9616c72e770478cfdec92b503541f713723ec79530e3d9dd8d17015efceb5"
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SINGLE = re.compile(r"[ACDEFGHIKLMNPQRSTVWY]([1-9]\d*)[ACDEFGHIKLMNPQRSTVWY]")
ASSAYS = (
    "P53_HUMAN_Giacomelli_2018_Null_Etoposide",
    "P53_HUMAN_Giacomelli_2018_Null_Nutlin",
    "P53_HUMAN_Giacomelli_2018_WT_Nutlin",
    "P53_HUMAN_Kotler_2018",
    "RASK_HUMAN_Weng_2022_abundance",
    "RASK_HUMAN_Weng_2022_binding-DARPin_K55",
)


def verified_bytes(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")
    return data


def cell_text(cell):
    return "".join(node.text or "" for node in cell.iter(WORD + "t")).strip()


def measurement_format(cell):
    value = cell_text(cell)
    if value in {"BLD", "N/A", "NC"}:
        return value
    if re.match(r"^[+−-]?[0-9.]", value):
        return "numeric_leading"
    raise ValueError("Unrecognised measurement format")


def inventory_hek(path):
    with zipfile.ZipFile(io.BytesIO(verified_bytes(path, HEK_SHA))) as doc:
        root = ET.fromstring(doc.read("word/document.xml"))
    table = list(root.iter(WORD + "tbl"))[1]
    headers, subheaders, *rows = table.findall(WORD + "tr")
    if "Meets Amenable" not in cell_text(headers.findall(WORD + "tc")[-1]):
        raise ValueError("Unexpected HEK table")
    if cell_text(subheaders.findall(WORD + "tc")[0]) != "Amino Acid Change":
        raise ValueError("Unexpected identifier column")

    proteins, nucleotides, positions = [], [], set()
    index = []
    strict_single = annotated_single = 0
    measures = {key: Counter() for key in (
        "baseline_activity", "baseline_pct_wt", "treated_activity",
        "treated_pct_wt", "absolute_increase_pct_wt", "fold_over_baseline",
    )}
    for row in rows:
        cells = row.findall(WORD + "tc")
        if len(cells) != 9:
            raise ValueError("Unexpected HEK row layout")
        protein, nucleotide = map(cell_text, cells[:2])
        if not (protein and nucleotide):
            raise ValueError("Missing identifier")
        proteins.append(protein)
        nucleotides.append(nucleotide)
        strict_single += bool(SINGLE.fullmatch(protein))
        match = SINGLE.fullmatch(protein.removesuffix("φ"))
        if match:
            annotated_single += 1
            positions.add(int(match[1]))
        # A fingerprint of reported text is a join aid, not a normalized allele.
        index.append((
            len(proteins),
            hashlib.sha256(protein.removesuffix("φ").encode()).hexdigest(),
            hashlib.sha256("".join(nucleotide.split()).casefold().encode()).hexdigest(),
            int(match[1]) if match else "",
        ))
        # Column 9 is the reserved decision. Only count formats in columns 3–8.
        for counts, cell in zip(measures.values(), cells[2:8], strict=True):
            counts[measurement_format(cell)] += 1
    summary = {
        "sha256": HEK_SHA, "rows": len(rows),
        "unique_protein_strings": len(set(proteins)),
        "unique_nucleotide_strings": len(set(nucleotides)),
        "simple_literal": strict_single, "simple_after_footnote_removal": annotated_single,
        "distinct_positions_among_simple": len(positions),
        "other_identifiers_after_footnote_removal": len(rows) - annotated_single,
        "measurement_format_counts": measures,
    }
    return summary, index


def inventory_catalog(path):
    data = verified_bytes(path, CATALOG_SHA).decode("utf-8-sig")
    fields = ("DMS_id", "region_mutated", "selection_assay", "raw_DMS_phenotype_name",
              "DMS_total_number_mutants", "DMS_number_single_mutants",
              "DMS_number_multiple_mutants")
    rows = [{key: row[key] for key in fields} for row in csv.DictReader(io.StringIO(data))
            if row["DMS_id"] in ASSAYS]
    if sorted(row["DMS_id"] for row in rows) != sorted(ASSAYS):
        raise ValueError("Missing or repeated catalog records")
    return {"sha256": CATALOG_SHA, "release": "PG_v1.2", "assays": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hek_docx", type=Path)
    parser.add_argument("proteingym_catalog_csv", type=Path)
    parser.add_argument("--index", type=Path, help="Write the label-free HEK row index as TSV")
    args = parser.parse_args()
    hek, index = inventory_hek(args.hek_docx)
    inventory = {"hek": hek,
                 "proteingym": inventory_catalog(args.proteingym_catalog_csv)}
    if args.index:
        with args.index.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, delimiter="\t", lineterminator="\n")
            writer.writerow(("table_1s_row", "protein_text_sha256", "cdna_text_sha256",
                             "position_if_simple"))
            writer.writerows(index)
    print(json.dumps(inventory, ensure_ascii=False, sort_keys=True, indent=2))
