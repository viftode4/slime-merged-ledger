"""Refresh the attributed subset when the public ledger's URL set changes."""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
from audit import PR_URL

def render(tsv, observations, expected):
    receipts = list(csv.DictReader(io.StringIO(tsv), delimiter="\t"))
    history = [json.loads(line) for line in observations.splitlines()]
    for rows in (receipts, history):
        if len(rows) != len(expected) or {r["pull_request"] for r in rows} != expected:
            raise ValueError("Incomplete or duplicate pull request records")
    if not expected:
        raise ValueError("Empty ledger")
    by_url = {o["pull_request"]: o for o in history}
    accepted = []
    for r in receipts:
        o = by_url[r["pull_request"]]
        if r["merged_at"] != o["merged_at"] or not r["merge_sha"]:
            raise ValueError("Merge records disagree")
        merger = r["merged_by"].casefold()
        if merger and merger != r["author"].casefold() and o["marker_at_merge"] is True:
            accepted.append(r)
    projects = {r["pull_request"].split("/pull/")[0] for r in accepted}
    lines = ["# SLIME merge receipts", "",
             f"**{len(accepted)} pull requests in {len(projects)} public projects** had a separate "
             "line reading `Made by SLIME` in the description when another account merged them.", "",
             f"We checked {len(expected)} [public merges](../LEDGER.md). GitHub records the merge "
             "account and commit. The credit is self-reported. Missing or ambiguous evidence "
             "doesn't qualify. The check runs when the list of pull requests changes.", "",
             "[All receipts](current.tsv) · [Description history checks](current.jsonl) · "
             "[How the replay works](../merge-attribution-replay/)", "",
             "| Merged UTC | Pull request | Merged by | Commit |", "|---|---|---|---|"]
    for r in sorted(accepted, key=lambda x:x["merged_at"], reverse=True):
        url = r["pull_request"]
        repo, number = url.split("/pull/")
        sha = r["merge_sha"]
        lines.append(f"| {r['merged_at'][:10]} | [{repo[19:]} #{number}]({url}) | "
                     f"{r['merged_by']} | [{sha[:8]}]({repo}/commit/{sha}) |")
    return "\n".join(lines + ["", "Made by SLIME", ""])

def main():
    urls = {m.group() for m in PR_URL.finditer(Path("LEDGER.md").read_text())}
    folder = Path("verified")
    table, history = folder/"current.tsv", folder/"current.jsonl"
    tsv = table.read_text() if table.exists() else ""
    existing = {r["pull_request"] for r in csv.DictReader(io.StringIO(tsv), delimiter="\t")}
    if urls == existing and history.exists() and "--force" not in sys.argv:
        obs = history.read_text()
    else:
        import tempfile
        tsv = subprocess.check_output([sys.executable, "audit.py", "LEDGER.md"], text=True)
        with tempfile.TemporaryDirectory() as d:
            snapshot = Path(d)/"audit.tsv"
            snapshot.write_text(tsv)
            obs = subprocess.check_output([sys.executable, "merge-attribution-replay/replay.py",
                                           str(snapshot)], text=True)
    page = render(tsv, obs, urls)
    folder.mkdir(exist_ok=True)
    table.write_text(tsv)
    history.write_text(obs)
    (folder/"README.md").write_text(page)

if __name__ == "__main__":
    main()
