# Datasheet for Narrative Similarity in Aesop's Fables

[Back to the dataset overview](../README.md)

## Source and Processing

The source is one edition of *Three Hundred Aesop’s Fables*, translated into English by George Fyler Townsend (1814–1900). The identifier `aesop-001` corresponds to chapter `chap01` in the source. Each source link points to a specific fable. [Edition catalogue](https://www.gutenberg.org/ebooks/21)

1. The script downloads the HTML and verifies its SHA-256 hash. It identifies 312 stories using chapter markers and extracts the text from their paragraphs. It excludes the table of contents, preface, biography, and technical headers.
2. The script decodes HTML entities, normalises Unicode and whitespace, and preserves paragraph boundaries. Using a list of chapter IDs, it removes 113 standalone morals and one moral at the end of a paragraph. Dialogue and plot resolutions are preserved. Other morals woven into the narrative may remain.
3. The length filter accepts stories of 30 to 450 words. The duplicate check uses Jaccard similarity over word trigrams with a threshold of 0.55. All stories in this source version passed both filters.
4. For each anchor, one candidate comes from the same plot motif group. The second comes from a different group or from outside the groups and is similar in length to the first. The script uses TF-IDF to sample cases where the second candidate has higher, similar, or lower lexical similarity to the anchor. Each unordered set of three stories occurs at most once.
5. The same-motif candidate appears in position A 58 times and in position B 58 times, shuffled with seed 42. The annotation input contains the story IDs and texts with empty labels. The shared motif served as a hypothesis for selecting the triplet.

The 116 triplets cover 174 distinct fables, with lengths ranging from 36 to 384 words and a median of 96. The contrast candidate had higher TF-IDF cosine similarity to the anchor by more than 0.02 in 28 triplets, and the same-motif candidate had the higher score by that margin in 43. The remaining 45 had a gap of at most 0.02.

## Annotation

### Decision rules

1. Read the anchor and both candidates. Compare the central conflict or motivation, the sequence of events and how one event leads to another, and the outcome for the characters.
2. Choose the candidate whose plot is closer overall. Shared animals, settings, or vocabulary alone provide weak evidence of a shared plot. When the aspects point in different directions, record which similarity tipped the decision.
3. Confirm A or B. If both candidates are about equally close, the interface still records an A/B choice and offers the `ambiguity` category for noting that the choice was close.

### Annotation procedure

Open [annotation.html](../data/annotation.html) and select annotator 1 or 2. The instructions ask each annotator to work independently and discuss choices only after both have finished. The page shows the anchor and candidates in the same fixed A/B order for both annotators. It hides the motif-based candidate selection and saves progress separately for each annotator slot. Compare the completed sheets before making any joint decisions.

**Download CSV** exports `annotator_1.csv` or `annotator_2.csv` with the columns `id`, `choice`, `category`, and `note`. Choice `A` corresponds to `true` in `text_a_is_closer` and choice `B` to `false`. A blank choice indicates an unconfirmed item. **Import CSV** also supports older sheets with Slovak column names, including versions without a category column.

### Agreement and human review

Both completed sheets contain 116 valid choices and 116 notes each. The annotators agreed on 110 triplets (94.8%, Cohen's κ = 0.897), measured on the original choices before applying the consensus rule. The choice pairs for annotator 1 and annotator 2 were A/A 54, A/B 4, B/A 2, and B/B 56.

The final export records each annotator's choice, category, and note under `annotations.annotator_1` and `annotations.annotator_2`. For `annotation_status: "consensus"`, `text_a_is_closer` is the shared binary choice. For `"disputed"`, the value is `null`. Use the 110 consensus items for binary evaluation. At least one annotator flagged each of the six disputed triplets as ambiguous.

The interface offers six categories for recording what informed a choice. These are `course_of_action`, `theme`, `outcome`, `ambiguity`, `surface_similarity`, and `other`. The two annotators used the first four in this version.

An AI assistant drafted the groups of plot motifs used during sampling and translated the Slovak annotation notes into English. The labels come from the human A/B choices in the two sheets. Of the 110 consensus choices, 107 selected the same-motif candidate and three selected the contrast candidate (`fable-0043`, `fable-0053`, and `fable-0101`).

## Disagreement Analysis

The six disagreements accounted for 5.2% of the 116 triplets. Both annotators flagged ambiguity in three cases, and one annotator flagged it in each of the other three. The table summarises their recorded reasons alongside the fable texts. All six items retain both votes with status `disputed` and label `null`. They are excluded from binary scoring.

| Triplet and anchor | Annotator 1 | Annotator 2 |
|---|---|---|
| `fable-0001`, *The Swollen Fox* | **B, *The Crow and the Serpent*.** The promise of an easy meal motivates both hungry animals and puts them in danger. | **A, *The Ass and the Frogs*.** A burden leaves the ass unable to get up, much as the fox's swollen belly leaves it unable to get out. In both fables, another animal hears the trapped character's complaints. |
| `fable-0037`, *The Ass and His Masters* | **A, *The Horse and the Stag*.** The animal seeks help to improve its position and ends up under greater human control. | **B, *The Fox and the Bramble*.** The fox grabs at an apparent means of rescue and makes its situation worse. This echoes the ass's repeated attempts to escape a bad situation by choosing a remedy that backfires. |
| `fable-0076`, *The Fox and the Crane* | **A, *The Eagle and the Fox*.** The loss of the fox's young is answered by the loss of the eagle's young. That symmetry recalls the two dinners, where the crane returns the fox's treatment in kind. | **B, *The Lion, the Wolf, and the Fox*.** The wronged fox devises and carries out a response by persuading the lion to act against the wolf. The crane likewise plans its own retaliation. In A, the fox's opportunity arises by chance. |
| `fable-0090`, *The Lion, the Wolf, and the Fox* | **A, *The Birdcatcher, the Partridge, and the Cock*.** The partridge persuades the birdcatcher to spare it, shifting the danger to the cock. The anchor also has a character persuade the one who controls its fate and redirect the threat. | **B, *The Fox and the Goat*.** In both fables, the fox invents a persuasive ruse that secures its own escape at another animal's expense. |
| `fable-0104`, *The Spendthrift and the Swallow* | **B, *The Milk-Woman and Her Pail*.** The spendthrift and the milkmaid act as though a favourable future is certain, then lose something they already had. | **A, *The One-Eyed Doe*.** The spendthrift discounts the possibility of renewed cold, just as the doe discounts danger from the sea. Both are caught off guard by the threat they overlooked. |
| `fable-0113`, *The Crow and the Serpent* | **A, *The Flies and the Honey-Pot*.** Both the crow and the flies are drawn to what looks like an easy meal, and that choice proves fatal. | **B, *The Farmer and the Snake*.** Both the crow and the farmer underestimate a motionless snake and die after handling it and being bitten. |

Two triplets illustrate the trade-off between a shared motive and a closer sequence of events. In `fable-0001`, hunger links the fox to the crow, while becoming trapped and being heard links it to the ass. In `fable-0113`, the easy meal links the crow to the flies, while the fatal encounter with a seemingly harmless snake links it to the farmer. The other cases show how the similarity judgement can depend on the kind of harm that follows, whether a character plans its own retaliation, or how it shifts danger onto someone else. The notes support both choices through specific details of the plots.

## Limitations

The triplets were sampled by plot motif from a single historical collection of short English fables. Animal characters, simple plots, period vocabulary, and short narrative arcs are common. Results describe performance on this sample and genre. The candidate selection uses plot motifs and lexical contrast, so it differs from a random sample of all triplets in the source collection.

Individual stories recur in different roles across triplets. All 174 sampled stories are in one connected component when stories in the same triplet are linked. To create a story-disjoint training and test split, construct an independent sample or remove triplets to break those connections. Report any such filtering alongside the split.

The six disagreements show that multiple candidates can share relevant aspects of the anchor. A consensus label records the two annotators' decision on the presented choices, and the original notes give context for that decision.
