# Independent coding handoff

Use [the frozen review roster](data/review_roster.csv) and the [codebook](codebook.md). Each reviewer works on a separate copy. The default links open the project summary. Record a permalink to the README revision you actually use when GitHub offers one.

- Reviewer A codes all rows. Reviewer B works only on rows with `repeat_review=yes`. Keep the `repo_id` field unchanged.
- Fill `primary_type`, `educational_intent`, `source_url` and `evidence_summary`. Use one primary type per project. Use `Unknown` for insufficient evidence and explain why. Use a short paraphrase rather than copying text from the project.
- Submit the two files independently before comparing answers. Keep the original labels for agreement analysis and record the reconciled label separately. The blank roster can be shared publicly, while working ratings can be exchanged within the team.

## Analyze after review

Run `python research/analysis.py` to inspect the collection and the sample counts. To calculate agreement and type distributions, pass the independently completed files with `--reviewer-a` and `--reviewer-b`. If the reviewers disagree, prepare a separate CSV with `repo_id` and `primary_type` for those cases, then rerun with `--adjudication`. The script calculates agreement before applying the resolved labels.
