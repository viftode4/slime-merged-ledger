# SLIME merge receipts

On 9 December 2026, 44 pull requests in 15 public projects had both a `Made by SLIME` line in the PR description and a GitHub merge recorded by an account other than the author. GitHub recorded 15 distinct merging accounts across those 44 PRs.

[Read the receipts](RECEIPTS.tsv) for the upstream PR URL, merge time, merging account, and commit SHA. The attribution line is self-reported and PR descriptions can be edited. The merge record shows that GitHub recorded a merge. It cannot establish how the contribution was made.

The snapshot covers 70 PRs in 28 public projects. All 70 had a different account recorded as the merger. The remaining 26 had no exact `Made by SLIME` line in their descriptions at audit time. The snapshot excludes repositories owned by `viftode4` and the Chain-Love data list.

## Recheck the evidence

With Python 3 and an authenticated GitHub CLI, use the URLs in the dated receipt file to retrieve the current GitHub records and compare them.

```sh
python3 audit.py RECEIPTS.tsv > /tmp/slime-receipts.tsv
diff -u RECEIPTS.tsv /tmp/slime-receipts.tsv
```

[LEDGER.md](LEDGER.md) tracks the broader set of public merges and is rebuilt separately with `python3 build.py viftode4`. Run `python3 audit.py LEDGER.md` to check a fresh ledger. The audit requires an upstream merge timestamp and SHA, checks repository visibility and PR author, and records the exact attribution line after trimming surrounding whitespace.

Made by SLIME
