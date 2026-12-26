# Product-feed validator report (sample)

Input rows: 10 · Kept: 4 · Issues: 8

| Line | SKU | Action | Reason |
|---:|---|---|---|
| 3 | SKU-002 | FIXED | title trimmed; category normalized; currency uppercased; price formatted to 2dp |
| 4 | SKU-001 | DEDUP | duplicate of line 2 — removed |
| 5 | SKU-003 | REJECT | missing title |
| 6 | SKU-004 | REJECT | price -4.5 not > 0 |
| 7 | SKU-005 | REJECT | price 0.0 not > 0 |
| 8 | SKU-006 | REJECT | stock -2 negative |
| 9 | SKU-007 | FLAG | missing category — kept, needs buyer decision |
| 10 | SKU-008 | REJECT | price 'abc' not a number |

How to verify (2 minutes): re-run `python3 validate_feed.py product-feed-messy.csv cleaned.csv report.md`
and diff the outputs — deterministic, no hidden steps. Rejected rows are never silently dropped:
every removal above names its line and reason.
