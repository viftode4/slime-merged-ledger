#!/usr/bin/env python3
"""Check a ledger snapshot against GitHub's public pull request records."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import time


PR_URL = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/pull/([1-9][0-9]*)\b")
FIELDS = ("pull_request", "author", "opened_at", "merged_at", "merged_by",
          "merge_sha", "slime_marker")


def gh_api_json(path, attempts=5):
    """GitHub API read with retries for transient network failures (TLS timeouts, 5xx)."""
    for attempt in range(1, attempts + 1):
        try:
            return json.loads(subprocess.check_output(["gh", "api", path], stderr=subprocess.PIPE))
        except subprocess.CalledProcessError as error:
            if attempt == attempts:
                raise
            print(f"retry {attempt}/{attempts - 1} for {path}: {error.stderr.decode(errors='replace').strip()[-200:]}",
                  file=sys.stderr)
            time.sleep(2 ** attempt)


def inspect_pull(repo, number, expected_author):
    url = f"https://github.com/{repo}/pull/{number}"
    pull = gh_api_json(f"repos/{repo}/pulls/{number}")
    author = pull["user"]["login"]
    if pull["base"]["repo"]["private"] or author.casefold() != expected_author.casefold():
        raise ValueError(f"Expected a public pull request authored by {expected_author}: {url}")
    if not pull["merged_at"] or not pull["merge_commit_sha"]:
        raise ValueError(f"GitHub did not report a completed merge with a commit SHA: {url}")

    lines = (pull["body"] or "").splitlines()
    return {
        "pull_request": url,
        "author": author,
        "opened_at": pull["created_at"],
        "merged_at": pull["merged_at"],
        "merged_by": (pull["merged_by"] or {}).get("login", ""),
        "merge_sha": pull["merge_commit_sha"],
        "slime_marker": "yes" if any(line.strip() == "Made by SLIME" for line in lines) else "no",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Ledger Markdown or receipt TSV to verify")
    parser.add_argument("--author", default="viftode4")
    args = parser.parse_args()

    pull_ids = sorted(set(PR_URL.findall(args.snapshot.read_text(encoding="utf-8"))))
    if not pull_ids:
        parser.error("the snapshot contains no GitHub pull request links")

    with ThreadPoolExecutor(max_workers=4) as executor:
        rows = list(executor.map(lambda pair: inspect_pull(*pair, args.author), pull_ids))

    writer = csv.DictWriter(sys.stdout, FIELDS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
