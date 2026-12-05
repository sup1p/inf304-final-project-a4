import argparse
import csv
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from collect import RAW, append_line, graphql, load_lines

README_PATHS = ["README.md", "README", "readme.md", "README.rst", "README.txt", "Readme.md"]


def compact(text):
    text = re.sub(r"\x60\x60\x60.*?\x60\x60\x60", " ", text, flags=re.S)
    text = re.sub(r"(?m)^\s*(?:!\[|\[!\[|<img|<a href).*$", "", text)
    text = re.sub(r"https?://\S+", " [link] ", text)
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[address]", text)
    text = re.sub(r"\b(?:gh[pousr]_[A-Za-z0-9]+|github_pat_[A-Za-z0-9_]+)\b", "[token]", text)
    return " ".join(text.split())[:720]


def collect_readmes(ids, destination, token):
    searches = json.loads((RAW / "github_search.json").read_text())
    logins = {u["id"]: u["login"] for result in searches.values() for u in result["items"]}
    records = load_lines(RAW / "github_repositories.jsonl", "owner_id")
    repo_index = {repo["id"]: (logins[owner], repo["name"]) for owner, row in records.items() for repo in row["repos"]}
    source = RAW / "github_readme_sources.jsonl"
    done = load_lines(destination, "repo_id")
    ids = [repo_id for repo_id in ids if repo_id in repo_index and repo_id not in done]
    fields = " ".join(f'p{i}:object(expression:{json.dumps("HEAD:" + name)}) '
                      '{... on Blob {text}}' for i, name in enumerate(README_PATHS))

    def batch_read(batch):
        selections = []
        for i, repo_id in enumerate(batch):
            owner, name = repo_index[repo_id]
            selections.append(f'r{i}:repository(owner:{json.dumps(owner)},name:{json.dumps(name)}) '
                              f'{{ databaseId defaultBranchRef {{ name }} {fields} }}')
        try:
            response = graphql(selections, token)
        except Exception:
            if len(batch) == 1:
                raise
            middle = len(batch) // 2
            batch_read(batch[:middle])
            batch_read(batch[middle:])
            return
        for i, repo_id in enumerate(batch):
            info = response.get(f"r{i}") or {}
            readme = ""
            path = ""
            url = ""
            if info.get("databaseId") == repo_id:
                for j, name in enumerate(README_PATHS):
                    obj = info.get(f"p{j}") or {}
                    if obj.get("text"):
                        readme = compact(obj["text"])
                        path = name
                        break
                if path:
                    owner, name = repo_index[repo_id]
                    url = f"https://github.com/{owner}/{name}#{'readme'}"
            append_line(source, {"repo_id": repo_id, "path": path, "url": url,
                                 "collected_at": datetime.now(timezone.utc).isoformat()})
            append_line(destination, {"repo_id": repo_id, "readme": readme})

    for start in range(0, len(ids), 14):
        batch_read(ids[start:start + 14])
        print(f"README check: {min(start + 14, len(ids))}/{len(ids)}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo_ids", type=Path, help="Text file with one repository ID per line")
    parser.add_argument("output", type=Path, help="Local JSONL for review excerpts")
    args = parser.parse_args()
    ids = [int(line) for line in args.repo_ids.read_text().splitlines()]
    token = os.environ.get("GH_TOKEN") or subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    collect_readmes(ids, args.output, token)
