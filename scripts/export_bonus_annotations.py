"""Merge two fable annotation sheets into a labelled JSONL dataset."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from build_bonus_dataset import DATASET, write_jsonl

ANNOTATION_COLUMNS = {"id", "choice", "category", "note"}
OUTPUT_NAME = "triplets_annotated.jsonl"


def read_annotations(path, expected_ids):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if sorted(reader.fieldnames or []) != sorted(ANNOTATION_COLUMNS):
            raise ValueError(f"{path.name}: expected columns {', '.join(sorted(ANNOTATION_COLUMNS))}")

        annotations = {}
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}:{reader.line_num}: wrong number of columns")
            item_id = row["id"]
            if item_id in annotations:
                raise ValueError(f"{path.name}: duplicate ID {item_id!r}")
            choice = row["choice"]
            if choice not in ("A", "B"):
                raise ValueError(f"{path.name}: expected A or B for {item_id!r}, got {choice!r}")
            annotations[item_id] = {
                "choice": choice,
                "category": row["category"],
                "note": row["note"],
            }

    missing = expected_ids - annotations.keys()
    extra = annotations.keys() - expected_ids
    if missing or extra:
        raise ValueError(f"{path.name}: missing IDs {sorted(missing)}, unexpected IDs {sorted(extra)}")
    return annotations


def export_annotations(dataset):
    with (dataset / "triplets.jsonl").open(encoding="utf-8") as stream:
        triplets = [json.loads(line) for line in stream if line.strip()]
    ids = {row["id"] for row in triplets}
    if not ids or len(ids) != len(triplets):
        raise ValueError("triplets.jsonl: expected a nonempty dataset with unique IDs")

    first = read_annotations(dataset / "annotator_1.csv", ids)
    second = read_annotations(dataset / "annotator_2.csv", ids)
    counts = Counter()
    for row in triplets:
        one = first[row["id"]]
        two = second[row["id"]]
        pair = one["choice"] + two["choice"]
        counts[pair] += 1
        agreed = pair in ("AA", "BB")
        row["text_a_is_closer"] = (pair == "AA") if agreed else None
        row["annotation_status"] = "consensus" if agreed else "disputed"
        row["annotations"] = {"annotator_1": one, "annotator_2": two}

    output = dataset / OUTPUT_NAME
    with TemporaryDirectory(dir=dataset) as temporary_dir:
        pending = Path(temporary_dir) / OUTPUT_NAME
        write_jsonl(pending, triplets)
        pending.replace(output)

    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-dir", type=Path, default=DATASET, help="Directory with the JSONL and both CSV sheets.")
    args = parser.parse_args()
    try:
        counts = export_annotations(args.dataset_dir)
    except (OSError, ValueError, KeyError, csv.Error) as error:
        parser.exit(1, f"Annotation export failed: {error}\n")

    agreed = counts["AA"] + counts["BB"]
    total = sum(counts.values())
    print(f"{OUTPUT_NAME}: {total} triplets, {agreed} consensus, {total - agreed} disputed")
    print(", ".join(f"{pair}: {counts[pair]}" for pair in ("AA", "AB", "BA", "BB")))


if __name__ == "__main__":
    main()
