import argparse
import csv
import gzip
import json
import os
import random
import re
import subprocess
import time
from datetime import datetime, timedelta, timezone
from http.client import IncompleteRead, RemoteDisconnected
from itertools import zip_longest
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
POPULATION = "https://stat.gov.kz/api/iblock/element/283306/file/en/"
LOCATIONS = {
    "Almaty": ["Almaty", "Алматы"],
    "Astana": ["Astana", "Астана", "Nur-Sultan", "Нұр-Сұлтан"],
    "Kazakhstan": ["Kazakhstan", "Казахстан", "Қазақстан"],
}
REPO_BANDS = ["1..5", "6..20", ">=21"]
last_request = 0


def fetch(url, params=None, token=None, payload=None):
    global last_request
    if params:
        url += "?" + urlencode(params)
    headers = {"User-Agent": "INF304-A4-SDU-Course-Project"}
    if url.startswith("https://api.github.com/"):
        headers["Accept"] = "application/vnd.github+json"
        headers["Accept-Encoding"] = "gzip"
        if token:
            headers["Authorization"] = "Bearer " + token
    if payload is not None:
        headers["Content-Type"] = "application/json"
    for attempt in range(3):
        time.sleep(max(0, 1 - (time.monotonic() - last_request)))
        last_request = time.monotonic()
        try:
            with urlopen(Request(url, data=payload, headers=headers), timeout=30) as response:
                data = response.read()
                return gzip.decompress(data) if response.headers.get("Content-Encoding") == "gzip" else data
        except HTTPError as exc:
            if exc.code in (404, 410, 451):
                return None
            if exc.code in (403, 429):
                reset = exc.headers.get("X-RateLimit-Reset")
                until = datetime.fromtimestamp(int(reset), timezone.utc).isoformat() if reset else "unknown"
                raise SystemExit(f"API stopped at HTTP {exc.code}. Reset: {until}") from None
            if (exc.code < 500 and exc.code != 499) or attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))
        except (IncompleteRead, RemoteDisconnected, URLError, TimeoutError, EOFError):
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


def api(path, params=None, token=None):
    data = fetch("https://api.github.com/" + path, params, token)
    return json.loads(data) if data is not None else None


def save_json(file, value):
    temp = file.with_suffix(".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n")
    temp.replace(file)


def load_lines(file, key):
    if not file.exists():
        return {}
    items = (json.loads(line) for line in file.read_text().splitlines())
    return {item[key]: item for item in items}


def append_line(file, value):
    with file.open("a") as output:
        output.write(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n")


def discover(token):
    file = RAW / "github_search.json"
    searches = json.loads(file.read_text()) if file.exists() else {}
    queues = []
    for place, variants in LOCATIONS.items():
        for band in REPO_BANDS:
            queue = {}
            for variant in variants:
                query = f'location:"{variant}" repos:{band} type:user'
                if query not in searches:
                    result = api("search/users", {"q": query, "per_page": 100}, token)
                    searches[query] = {
                        "place": place, "band": band, "total_count": result["total_count"],
                        "incomplete_results": result["incomplete_results"],
                        "items": [{"id": user["id"], "login": user["login"]} for user in result["items"]],
                    }
                    save_json(file, searches)
                for user in searches[query]["items"]:
                    queue.setdefault(user["id"], user)
            members = list(queue.values())
            random.Random(304).shuffle(members)
            queues.append(members)
    ordered = {}
    for group in zip_longest(*queues):
        for user in group:
            if user:
                ordered.setdefault(user["id"], user)
    return list(ordered.values())


def graphql(selections, token):
    query = "query { " + " ".join(selections) + " }"
    payload = json.dumps({"query": query}).encode()
    result = json.loads(fetch("https://api.github.com/graphql", token=token, payload=payload))
    errors = [error for error in result.get("errors", []) if error.get("type") != "NOT_FOUND"]
    if errors:
        raise RuntimeError(errors[0]["message"])
    return result.get("data") or {}


def profile_place(location):
    text = (location or "").casefold()
    country = re.search(r"\b(kazakhstan|казахстан|қазақстан)\b", text)
    almaty = re.search(r"\b(almaty|алматы)\b", text)
    region = re.search(r"\b(region|oblast|област\w*|облыс\w*)\b", text)
    astana = re.search(r"\b(astana|астана|nur[ -]?sultan|н[ұу]р[ -]?султан|нұр[ -]?сұлтан)\b", text)
    if almaty and astana:
        return "Kazakhstan"
    if almaty and not region:
        return "Almaty"
    if astana:
        return "Astana"
    return "Kazakhstan" if country else None


def collect_repositories(token, limit):
    file = RAW / "github_repositories.jsonl"
    saved = load_lines(file, "owner_id")
    candidates = [user for user in discover(token)[:limit] if user["id"] not in saved]
    fields = """{
      databaseId location
      repositories(first:12,isFork:false,privacy:PUBLIC,ownerAffiliations:[OWNER],
        orderBy:{field:PUSHED_AT,direction:DESC}) {
        nodes {
          databaseId name description repositoryTopics(first:12) { nodes { topic { name } } }
          primaryLanguage { name } diskUsage isEmpty isFork isDisabled isArchived hasIssuesEnabled
          stargazerCount forkCount createdAt pushedAt
          issues(states:OPEN) { totalCount } pullRequests(states:OPEN) { totalCount }
        }
      }
    }"""
    for start in range(0, len(candidates), 12):
        batch = candidates[start:start + 12]
        response = graphql([f'u{i}:user(login:{json.dumps(u["login"])}) {fields}'
                            for i, u in enumerate(batch)], token)
        for i, user in enumerate(batch):
            owner = response.get(f"u{i}")
            if not owner or owner["databaseId"] != user["id"]:
                continue
            place = profile_place(owner["location"])
            if not place:
                continue
            repos = []
            for repo in owner["repositories"]["nodes"]:
                lang = repo["primaryLanguage"]
                repos.append({
                    "id": repo["databaseId"], "name": repo["name"], "description": repo["description"],
                    "topics": [item["topic"]["name"] for item in repo["repositoryTopics"]["nodes"]],
                    "language": lang["name"] if lang else None,
                    "size": 0 if repo["isEmpty"] else repo["diskUsage"] or 0,
                    "fork": repo["isFork"], "disabled": repo["isDisabled"], "archived": repo["isArchived"],
                    "stargazers_count": repo["stargazerCount"], "forks_count": repo["forkCount"],
                    "open_issues_count": repo["issues"]["totalCount"] + repo["pullRequests"]["totalCount"],
                    "created_at": repo["createdAt"], "pushed_at": repo["pushedAt"], "has_issues": repo["hasIssuesEnabled"],
                })
            record = {
                "owner_id": user["id"], "places": [place],
                "collected_at": datetime.now(timezone.utc).isoformat(), "repos": repos,
            }
            append_line(file, record)
            saved[user["id"]] = record
        print(f"{len(saved)} matching profiles, {sum(len(x['repos']) for x in saved.values())} candidate repositories", flush=True)


def collect_collaboration(token, per_group):
    source = load_lines(RAW / "github_repositories.jsonl", "owner_id")
    searches = json.loads((RAW / "github_search.json").read_text())
    logins = {user["id"]: user["login"] for result in searches.values() for user in result["items"]}
    repo_index = {repo["id"]: (owner_id, repo["name"])
                  for owner_id, record in source.items() for repo in record["repos"]}
    file = RAW / "github_collaboration.jsonl"
    saved = load_lines(file, "repo_id")
    with (RAW.parent / "clean" / "repositories.csv").open() as handle:
        clean_rows = list(csv.DictReader(handle))
    groups = [[row for row in clean_rows if row["star_group"] == band] for band in ("0", "1–9", "10+")]
    chosen = []
    randomizer = random.Random(505)
    for group in groups:
        randomizer.shuffle(group)
        unique_owners = {}
        for row in group:
            unique_owners.setdefault(row["owner_id"], row)
        chosen.extend(list(unique_owners.values())[:per_group])
    candidates = [int(row["repo_id"]) for row in chosen if int(row["repo_id"]) not in saved]
    since = (datetime.now(timezone.utc) - timedelta(days=365)).isoformat()
    actor = "{__typename ... on User { databaseId }}"
    fields = f"""{{
      databaseId
      issues(first:20,orderBy:{{field:CREATED_AT,direction:DESC}}) {{
        nodes {{ number createdAt closedAt state comments {{totalCount}} author {actor} }}
      }}
      pullRequests(first:20,orderBy:{{field:CREATED_AT,direction:DESC}}) {{
        nodes {{ number createdAt closedAt mergedAt state comments {{totalCount}} author {actor}
          reviews(first:15,states:[COMMENTED,APPROVED,CHANGES_REQUESTED,DISMISSED]) {{
            nodes {{ author {actor} }}
          }}
        }}
      }}
      defaultBranchRef {{ target {{ ... on Commit {{
        history(first:30,since:{json.dumps(since)}) {{ nodes {{ author {{ user {{ databaseId }} }} }} }}
      }} }} }}
    }}"""
    for start in range(0, len(candidates), 5):
        batch = candidates[start:start + 5]
        queries = []
        for i, repo_id in enumerate(batch):
            owner_id, name = repo_index[repo_id]
            queries.append(f'r{i}:repository(owner:{json.dumps(logins[owner_id])},name:{json.dumps(name)}) {fields}')
        response = graphql(queries, token)
        for i, repo_id in enumerate(batch):
            repo = response.get(f"r{i}")
            if not repo or repo["databaseId"] != repo_id:
                continue
            issues = repo["issues"]["nodes"]
            pulls = repo["pullRequests"]["nodes"]
            threads = []
            for kind, nodes in [("issue", issues), ("pull", pulls)]:
                for node in nodes:
                    author = node.get("author") or {}
                    author_id = author.get("databaseId")
                    reviews = (node.get("reviews") or {}).get("nodes")
                    reviewer_ids = None if reviews is None else sorted({
                        review["author"]["databaseId"] for review in reviews if review.get("author")
                        and review["author"].get("databaseId") is not None
                        and review["author"]["databaseId"] != author_id})
                    threads.append({
                        "number": node["number"], "created_at": node["createdAt"], "closed_at": node["closedAt"],
                        "state": node["state"], "comments": node["comments"]["totalCount"],
                        "is_pull": kind == "pull", "merged_at": node.get("mergedAt"),
                        "author_id": author_id, "is_bot": author.get("__typename") == "Bot",
                        "reviewer_ids": reviewer_ids,
                        "review_page_full": None if reviews is None else len(reviews) == 15,
                    })
            history = (((repo.get("defaultBranchRef") or {}).get("target") or {}).get("history") or {}).get("nodes")
            authors = None if history is None else {}
            for commit in history or []:
                user = (commit.get("author") or {}).get("user") or {}
                author_id = user.get("databaseId")
                if author_id is not None:
                    authors[author_id] = authors.get(author_id, 0) + 1
            append_line(file, {
                "repo_id": repo_id, "collected_at": datetime.now(timezone.utc).isoformat(),
                "threads": threads, "thread_page_full": len(issues) == 20 or len(pulls) == 20,
                "contributors": None if authors is None else [
                    {"id": author_id, "contributions": count} for author_id, count in authors.items()
                ],
                "contributor_page_full": None if history is None else len(history) == 30,
            })
        print(f"{min(start + len(batch), len(candidates))}/{len(candidates)} collaboration queries processed", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("part", choices=["repositories", "collaboration", "population"])
    parser.add_argument("--limit", type=int, default=450)
    parser.add_argument("--per-star-group", type=int, default=30)
    args = parser.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    token = None
    if args.part != "population":
        token = os.environ.get("GH_TOKEN") or subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    if args.part == "repositories":
        collect_repositories(token, args.limit)
    elif args.part == "collaboration":
        collect_collaboration(token, args.per_star_group)
    else:
        (RAW / "population_2025.xlsx").write_bytes(fetch(POPULATION))
