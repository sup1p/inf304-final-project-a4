"""Summarize the research snapshots or analyze independently coded project types."""
import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score

DATA = Path(__file__).resolve().parent / "data"
TYPES = (
    "End-user application", "Library or framework", "Tools and infrastructure",
    "Data, ML or research artifact", "Learning material or exercises",
    "Documentation, content or templates", "Other documented purpose", "Unknown",
)


def load(path):
    return pd.read_csv(path, dtype={"repo_id": str, "account_id": str}, keep_default_na=False)


def labels(path, expected):
    result = load(path).set_index("repo_id")["primary_type"].str.strip()
    if not result.index.is_unique:
        raise ValueError(f"{path.name}: duplicate repository IDs")
    missing = expected.difference(result.index)
    invalid = result.loc[result.index.intersection(expected)].loc[lambda labels: ~labels.isin(TYPES)]
    if len(missing) or len(invalid):
        raise ValueError(f"{path.name}: {len(missing)} missing repositories, {len(invalid)} blank or invalid types")
    return result.reindex(expected)


def describe_snapshot(sample):
    accounts = load(DATA / "top100_accounts.csv")
    projects = load(DATA / "top100_projects.csv")
    print("Account retrieval statuses")
    print(accounts["status"].value_counts().to_string())
    print("\nObserved leaderboard records")
    print(projects.groupby("relationship").agg(
        account_project_pairs=("repo_id", "size"), accounts=("rank", "nunique"), distinct_projects=("repo_id", "nunique")
    ).to_string())
    accepted = accounts.loc[accounts["status"].eq("retrieved")]
    limited = accepted["event_page_limit_reached"].astype(str).eq("1").sum()
    print(f"{limited} fully retrieved accounts hit the event page limit")
    print("\nSample draw")
    print(sample.groupby("sample").agg(rows=("repo_id", "size"), distinct_projects=("repo_id", "nunique")).to_string())
    location = sample.loc[sample["sample"].eq("location"), "account_id"]
    top = accounts.loc[accounts["account_id"].ne(""), "account_id"]
    print(f"{len(set(location) & set(top))} accounts occur in both the main draw and the leaderboard")
    print("\nMost frequent primary languages in observed owned projects")
    owned = projects.query("relationship == 'own' and primary_language != ''")
    print(owned["primary_language"].value_counts().head(10).to_string())
    print("\nExternal projects seen for the most listed accounts")
    external = projects.query("relationship == 'external'")
    print(external.groupby("repo_url")["rank"].nunique().nlargest(10).to_string())
    print("\nExternal contribution signals")
    print(external["observed_contribution"].value_counts().to_string())
    pairs = set(projects.loc[projects["relationship"].eq("own"), "rank"]) & set(external["rank"])
    print(f"Both relationships observed for {len(pairs)} ranked accounts")
    print("\nSource window")
    print(json.loads((DATA / "top100_collection.json").read_text()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provisional", type=Path, help="Summarize a single provisional coding pass")
    parser.add_argument("--reviewer-a", type=Path)
    parser.add_argument("--reviewer-b", type=Path)
    parser.add_argument("--adjudication", type=Path)
    args = parser.parse_args()

    sample = load(DATA / "sample.csv")
    describe_snapshot(sample)
    if args.provisional and (args.reviewer_a or args.reviewer_b or args.adjudication):
        parser.error("Use one provisional file or independent review files.")
    if args.provisional is None and args.reviewer_a is None and args.reviewer_b is None:
        return

    roster = load(DATA / "review_roster.csv")
    expected = pd.Index(roster["repo_id"])
    if args.provisional:
        a = labels(args.provisional, expected)
        print("\nProvisional coding from one pass. Agreement was not measured.")
    else:
        if not args.reviewer_a or not args.reviewer_b:
            parser.error("Supply both independent reviewer files.")
        overlap = pd.Index(roster.loc[roster["repeat_review"].eq("yes"), "repo_id"])
        a = labels(args.reviewer_a, expected)
        b = labels(args.reviewer_b, overlap)
        a_overlap = a.reindex(overlap)
        print(f"Pre-adjudication agreement: {a_overlap.eq(b).mean():.1%} across {len(overlap)} projects")
        if a_overlap.nunique() == b.nunique() == 1 and a_overlap.iloc[0] == b.iloc[0]:
            print("Cohen's kappa: undefined because both reviewers used one identical category")
        else:
            print(f"Cohen's kappa: {cohen_kappa_score(a_overlap, b):.3f}")
        conflicts = overlap[a_overlap.ne(b).to_numpy()]
        if len(conflicts) and not args.adjudication:
            print("Adjudication is required for", len(conflicts), "disagreements.")
            return
        if len(conflicts):
            a.loc[conflicts] = labels(args.adjudication, conflicts)

    classified = sample.assign(primary_type=sample["repo_id"].map(a))
    print("\nProject types including Unknown")
    print(pd.crosstab(classified["primary_type"], classified["sample"]).to_string())
    print("\nShares among classifiable projects (%)")
    known = classified.loc[classified["primary_type"].ne("Unknown")]
    print(pd.crosstab(known["primary_type"], known["sample"], normalize="columns").mul(100).round(1).to_string())
    main = known.loc[known["sample"].eq("location") & known["primary_language"].ne("Unknown")]
    print("\nPrimary-language counts by project type in the location sample")
    print(pd.crosstab(main["primary_type"], main["primary_language"]).to_string())


if __name__ == "__main__":
    main()
