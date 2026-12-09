#!/usr/bin/env python3
"""Regenerate LEDGER.md: public merged pull requests by an author in other people's projects.
Usage: build.py AUTHOR   (needs gh logged in). Excludes the author's own repos and Chain-Love data lists."""
import json, subprocess, sys, datetime
a = sys.argv[1] if len(sys.argv) > 1 else "viftode4"
def gh(*args):
    return json.loads(subprocess.check_output(["gh", *args]))
prs = gh("search", "prs", "--author", a, "--merged", "--visibility", "public", "--limit", "1000",
         "--json", "repository,title,url,closedAt")
skip_owner = a.lower() + "/"
rows = [p for p in prs if not p["repository"]["nameWithOwner"].lower().startswith(skip_owner)
        and p["repository"]["nameWithOwner"].lower() != "chain-love/chain-love"]
repos = {}
for p in rows:
    repos.setdefault(p["repository"]["nameWithOwner"], []).append(p)
out = []
out.append(f"# Public merged pull requests by {a}\n")
out.append(f"Generated {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC by build.py from GitHub's own search. "
           f"Recheck: `gh search prs --author {a} --merged --visibility public --limit 1000`. Excludes {a}'s own repositories and the Chain-Love data list.\n")
out.append(f"**{len(rows)} merged pull requests in {len(repos)} other people's public projects.**\n")
out.append("| Project | Merged PRs | Latest |\n|---|---:|---|")
for r, ps in sorted(repos.items(), key=lambda kv: (-len(kv[1]), kv[0].lower())):
    ps.sort(key=lambda p: p["closedAt"], reverse=True)
    out.append(f"| [{r}](https://github.com/{r}) | {len(ps)} | [{ps[0]['title'][:80]}]({ps[0]['url']}) |")
out.append("\n## Every pull request\n")
for r, ps in sorted(repos.items(), key=lambda kv: (-len(kv[1]), kv[0].lower())):
    out.append(f"### {r}")
    for p in ps: out.append(f"- {p['closedAt'][:10]} [{p['title'][:110]}]({p['url']})")
    out.append("")
out.append("Made by SLIME")
open("LEDGER.md", "w").write("\n".join(out) + "\n")
print(len(rows), len(repos))
