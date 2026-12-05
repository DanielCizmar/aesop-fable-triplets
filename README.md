# Narrative Similarity in Aesop's Fables

Given an anchor fable and two candidates, choose the story with the more similar narrative. The task focuses on the central conflict, the sequence of events, and the outcome.

Version **1.0.0** contains **116 English triplets** sampled from one edition of Aesop's fables. The triplets use **174 distinct fables** from 312 processed texts. Two annotators reviewed every triplet and agreed on **110 of 116 (94.8%, Cohen's κ = 0.897)**.

[Annotated data](data/triplets_annotated.jsonl) · [Datasheet](docs/DATASHEET.md) · [Annotation interface](data/annotation.html) · [Contributing](CONTRIBUTING.md) · [License](LICENSE) · [Citation](CITATION.cff)

## Use the dataset

Load `data/triplets_annotated.jsonl` for evaluation. Each UTF-8 line is one JSON record. Use the 110 consensus records for binary accuracy. The six disputed records retain both annotations and can be used to study ambiguity.

```python
import json
from pathlib import Path

path = Path("data/triplets_annotated.jsonl")
with path.open(encoding="utf-8") as file:
    triplets = [json.loads(line) for line in file]

evaluation_set = [
    row for row in triplets if row["annotation_status"] == "consensus"
]
```

| Field | Meaning |
| --- | --- |
| `id` | Stable triplet identifier, such as `fable-0001`. |
| `anchor_id`, `story_a_id`, `story_b_id` | Story IDs that map to titles and source chapters in `data/stories.jsonl`. |
| `anchor_text`, `text_a`, `text_b` | Full texts in the original annotation order. |
| `annotation_status` | `consensus` if both annotators chose the same candidate, or `disputed` if their choices differed. |
| `text_a_is_closer` | `true` for A, `false` for B, and `null` for disputed triplets. |
| `annotations` | One entry per annotator, each with a `choice`, a `category`, and an English `note`. |

For a blind evaluation, use the three story text fields as input. Use one evaluation set for this version. All 174 sampled stories are connected through shared triplets, so splitting the existing sample into nonempty training and test sets would share stories across splits. The [datasheet](docs/DATASHEET.md) describes the sampling method, all six disagreements, and limitations.

## Repository contents

| Path | Contents |
| --- | --- |
| [`data/triplets_annotated.jsonl`](data/triplets_annotated.jsonl) | All 116 triplets with final labels and both annotations. |
| [`data/triplets.jsonl`](data/triplets.jsonl) | The same triplets in the same order, with empty labels for blind annotation. |
| [`data/stories.jsonl`](data/stories.jsonl) | The 312 processed fables with titles, word counts, and source links. |
| [`data/annotator_1.csv`](data/annotator_1.csv), [`data/annotator_2.csv`](data/annotator_2.csv) | Individual A/B choices, categories, and notes translated from Slovak. |
| [`data/motifs.json`](data/motifs.json), [`data/statistics.json`](data/statistics.json) | Motif groups and build statistics, including the source hash and random seed. |
| [`data/annotation.html`](data/annotation.html) | Browser-based interface for reading and annotating the triplets. |
| [`scripts/`](scripts/) | Dataset builder, annotation exporter, validation script, and HTML template. |

## Verify or rebuild

Run the commands from the repository root with Python 3.12 or later. The scripts use only the standard library.

```bash
python scripts/validate_dataset.py
```

The validator runs offline. It checks story references, reproduces the triplet sample from the bundled stories and motifs, and compares the regenerated annotation page and final export with the checked-in copies. The same check runs on GitHub Actions for pushes and pull requests.

To rebuild the dataset from the source edition, run:

```bash
python scripts/build_bonus_dataset.py
python scripts/export_bonus_annotations.py
python scripts/validate_dataset.py
```

The builder downloads the pinned Project Gutenberg HTML and verifies its SHA-256 hash. Use `--source path/to/source.html` if you have the exact HTML locally. Use `--annotation-only` to regenerate the browser page from the existing triplets without downloading the source. The build [statistics](data/statistics.json) describe the unlabelled sample, so `human_labels: 0` refers to that file's generation step.

## License and citation

The authors' original dataset contributions are available under **CC BY 4.0**. The fable texts come from George Fyler Townsend's English translation. Project Gutenberg lists this edition as public domain in the United States. [License and attribution details](LICENSE) · [Source edition](https://www.gutenberg.org/ebooks/21)

**Martin Duračka, Daniel Čižmár, and Slavomír Hodor** are students at the Institute of Artificial Intelligence (IAI / ÚUI), Faculty of Electrical Engineering and Informatics, Technical University of Košice (TUKE), Slovakia. [Institute of Artificial Intelligence](https://uui.fei.tuke.sk/en)

Duračka, M., Čižmár, D., & Hodor, S. (2026). *Narrative Similarity in Aesop's Fables* (Version 1.0.0) [Dataset]. Institute of Artificial Intelligence, Technical University of Košice. [Machine-readable citation](CITATION.cff)
