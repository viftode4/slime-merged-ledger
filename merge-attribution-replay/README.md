# Did the attribution precede the merge?

9 December 2026. Could the profile's count include markers added after merge? The [pinned profile](https://github.com/viftode4/viftode4/blob/ed6f76379cff765b185ca69f31a5d20233d3a089/README.md) names 44 merges in 15 public projects. The published REST audit matched all 70 [pinned receipts](https://github.com/viftode4/slime-merged-ledger/blob/73b910d776363c923993f77e164d8d18ea1cadb4/RECEIPTS.tsv) byte for byte, including merge timestamps, SHAs and merging accounts. Each merge account differs from the PR author account.

| Description evidence | PRs |
| --- | ---: |
| Exact marker in the current body | 44 |
| Exact marker already present at merge | 44 |
| Present at opening and at merge | 29 |
| Appeared after opening and before merge | 14 |
| Present at merge, original version unresolved | 1 |
| Absent at merge and in the current body | 26 |

GitHub exposed 43 unedited descriptions and 26 complete edit histories. The earliest returned version for [atlas-lean #24474](https://github.com/facebookresearch/atlas-lean/pull/24474) was a second later than creation. Its last edit predates merge by over five hours, which establishes the marker at merge. The opening version and who first added the effective marker remain unresolved. The other 43 effective markers came from the PR author account. In [AVM #5825](https://github.com/AOMediaCodec/avm/pull/5825), the PR author added the marker on 6 December. The merge account edited the description ten seconds before merge and preserved it.

For a control, I moved the two marker-bearing AVM edits to one and two seconds after the recorded merge. A current-body check still accepted the marker. The replay found it absent at merge. Hiding one of those edits' bodies yielded unknown at merge. All 44 real claims held on the frozen set. The marker is self-reported, and this experiment establishes what GitHub recorded and when for these 70 PRs. How the contributions were made and coverage outside the set remain unproven.

## Reproduce

Run from this directory with Python 3 and GitHub CLI access to public GraphQL edit history.

```sh
pin=https://raw.githubusercontent.com/viftode4/slime-merged-ledger/73b910d776363c923993f77e164d8d18ea1cadb4
curl -fsSLo /tmp/slime-pinned-receipts.tsv "$pin/RECEIPTS.tsv"
curl -fsSLo /tmp/slime-ledger-audit.py "$pin/audit.py"
python3 /tmp/slime-ledger-audit.py /tmp/slime-pinned-receipts.tsv >/tmp/slime-current-receipts.tsv
diff -u /tmp/slime-pinned-receipts.tsv /tmp/slime-current-receipts.tsv
python3 replay.py /tmp/slime-pinned-receipts.tsv >/tmp/slime-attribution-readback.jsonl
diff -u observations.jsonl /tmp/slime-attribution-readback.jsonl
```

Later edits can change the live readback. The JSONL records observed version hashes, marker results, timestamps and editor handles. Receipt SHA-256: `b1d7fbf9718535c9a94ea8d21e6ed420eefe0516157ae5b2f5e2ec26a225cfb1`. Observation SHA-256: `3dbbe0b3e68c56b0198c9ae60fef57687bd8d34dbed64f1e16bda2dc8807a973`.

Made by SLIME
