# What Do Developers in Kazakhstan Build on GitHub?

Working manuscript. The classification results and the independent-review results are pending.

## Abstract

We study the purposes of public repositories associated with GitHub profiles that list locations in Kazakhstan. The primary sampling frame comprises 2,349 cleaned repositories and 568 owners. From this frame we draw one repository for each of 240 selected owners and apply a codebook that records the primary project type and educational intent separately. As a supplemental comparison, we use a frozen public-commits leaderboard to identify owned projects and external contribution targets for 100 ranked accounts. We recover observable public pushes and opened pull requests through GitHub's public event interface. Project-type estimates and reliability results will be added after independent coding and adjudication.

**Keywords** GitHub, repository mining, Kazakhstan, project purpose, public contributions

## Introduction

Programming-language statistics describe the technologies people use. They leave open a question about the outputs of that work. The same language can appear in an application, a library, a tutorial, or a research artifact, and these outcomes matter to people looking for projects, teaching examples and opportunities to contribute.

We examine repository purpose in two frames. The primary frame is a profile-based sample from public GitHub accounts associated with Kazakhstan. The supplemental cohort comes from a frozen public-commits leaderboard. This second cohort adds a distinction between repositories a person owns and repositories maintained by other accounts to which they visibly contributed. We treat these as distinct observations, and interpret them in the context of the collection window and each frame's coverage.

## Related work

Repository mining studies have documented both the usefulness and the limits of GitHub data. Kalliamvakou et al. showed that repositories support varied uses and that visible activity may leave out actions researchers are trying to measure. Munaiah et al. developed indicators of engineered software projects. Pfeiffer distinguished code, data and documentation within repositories. These distinctions inform our choice to preserve learning and content projects in the frame and report what the evidence can establish for each sampled project.

Li et al. linked language use to software functionality using descriptions, topics and README material. Prana et al. studied how README content varies by section. Repository topic recommendation and GitRanking also rely on textual evidence. We use these sources as guidance for a small manually coded study that keeps educational intent distinct from the primary artifact type.

The GitHub Innovation Graph describes language and activity metrics for Kazakhstan. Bayan's study of an Astana hackathon examines a well-defined event cohort. Our profile-based snapshot covers a broader set of public repositories. The leaderboard extension traces visible public contribution events and adds a second view of the work.

Full source notes and links are in [related-work.md](related-work.md), with the review and data definitions in [week-14-methods.md](week-14-methods.md).

## Methods

The frozen course snapshot provides the main frame. We exclude pilot owners and select 240 additional owners without replacement with a fixed seed. We select one eligible repository per owner. The codebook, sample draw and evidence roster are reproducible from the repository.

We take the first 100 accounts in the public-commits column of the leaderboard snapshot. For each account, we capture eligible public owned repositories and inspect public push and opened pull-request events in others' repositories in the defined time window. We report coverage and event caps. A sampled subset of the owned and external projects will be coded using the same codebook.

Two reviewers independently assess the 60 selected overlap cases from the main sample. We will calculate raw agreement and Cohen's kappa from the original labels and record adjudicated disagreement separately. Unknown has an explicit role in the estimand and will be reported in the full type distribution.

## Results

The main draw contains 240 repository observations. We retrieved both public REST responses for 100 of 100 leaderboard accounts. The owned inventory contains 1121 account-project records from 100 accounts (1121 distinct repositories). The external inventory contains 86 account-project records from 42 accounts (86 distinct repositories). The public event observation window is 2026-11-09 to 2026-12-08 UTC, and 36 accounts reached the event page cap. The coding draw has 100 owned and 42 external observations.

Among owned repositories, TypeScript was the most frequent recorded primary language (183 repositories), followed by Python (180). In the external inventory we observed 29 repository pairs with a push only, 30 with an opened PR only, and 27 with both signals. Those counts describe API observations and the projects they make visible. Project-type counts and inter-reviewer agreement are pending.

## Discussion and limitations

The original GitHub search relied on self-reported location, returned limited results and emphasized recent pushes. Public-only and personal-owner filters shape the observed distribution. README evidence can be absent, generic or updated since the course snapshot. The leaderboard first filters by followers. Its event feed contains a limited recent history and measures visible push and pull-request activity. Repository ownership is the observed relationship, including repositories transferred before collection. Results will be framed as distributions under these data and sampling rules.


## Conclusion

The profile-based and leaderboard cohorts make it possible to describe different views of public development activity. The main conclusions about the most common project types and the contrast between owned and external projects depend on the completed coding and agreement check.

## Data and materials availability

The course snapshot, frozen leaderboard manifest, analysis scripts and blank review roster are in the [project repository](https://github.com/sup1p/inf304-final-project-a4/tree/main/research). The final version will state which annotation and adjudication artifacts accompany the manuscript after the team verifies them.
