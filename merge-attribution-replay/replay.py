#!/usr/bin/env python3
"""Replay the exact PR attribution line against GitHub's merge timestamp."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit


def has_marker(body):
    return any(line.strip() == "Made by SLIME" for line in body.splitlines())


def digest(body):
    return hashlib.sha256(body.encode()).hexdigest()


def read_pulls(receipts):
    fields = """createdAt mergedAt lastEditedAt includesCreatedEdit body author{login}
      userContentEdits(first:100){totalCount pageInfo{hasNextPage}
        nodes{editedAt diff deletedAt editor{login}}}"""
    for start in range(0, len(receipts), 10):
        batch = receipts[start:start + 10]
        selections = []
        for i, receipt in enumerate(batch):
            _, owner, repo, _, number = urlsplit(receipt["pull_request"]).path.split("/")
            selections.append(
                f'p{i}:repository(owner:{json.dumps(owner)},name:{json.dumps(repo)})'
                f'{{pullRequest(number:{int(number)}){{{fields}}}}}'
            )
        payload = json.loads(subprocess.check_output(
            ["gh", "api", "graphql", "-f", "query={" + " ".join(selections) + "}"]
        ))
        if payload.get("errors"):
            raise RuntimeError(payload["errors"])
        for i, receipt in enumerate(batch):
            yield receipt, payload["data"][f"p{i}"]["pullRequest"]


def replay(receipt, pull):
    history = pull["userContentEdits"]
    nodes = history["nodes"]
    latest_edit = pull["lastEditedAt"]
    body = pull["body"]
    merge = pull["mergedAt"]
    at_open = at_merge = author_added_before_merge = None
    status = "incomplete_history"
    if (
        merge != receipt["merged_at"]
        or pull["createdAt"] != receipt["opened_at"]
        or pull["author"]["login"].casefold() != receipt["author"].casefold()
    ):
        raise ValueError(f'GitHub record disagrees with {receipt["pull_request"]}')

    if latest_edit is None and not nodes and history["totalCount"] == 0:
        at_open = at_merge = has_marker(body)
        author_added_before_merge = at_open
        status = "unedited"
    elif (
        pull["includesCreatedEdit"]
        and not history["pageInfo"]["hasNextPage"]
        and len(nodes) == history["totalCount"]
        and nodes
        and all(n["diff"] is not None and not n["deletedAt"] for n in nodes)
        and nodes[0]["editedAt"] == latest_edit
        and nodes[0]["diff"] == body
        and nodes[-1]["editedAt"] == pull["createdAt"]
        and all(a["editedAt"] > b["editedAt"] for a, b in zip(nodes, nodes[1:]))
    ):
        at_open = has_marker(nodes[-1]["diff"])
        prior = [n for n in nodes if n["editedAt"] < merge]
        equal = [n for n in nodes if n["editedAt"] == merge]
        if prior and (not equal or has_marker(equal[0]["diff"]) == has_marker(prior[0]["diff"])):
            status = "replayed"
            at_merge = has_marker(prior[0]["diff"])
            # Trace the currently effective marker back to the edit that added it.
            if at_merge:
                introducing_edit = prior[0]
                for n in prior[1:]:
                    if not has_marker(n["diff"]):
                        break
                    introducing_edit = n
                editor = introducing_edit["editor"]
                if editor:
                    author_added_before_merge = (
                        editor["login"].casefold() == receipt["author"].casefold()
                    )
        else:
            status = "ambiguous_order"
    elif latest_edit and latest_edit < merge:
        at_merge = has_marker(body)
        status = "latest_edit_precedes_merge"

    return {
        "pull_request": receipt["pull_request"], "opened_at": pull["createdAt"],
        "merged_at": merge, "last_edited_at": latest_edit,
        "receipt_marker": receipt["slime_marker"] == "yes",
        "marker_at_readback": has_marker(body), "body_sha256": digest(body),
        "marker_at_open": at_open, "marker_at_merge": at_merge,
        "author_added_effective_marker": author_added_before_merge,
        "verdict_basis": status, "history_total": history["totalCount"],
        "history": [
            {"at": n["editedAt"], "deleted_at": n["deletedAt"],
             "editor": (n["editor"] or {}).get("login"),
             "marker": None if n["diff"] is None else has_marker(n["diff"]),
             "sha256": None if n["diff"] is None else digest(n["diff"])}
            for n in nodes
        ],
    }


if __name__ == "__main__":
    with Path(sys.argv[1]).open(newline="", encoding="utf-8") as source:
        receipts = list(csv.DictReader(source, delimiter="\t"))
    for receipt, pull in read_pulls(receipts):
        print(json.dumps(replay(receipt, pull), sort_keys=True))
