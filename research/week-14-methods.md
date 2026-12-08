# Week 14 literature review and methods

## Research questions

1. What types of projects appear in public repositories owned by GitHub users who list a Kazakhstan location, and which primary languages appear within each type?
2. Among the top 100 accounts in a frozen Kazakhstan leaderboard, which public projects do they own, and which public projects owned by others have a visible push or opened pull request from them? How do the distributions differ across these two relationships?

The first question remains the main analysis. The leaderboard is a supplemental cohort. Ownership and contribution may overlap at repository level across people. For this study, an external contribution means a public push event or an opened pull request observed in a repository owned by another account.

## Literature review

Mining GitHub gives researchers access to source code and public collaboration events, but the repository is a broad unit. Kalliamvakou et al. report that users also keep personal projects and use repositories for purposes such as hosting. Munaiah et al. identify engineering-practice indicators that help select engineered software projects from a wider set of repositories. Those indicators are useful when targeting engineered software. This study retains other documented outcomes, including courses, learning exercises and content resources. [Mining GitHub](https://doi.org/10.1145/2597073.2597074), [curating repositories](https://doi.org/10.1007/s10664-017-9512-6)

Repository function and programming language are different attributes. Li et al. use non-code artifacts such as descriptions and README files to study how project functionality relates to language choice. Prana et al.'s README study distinguishes sections by the information they provide, illustrating why installation instructions and project purpose should be coded separately. Topic recommendation and GitRanking show how labels and descriptions can aid classification. In the A4 snapshot only 260 of 2,349 repositories have a topic tag, so reviewers will also inspect descriptions and README evidence. [Function and language choice](https://doi.org/10.1145/3631967), [README sections](https://doi.org/10.1007/s10664-018-9660-3), [topic recommendation](https://research.tudelft.nl/en/publications/topic-recommendation-for-software-repositories-using-multi-label-/), [GitRanking](https://doi.org/10.1002/spe.3238)

Wachs et al. use profile and other public signals to geolocate GitHub contributors. The GitHub Innovation Graph provides country-level activity and language metrics for Kazakhstan. The study of HackAlem AI examines repositories attached to a single Astana event. This project uses a broader snapshot constructed from profiles and studies repository purpose. The leaderboard comparison asks what public projects become visible through a source with a different selection rule. [Geography of open source](https://www.ssoar.info/ssoar/handle/document/95262), [GitHub Innovation Graph](https://innovationgraph.github.com/economies/kz), [HackAlem study](https://doi.org/10.3390/bdcc10120410)

For the source-by-source notes, see [related-work.md](related-work.md).

## Main sample

The A4 collection on 5 December 2026 UTC yielded 2,349 cleaned public, original repositories from 568 accounts. It covered 19 named cities and unspecified locations. The preceding [pilot](pilot.md) drew 12 owners. Its labels and owners are excluded from the main draw. From the remaining 556 owners, we draw 240 without replacement with seed 1406, and one repository uniformly from each selected owner's eligible snapshot records sorted by numeric ID.

This design weights each owner equally within the eligible frame. GitHub search availability, self-reported location and the original preference for recently pushed repositories constrain the frame. All results apply to the frozen sample, and city breakdowns are exploratory.

## Leaderboard sample

The supplemental cohort consists of the first 100 accounts in the public-commits `user` column of the committers.top Kazakhstan JSON at its recorded snapshot time. The provider first selects accounts by followers among matching locations before ranking by visible activity. The [snapshot manifest](data/top100_source.json) retains the order and cutoff time.

- **Owned projects.** The REST endpoint for a user's public repositories returns up to 100 owned repositories, ordered by latest push. Retain at most 12 that pass the exclusions. The code applies the same broad eligibility exclusions as A4 for empty, disabled, profile and obvious placeholder repositories. The retained records are visible owned projects at retrieval. Ownership alone cannot establish who originally created a transferred repository.
- **External projects.** Use the latest 100 events from the public user events endpoint and retain pushes and opened pull requests in repositories owned by another account. Use a common 29-day window ending six hours before collection for event latency and the endpoint’s rolling 30-day limit. Collapse repeated events to one record per account and repository, keep both contribution signals when observed, and flag accounts that reached the 100-event page limit. Reviews, issues and restricted activity are outside the metric. The leaderboard position is based on its own earlier snapshot and window.
- Primary language is recorded in the owned repository endpoint. The public events endpoint does not consistently provide it for external repositories, so analysis of language by project type uses the main sample. For purpose coding, draw up to one eligible owned and one eligible external project per account with the sample script. For a direct owned versus external comparison, also report the subset of accounts with both. The same repository may occur for two accounts, so reviewers code each repository ID once and the analysis joins that label back to the account-repository pairs.

Platform links, the official [GitHub public events endpoint](https://docs.github.com/en/rest/activity/events#list-public-events-for-a-user) and [public repositories endpoint](https://docs.github.com/en/rest/repos/repos#list-repositories-for-a-user), and the [leaderboard methodology](https://committers.top/faq) document the two sources.

## Coding, agreement and analysis

Reviewers use the [codebook](codebook.md) for one primary type and a separate education indicator. Start from the project page, use the saved description where available and record the README revision at coding time when possible. Record the URL and a short factual paraphrase. Code Unknown when the purpose cannot be established, even if a primary language is present. Do not store copied documentation or personal details in the labels.

Reviewer A labels the unique projects in the roster. Reviewer B independently labels the 60 preselected main-sample projects. Keep their files separate until both submissions are complete. The overlap is drawn before labels are visible. Report raw agreement and Cohen's kappa for the primary type before merging disagreements into an adjudicated set. Keep both original labels.

Report category counts and shares first with Unknown included, then among classifiable records. Report GitHub primary language within project type where there is enough support. For the leaderboard, state account coverage, number of observed account-project pairs, unique project counts and contribution types. The external data are public API observations for these accounts and this period. The two sampling frames and capture clocks differ, and the analysis is descriptive.

## Reproduction

Run `python research/prepare_sample.py` from the repository checkout to regenerate the sample and review roster from the frozen data. `python research/collect_top100.py` needs a GitHub CLI session. Live collection can change returned repository metadata, so use a separate copy to preserve the checked-in snapshot.
