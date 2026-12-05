"""Verify the bundled dataset and reproduce its derived files offline."""

import json
from pathlib import Path
from shutil import copyfile
import sys
from tempfile import TemporaryDirectory

from build_bonus_dataset import DATASET, build_triplets, write_annotation_page
from export_bonus_annotations import OUTPUT_NAME, export_annotations


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def validate():
    story_rows = read_jsonl(DATASET / "stories.jsonl")
    stories = {row["id"]: row for row in story_rows}
    if not stories or len(stories) != len(story_rows):
        raise ValueError("stories.jsonl must contain a nonempty collection with unique IDs.")

    motifs = json.loads((DATASET / "motifs.json").read_text(encoding="utf-8"))
    triplets = read_jsonl(DATASET / "triplets.jsonl")
    expected_triplets, lexical_counts = build_triplets(stories, motifs)
    if triplets != expected_triplets:
        raise ValueError("triplets.jsonl does not match the sample generated from stories.jsonl and motifs.json.")

    stats = json.loads((DATASET / "statistics.json").read_text(encoding="utf-8"))
    story_fields = ("anchor_id", "story_a_id", "story_b_id")
    used_stories = {row[field] for row in triplets for field in story_fields}
    expected_stats = {
        "candidate_pool": len(stories),
        "plot_motifs": len(motifs),
        "triplets": len(triplets),
        "distinct_stories_in_triplets": len(used_stories),
        "lexical_contrast_relative_to_motif_peer": dict(lexical_counts),
        "human_labels": 0,
    }
    for key, value in expected_stats.items():
        if stats.get(key) != value:
            raise ValueError(f"statistics.json has an incorrect value for {key!r}. Expected {value!r}.")

    with TemporaryDirectory() as temporary_dir:
        directory = Path(temporary_dir)
        for name in ("triplets.jsonl", "annotator_1.csv", "annotator_2.csv"):
            copyfile(DATASET / name, directory / name)
        write_annotation_page(directory, triplets)
        counts = export_annotations(directory)
        for name in ("annotation.html", OUTPUT_NAME):
            if (directory / name).read_bytes() != (DATASET / name).read_bytes():
                raise ValueError(f"{name} differs from regenerated output. See CONTRIBUTING.md.")

    agreed = counts["AA"] + counts["BB"]
    disputed = counts["AB"] + counts["BA"]
    print(f"Validated {len(stories)} stories and {len(triplets)} triplets.")
    print(f"Verified the annotation page and export with {agreed} consensus and {disputed} disputed items.")


if __name__ == "__main__":
    try:
        validate()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Dataset validation failed: {error}")
