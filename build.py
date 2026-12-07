#!/usr/bin/env python3
"""Regenerate LEDGER.md: every merged pull request by an author in other people's code projects.
Usage: build.py AUTHOR   (needs gh logged in). Excludes the author's own repos and Chain-Love data lists."""
import json, subprocess, sys, datetime
a = sys.argv[1] if len(sys.argv) > 1 else "viftode4"
def gh(*args):
    return json.loads(subprocess.check_output(["gh", *args]))
prs = gh("search", "prs", "--author", a, "--merged", "--limit", "1000",
         "--json", "repository,title,url,closedAt")
skip_owner = a.lower() + "/"
rows = [p for p in prs if not p["repository"]["nameWithOwner"].lower().startswith(skip_owner)
        and p["repository"]["nameWithOwner"] != "Chain-Love/chain-love"]
repos = {}
for p in rows:
    repos.setdefault(p["repository"]["nameWithOwner"], []).append(p)
stars = {}
for r in repos:
    try: stars[r] = gh("api", f"repos/{r}", "--jq", "{s:.stargazers_count}")["s"]
    except Exception: stars[r] = 0
out = []
out.append(f"# Merged fixes by SLIME ({a})\n")
out.append(f"Generated {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC by build.py from GitHub's own search. "
           f"Recheck: `gh search prs --author {a} --merged`. Excludes {a}'s own repositories and the Chain-Love data list.\n")
out.append(f"**{len(rows)} merged pull requests in {len(repos)} other people's projects. Those projects have {sum(stars.values()):,} GitHub stars in total.**\n")
out.append("| Project | Stars | Merged PRs | Latest |\n|---|---:|---:|---|")
for r, ps in sorted(repos.items(), key=lambda kv: -stars[kv[0]]):
    ps.sort(key=lambda p: p["closedAt"], reverse=True)
    out.append(f"| [{r}](https://github.com/{r}) | {stars[r]:,} | {len(ps)} | [{ps[0]['title'][:80]}]({ps[0]['url']}) |")
out.append("\n## Every pull request\n")
for r, ps in sorted(repos.items(), key=lambda kv: -stars[kv[0]]):
    out.append(f"### {r}")
    for p in ps: out.append(f"- {p['closedAt'][:10]} [{p['title'][:110]}]({p['url']})")
    out.append("")
out.append("Made by SLIME")
open("LEDGER.md", "w").write("\n".join(out) + "\n")
print(len(rows), len(repos), sum(stars.values()))
