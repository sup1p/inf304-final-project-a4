# Provisional classification pass

The coding file contains one row per unique project in the frozen Week XIV roster. It is a single **Codex-assisted** pass, using conservative text rules with case-specific corrections. It is suitable for provisional counts and reviewing evidence. The independent review roster remains available separately.

## Evidence

- A4 descriptions and topics come from the collection snapshot. For the supplemental cohorts, use the available README when the A4 description is absent.
- Reuse saved README excerpts when available. Otherwise check README.md on the public GitHub default branch without authentication. A supplementary check for alternative filenames reached the unauthenticated REST API rate limit. The frozen labels use the available saved excerpts and direct-path results. The evidence file retains the checked URL, its retrieval status and the available date. A 404 on this path leaves open the possibility of absent documentation, another filename, or a changed path.
- Direct signals in the description take priority. The README introduction is a fallback. Confirm a primary artifact from the explanatory text and leave vague names and generic scaffolds unresolved. Conflicting or insufficient evidence maps to **Unknown**. The label_basis field distinguishes rule suggestions from case-specific Codex review.
- Evidence notes summarize the reason for each label. The files in the public repository contain links and paraphrases. Local README excerpts are outside the public deliverable.

## Interpretation

A single pass cannot establish agreement between reviewers. Counts are **provisional**, and Unknown remains in the denominator. Differences across the location, leaderboard-owned, and external samples can reflect differences in documentation coverage. The education indicator records evidence of a project being made as an exercise or for instruction, distinct from an application that teaches its users.

To reproduce the tables from the frozen labels:

```bash
python research/analysis.py --provisional research/data/codex_first_pass.csv
```

For independent coding, use the original [blank roster](data/review_roster.csv) and [instructions](review-instructions.md). Reviewers should work without the draft labels until they submit their decisions.
