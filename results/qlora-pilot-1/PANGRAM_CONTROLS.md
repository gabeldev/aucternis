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
