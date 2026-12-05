# Contributing

Open a GitHub issue for a source text error, a broken link, or an annotation concern. Include the dataset version and the affected triplet ID (`fable-…`) or story ID (`aesop-…`).

- For a source error, link to the original chapter and describe the difference.
- For an annotation concern, identify the candidate you would choose and explain which plot events, motivations, or outcomes support that choice. If both candidates are plausible, explain what makes the comparison ambiguous.
- For a documentation or code fix, open a pull request with a brief description of the change and how you checked it.

The two annotation CSVs record the original human judgements. Propose a different judgement in an issue before changing a label. If a data correction is accepted, keep the original votes recoverable and document the affected IDs and the reason for the change in the next release.

## Check changes locally

Use Python 3.12 or later and run the offline validation from the repository root.

```bash
python scripts/validate_dataset.py
```

Edit `scripts/bonus_annotation_page.html` to change the annotation interface, then regenerate `data/annotation.html` with `python scripts/build_bonus_dataset.py --annotation-only`. Regenerate the annotated JSONL from the CSVs with `python scripts/export_bonus_annotations.py`. Include the regenerated files with the source changes so they can be reviewed and reproduced together.

The [datasheet](docs/DATASHEET.md) describes the annotation rules, sample construction, and known limitations.
