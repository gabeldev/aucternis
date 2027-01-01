# AUC-112 bilingual continuation

The fixed endpoint is step 28. The private Colab bundle contains 19 PT-BR and
7 English training pairs, up from 8 and 1 respectively. Four validation
records are unchanged. The 15-case AUC-111 archive is supplied separately
after training. The notebook verifies the archive payload against the same
digest, checks all previous bundle records and permits only training additions.

The 17 new edits come from two existing training families. They are historical
technical prose revisions with commit-level authorship, retained source
notices and private research review. One duplicate was excluded. Maximum
normalized word-trigram containment against prior pilot, expanded holdout
and other additions was 0.04. No new scan of the four external legacy
artifacts was available. Dotti screened another 11 candidates independently,
recommended nine and withheld two. That queue remains separate pending
reconciliation and legacy checks. Do not add these counts together.

Training revision 26f340f2b2f1a03d50c3f5f4cfc911dd901dcd5f uses
--extend-from with --expand-from-corpus set to the previous Colab fingerprint.
It restores checkpoint state, restarts the iterator on the changed dataset,
and keeps all model, optimizer configuration and software checks. The
restored terminal learning rate may leave the first update at zero.
The endpoint and the two generated controls were fixed before training.
Each control is original GPT-generated prose, one per language, with a
384-token generation ceiling for all variants. The sealed benchmark keeps
the previous 192-token ceiling and scoring protocol. Detector labels are
measurements only. No training or sealed passages go to the dashboard.

## Observations

The L4 restored step 16. Step 17 logged zero learning rate and steps 18–28
had positive rates. Training runtime was 70.31 s and peak allocated GPU memory
was 8,397,683,712 bytes. Validation loss rose from 0.057430 to 0.063179.
The previous 30 baseline and step-16 observations reproduced exactly.

| Language | Condition | Similarity | Reference NLL | Exact | Cap reached |
| --- | --- | ---: | ---: | ---: | ---: |
| PT-BR | Base | 0.889869 | 0.397840 | 1/6 | 0 |
| PT-BR | Step 16 | 0.910502 | 0.266925 | 2/6 | 0 |
| PT-BR | Step 28 | 0.910502 | 0.258418 | 2/6 | 0 |
| EN | Base | 0.970439 | 0.121769 | 0/9 | 0 |
| EN | Step 16 | 0.988971 | 0.038957 | 6/9 | 0 |
| EN | Step 28 | 0.987086 | 0.038889 | 5/9 | 1 |

All three retained 10/10 PT and 6/6 English anchor occurrences. The cap hit
is included. Keep step 16 as the editing baseline. The slightly lower
teacher-forced losses at step 28 did not translate into improved generation.
Repeated use of these cases limits their value for future model selection.

## Generated controls

Both adapters made the same small first-sentence change in Portuguese and
copied the English draft exactly. The base edited both drafts. Pangram 4.2
returned 100% AI, 0% AI-assisted and 0% Human for all five distinct strings
across eight conditions. Identical texts were measured once. Two generated
documents cannot estimate population performance or establish authorship.

### Exploratory rewrite after the standard edit

A separate instruction asked for a short local news story led by the discovery,
with concrete language, 80–120 words, no new facts and all qualifications
preserved. Each model rewrote both GPT controls once with the same greedy
384-token limit. All six distinct outputs received 100% AI and 0% Human.
Step 28 suggested unverified staffing benefits in Portuguese and invented
a change of purpose to a quiet study zone in English. The drafts support
neither inference. These are qualitative checks by the operator, without
blinded human ratings. Human-share scores were constant, so correlation
with edit magnitude is undefined. The dashboard spent 18 credits across
11 distinct strings. No API calls or purchases were made.
