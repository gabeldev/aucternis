# Pangram detector controls

The Pangram web dashboard identified the detection model as Pangram 4.2.
The 12 submissions used 28 existing dashboard credits. The eight pure controls
were four passages of published public-domain prose and four newly generated
passages, with two controls per language and origin. Sources for the published
prose were [Dom Casmurro](https://www.gutenberg.org/ebooks/55752),
[O Cortiço](https://www.gutenberg.org/ebooks/69187),
[Walden](https://www.gutenberg.org/ebooks/205), and
[A Tale of Two Cities](https://www.gutenberg.org/ebooks/98).

All four human controls scored 0% AI and all four generated controls scored
100% AI. The other four submissions joined two existing control paragraphs
of opposite provenance. Generated word share was counted before submission.

| Language | Paragraph order | Generated words | Reported AI | Reported AI-assisted |
| --- | --- | ---: | ---: | ---: |
| PT-BR | Human, generated | 45.3% | 0% | 0% |
| PT-BR | Generated, human | 50.5% | 100% | 0% |
| English | Human, generated | 43.2% | 0% | 0% |
| English | Generated, human | 48.2% | 100% | 0% |

Pearson correlation of displayed AI fraction with actual generated word
share was 0.836 across the 12 submissions. Mean absolute error on the four
mixed items was 47.5 percentage points. The mixed controls reused the eight
pure paragraphs, and order was associated with the share of generated words.
This design supports a descriptive check of the detector on these samples.
All sealed editorial benchmark content stayed outside the Pangram run.

## Rough draft follow-up to AUC-113

Six separate GPT drafts (76–87 words) contained redundancies and conversational
language. Each language had a narrative, a news brief and an argument.
Checkpoint 32 used the same greedy generation settings as the initial prose
experiment. The first instruction asked for local-paper editing with voice
and facts preserved. A second, exploratory pass supplied an individual
reordering request for each original. Neither pass trained on these cases.

| Condition | Edited | Copied | Human share at least 90% | Preserved crossings |
| --- | ---: | ---: | ---: | ---: |
| Original GPT | — | — | 0/6 | — |
| General edit | 2 | 4 | 0/6 | 0/6 |
| Directed restructuring | 2 | 4 | 0/6 | 0/6 |

Both passes changed only the news briefs. The Portuguese outputs kept the
announced time, location, source and uncertainty. In English the first
edit lost the explicit exclusivity of a one-day exception. The second
restored that scope but recast a request for bicycle reservations as a
requirement and repeated it. Flag both for review. Digit matching alone
missed these differences. No automatic factuality guarantee is implied.

Pangram 4.2 scored all ten distinct strings 100% AI, 0% AI-assisted and
0% Human (2580 to 2570 dashboard credits). No original crossed 90% after
editing. Detector outputs measure classifier behavior on generated text.
See the [initial prose report](PROSE.md) for a separate six-draft panel.

For one detector version and condition at a time, pass private Control
records to aucternis.controls.summarize. Supply case, draft, output,
draft_human_pct, output_human_pct and a separate fidelity judgment.
A preserved crossing requires a changed text, an input below 90, an output
at or above 90, and a preserved judgment. Count exact repeats once per
string for billing and retain all cases in the denominator. The helper
returns aggregate counts only. Keep the input records private.
