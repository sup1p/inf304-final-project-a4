"""Collect public repositories and public events for the frozen leaderboard cohort."""
import csv
import json
import re
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

DATA = Path(__file__).resolve().parent / "data"
PLACEHOLDER = re.compile(r"hello[-_ ]?world|test|test[-_]repo|my[-_]first[-_]repo", re.I)
OWN_PAGE, OWN_LIMIT, EVENT_LIMIT = 100, 12, 100


def github(route):
    for attempt in range(3):
        result = subprocess.run(["gh", "api", route], capture_output=True, text=True, timeout=40)
        time.sleep(1)
        if result.returncode == 0:
            return json.loads(result.stdout)
        if "HTTP 404" in result.stderr:
            return None
        if not any(f"HTTP {code}" in result.stderr for code in (500, 502, 503, 504)):
            break
        time.sleep(2 ** attempt)
    raise RuntimeError(f"Public GitHub request failed for {route}")


def write_rows(path, rows):
    with path.open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def project(rank, login, account_id, relation, repo_id, url, language="", fork="", evidence=""):
    return {"rank": rank, "rank_login": login, "account_id": account_id, "relationship": relation,
            "repo_id": repo_id, "repo_url": url, "primary_language": language,
            "is_fork": fork, "observed_contribution": evidence}


def main():
    manifest = json.loads((DATA / "top100_source.json").read_text())
    projects, coverage = [], []
    started = datetime.now(timezone.utc)
    end = started - timedelta(hours=6)
    start = end - timedelta(days=29)
    for rank, login in enumerate(manifest["accounts"], 1):
        owner = quote(login, safe="")
        repos = github(f"users/{owner}/repos?type=owner&sort=pushed&direction=desc&per_page={OWN_PAGE}")
        events = github(f"users/{owner}/events/public?per_page={EVENT_LIMIT}")
        if repos is None and events is None:
            coverage.append({"rank": rank, "rank_login": login, "account_id": "", "status": "unresolved",
                             "owned_eligible": "", "owned_page_limit_reached": "", "visible_events": "",
                             "event_page_limit_reached": "", "external_repositories": ""})
            continue
        account_id = str(repos[0]["owner"]["id"]) if repos else str(events[0]["actor"]["id"]) if events else ""
        own = [r for r in repos or [] if r["owner"]["login"].casefold() == login.casefold()
               and not r["private"] and not r["disabled"] and not r["fork"] and r["size"] > 0
               and r["name"].casefold() != login.casefold() and not PLACEHOLDER.fullmatch(r["name"])][:OWN_LIMIT]
        projects.extend(project(rank, login, account_id, "own", r["id"], r["html_url"],
                                r["language"] or "", int(r["fork"])) for r in own)
        external = {}
        for event in events or []:
            date = datetime.fromisoformat(event["created_at"].replace("Z", "+00:00"))
            name = event["repo"]["name"]
            if not event.get("public") or not (start <= date <= end) or name.split("/")[0].casefold() == login.casefold():
                continue
            if event["type"] == "PushEvent":
                signal = "push"
            elif event["type"] == "PullRequestEvent" and event["payload"].get("action") == "opened":
                signal = "opened_pr"
            else:
                continue
            repo_id = event["repo"]["id"]
            external.setdefault(repo_id, (name, set()))[1].add(signal)
        projects.extend(project(rank, login, account_id, "external", repo_id, "https://github.com/" + name,
                                evidence="+".join(sorted(signals)))
                        for repo_id, (name, signals) in sorted(external.items()))
        coverage.append({"rank": rank, "rank_login": login, "account_id": account_id,
                         "status": "retrieved" if repos is not None and events is not None else "partial",
                         "owned_eligible": len(own) if repos is not None else "",
                         "owned_page_limit_reached": int(len(repos) == OWN_PAGE) if repos is not None else "",
                         "visible_events": len(events) if events is not None else "",
                         "event_page_limit_reached": int(len(events) == EVENT_LIMIT) if events is not None else "",
                         "external_repositories": len(external) if events is not None else ""})
        if rank % 10 == 0:
            print(f"{rank} / {len(manifest['accounts'])} accounts queried", flush=True)
    write_rows(DATA / "top100_accounts.csv", coverage)
    write_rows(DATA / "top100_projects.csv", projects)
    stamp = {"retrieval_started_utc": started.isoformat(), "retrieval_finished_utc": datetime.now(timezone.utc).isoformat(),
             "event_window_start_utc": start.isoformat(), "event_window_end_utc": end.isoformat(),
             "accounts": len(coverage), "fully_retrieved_accounts": sum(x["status"] == "retrieved" for x in coverage)}
    (DATA / "top100_collection.json").write_text(json.dumps(stamp, indent=2) + "\n")


if __name__ == "__main__":
    main()
