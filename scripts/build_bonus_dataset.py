"""Build the unlabelled fable triplets from the pinned nineteenth-century edition."""

import argparse
from collections import Counter
import hashlib
from html import unescape
import json
import math
from pathlib import Path
import random
import re
from statistics import median
import unicodedata
from urllib.request import urlopen

DATASET = Path(__file__).resolve().parents[1] / "data"
PAGE_TEMPLATE = Path(__file__).with_name("bonus_annotation_page.html")
SOURCE_URL = "https://www.gutenberg.org/cache/epub/21/pg21-images.html"
SOURCE_SHA256 = "e5e1c7a919a1ba8992d3df0e80d8beef2253a16684ca80bd2eaf706fe931d133"
SEED = 42

# These chapter IDs end with a separate editorial moral. Keep the final
# paragraph in the other chapters, including dialogue and narrative outcomes.
EDITORIAL_MORALS = set(map(int, """
    04 06 08 10 12 13 17 20 22 23 24 25 27 28 30 31 32 33 35 36 37 38 41 42
    47 49 50 54 55 58 59 60 61 62 67 72 80 83 85 89 90 91 93 94 95 96 98 101
    102 105 109 111 113 115 117 118 119 121 124 125 129 132 137 139 141 148
    151 152 153 159 160 163 166 168 170 171 175 176 177 178 181 182 183 185
    190 192 193 202 203 207 209 215 225 230 233 234 236 243 255 263 264 265
    266 267 270 278 284 290 296 302 303 304 305
""".split()))
INLINE_MORALS = {2: " The tyrant will always find a pretext for his tyranny."}

# On the pinned edition the story headings mark chapter boundaries, and prose
# appears in plain <p> elements. The contents, preface and biographies lack
# these headings. This parser is deliberately specific to the pinned source.
CHAPTER = re.compile(r'<h2><a id="(chap\d+)"></a>(.*?)</h2>(.*?)</div><!--end chapter-->', re.S)
PARAGRAPH = re.compile(r"<p>(.*?)</p>", re.S)
WORD = re.compile(r"[^\W\d_]+", re.UNICODE)


def plain_text(markup):
    text = unescape(re.sub(r"<[^>]+>", " ", markup))
    return " ".join(unicodedata.normalize("NFC", text).split())


def jaccard(a, b):
    return len(a & b) / len(a | b) if a or b else 0.0


def extract_stories(source):
    if hashlib.sha256(source).hexdigest() != SOURCE_SHA256:
        raise ValueError("Source SHA-256 differs from the recorded edition. Use the original HTML with --source.")
    chapters = CHAPTER.findall(source.decode("utf-8-sig"))
    if len(chapters) != 312 or len({chapter for chapter, _, _ in chapters}) != len(chapters):
        raise ValueError("Unexpected chapter count or duplicate chapter identifiers.")

    stories, shingles, discarded = {}, {}, Counter()
    for chapter, title_markup, body in chapters:
        number = int(chapter.removeprefix("chap"))
        paragraphs = [plain_text(paragraph) for paragraph in PARAGRAPH.findall(body)]
        if number in EDITORIAL_MORALS:
            if len(paragraphs) < 2:
                raise ValueError(f"Expected a separate moral in chapter {chapter}.")
            paragraphs.pop()
        if number in INLINE_MORALS:
            moral = INLINE_MORALS[number]
            if not paragraphs[-1].endswith(moral):
                raise ValueError(f"Expected an inline moral in chapter {chapter}.")
            paragraphs[-1] = paragraphs[-1].removesuffix(moral)
        text = "\n\n".join(paragraph for paragraph in paragraphs if paragraph)
        words = WORD.findall(text.casefold())
        if not 30 <= len(words) <= 450:
            discarded["length"] += 1
            continue
        trigrams = set(zip(words, words[1:], words[2:]))
        if any(jaccard(trigrams, earlier) >= 0.55 for earlier in shingles.values()):
            discarded["near_duplicate"] += 1
            continue
        story_id = f"aesop-{number:03d}"
        stories[story_id] = {
            "id": story_id,
            "title": plain_text(title_markup),
            "text": text,
            "source_url": f"{SOURCE_URL}#{chapter}",
            "word_count": len(words),
        }
        shingles[story_id] = trigrams
    return stories, discarded


def lexical_vectors(stories):
    """Use normalized TF-IDF solely to sample lexical contrast cases."""
    counts = {story_id: Counter(WORD.findall(story["text"].casefold())) for story_id, story in stories.items()}
    frequencies = Counter(word for bag in counts.values() for word in bag)
    idf = {word: math.log((len(stories) + 1) / (frequency + 1)) + 1 for word, frequency in frequencies.items()}
    vectors = {}
    for story_id, bag in counts.items():
        weights = {word: (1 + math.log(count)) * idf[word] for word, count in bag.items()}
        norm = math.sqrt(sum(weight ** 2 for weight in weights.values()))
        vectors[story_id] = {word: weight / norm for word, weight in weights.items()}
    return vectors


def lexical_similarity(left, right):
    return sum(weight * right.get(word, 0) for word, weight in left.items())


def build_triplets(stories, motifs):
    rng = random.Random(SEED)
    anchor_pairs = []
    used_anchors = set()
    for chapters in motifs.values():
        group = [f"aesop-{number:03d}" for number in chapters]
        if len(set(group)) != len(group) or len(group) < 2 or not set(group) <= stories.keys():
            raise ValueError(f"Invalid or filtered-out story in motif group: {group}")
        if used_anchors.intersection(group):
            raise ValueError(f"Each anchor must belong to one motif: {group}")
        used_anchors.update(group)
        rng.shuffle(group)
        for index, anchor in enumerate(group):
            anchor_pairs.append((anchor, group[(index + 1) % len(group)], set(group)))

    rng.shuffle(anchor_pairs)
    vectors = lexical_vectors(stories)
    contrast_counts, lexical_counts = Counter(), Counter()
    proposal_sides = [index % 2 == 0 for index in range(len(anchor_pairs))]
    rng.shuffle(proposal_sides)
    contrast_modes = [index % 3 for index in range(len(anchor_pairs))]
    rng.shuffle(contrast_modes)
    triplets = []
    used_story_sets = set()
    for index, (anchor, peer, group) in enumerate(anchor_pairs):
        peer_length = stories[peer]["word_count"]
        peer_score = lexical_similarity(vectors[anchor], vectors[peer])
        # Sample a contrast approximately matching the other candidate's length.
        # Vary the lexical difference around zero to avoid an always-positive
        # or always-negative relationship with the semantic design hypothesis.
        target_gap = (0.12, 0.0, -0.07)[contrast_modes[index]]
        eligible = []
        for other, story in stories.items():
            length_ratio = story["word_count"] / peer_length
            if other in group or contrast_counts[other] >= 2 or not 0.70 <= length_ratio <= 1.43:
                continue
            if frozenset((anchor, peer, other)) in used_story_sets:
                continue
            gap = lexical_similarity(vectors[anchor], vectors[other]) - peer_score
            eligible.append((abs(gap - target_gap), other, gap))
        if not eligible:
            raise ValueError(f"No length-matched contrast for {anchor} and {peer}.")
        _, contrast, gap = rng.choice(sorted(eligible)[:3])
        contrast_counts[contrast] += 1
        used_story_sets.add(frozenset((anchor, peer, contrast)))
        bucket = "contrast_higher" if gap > 0.02 else "peer_higher" if gap < -0.02 else "within_0.02"
        lexical_counts[bucket] += 1
        a, b = (peer, contrast) if proposal_sides[index] else (contrast, peer)
        triplets.append({
            "id": f"fable-{index + 1:04d}",
            "anchor_id": anchor,
            "story_a_id": a,
            "story_b_id": b,
            "anchor_text": stories[anchor]["text"],
            "text_a": stories[a]["text"],
            "text_b": stories[b]["text"],
            "text_a_is_closer": None,
        })
    return triplets, lexical_counts


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_annotation_page(directory, triplets):
    items = [
        {"id": row["id"], "anchor": row["anchor_text"], "a": row["text_a"], "b": row["text_b"]}
        for row in triplets
    ]
    data = json.dumps(items, ensure_ascii=False).replace("<", "\\u003c")
    page = PAGE_TEMPLATE.read_text(encoding="utf-8").replace("/*ITEMS*/[]", data)
    (directory / "annotation.html").write_text(page, encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Use a local copy of the exact source HTML.")
    parser.add_argument("--out", type=Path, default=DATASET, help="Directory for generated files.")
    parser.add_argument("--annotation-only", action="store_true", help="Build the page from existing triplets.jsonl in --out.")
    args = parser.parse_args()
    if args.annotation_only:
        triplets = [
            json.loads(line)
            for line in (args.out / "triplets.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        write_annotation_page(args.out, triplets)
        return

    if args.source:
        source = args.source.read_bytes()
    else:
        with urlopen(SOURCE_URL, timeout=30) as response:
            source = response.read()
    stories, discarded = extract_stories(source)
    motifs = json.loads((DATASET / "motifs.json").read_text(encoding="utf-8"))
    triplets, lexical_counts = build_triplets(stories, motifs)
    included = {row[field] for row in triplets for field in ("anchor_id", "story_a_id", "story_b_id")}
    lengths = [stories[story_id]["word_count"] for story_id in included]
    summary = {
        "source_url": SOURCE_URL,
        "source_sha256": SOURCE_SHA256,
        "seed": SEED,
        "source_chapters": 312,
        "standalone_morals_removed": len(EDITORIAL_MORALS),
        "inline_morals_removed": len(INLINE_MORALS),
        "dropped_by_length": discarded["length"],
        "dropped_as_near_duplicates": discarded["near_duplicate"],
        "candidate_pool": len(stories),
        "plot_motifs": len(motifs),
        "triplets": len(triplets),
        "distinct_stories_in_triplets": len(included),
        "words_in_triplet_stories": {"min": min(lengths), "median": median(lengths), "max": max(lengths)},
        "lexical_contrast_relative_to_motif_peer": dict(sorted(lexical_counts.items())),
        "human_labels": 0,
    }
    args.out.mkdir(parents=True, exist_ok=True)
    write_jsonl(args.out / "stories.jsonl", stories.values())
    write_jsonl(args.out / "triplets.jsonl", triplets)
    write_annotation_page(args.out, triplets)
    with (args.out / "statistics.json").open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
