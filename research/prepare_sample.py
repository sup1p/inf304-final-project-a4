"""Draw the preregistered samples and prepare the independent review roster."""
import csv
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "research/data"
SAMPLE_SEED = 1406
PILOT_SEED = 412
MAIN_OWNERS = 240
REVIEW_OVERLAP = 60


def read_rows(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def write_rows(path, rows):
    with path.open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def project_row(record, sample, owner, rank="", signal=""):
    return {"sample": sample, "account_id": owner, "rank": rank,
            "repo_id": record["repo_id"], "repo_url": record["repo_url"],
            "primary_language": record.get("primary_language", record.get("language", "")),
            "observed_contribution": signal}


def main():
    by_owner = defaultdict(list)
    for repo in read_rows(ROOT / "data/clean/repositories.csv"):
        by_owner[repo["owner_id"]].append(repo)
    owners = sorted(by_owner, key=int)
    pilot_owners = set(random.Random(PILOT_SEED).sample(owners, 12))
    rng = random.Random(SAMPLE_SEED)
    samples = []
    for owner in rng.sample([owner for owner in owners if owner not in pilot_owners], MAIN_OWNERS):
        repo = rng.choice(sorted(by_owner[owner], key=lambda item: int(item["repo_id"])))
        samples.append(project_row(repo, "location", owner))

    top = defaultdict(list)
    for repo in read_rows(DATA / "top100_projects.csv"):
        top[(int(repo["rank"]), repo["relationship"])].append(repo)
    for (rank, relation), repos in sorted(top.items()):
        repo = rng.choice(sorted(repos, key=lambda item: int(item["repo_id"])))
        samples.append(project_row(repo, "top100_" + relation, repo["account_id"], rank,
                                   repo["observed_contribution"]))
    write_rows(DATA / "sample.csv", samples)

    overlap = {row["repo_id"] for row in rng.sample(samples[:MAIN_OWNERS], REVIEW_OVERLAP)}
    unique = {row["repo_id"]: row for row in samples}
    roster = []
    for repo_id, row in sorted(unique.items(), key=lambda item: int(item[0])):
        roster.append(
            {"repo_id": repo_id, "project_url": row["repo_url"],
             "repeat_review": "yes" if repo_id in overlap else "no",
             "primary_type": "", "educational_intent": "", "source_url": "", "evidence_summary": ""}
        )
    write_rows(DATA / "review_roster.csv", roster)
    if len(overlap) != REVIEW_OVERLAP:
        raise ValueError("Main sample must contain distinct repositories for independent review")


if __name__ == "__main__":
    main()
