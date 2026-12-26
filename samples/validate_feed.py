#!/usr/bin/env python3
"""Sample product-feed validator by Viola. Usage: python3 validate_feed.py in.csv cleaned.csv report.md"""
import csv, sys
from collections import OrderedDict

inp, cleaned_path, report_path = sys.argv[1], sys.argv[2], sys.argv[3]
rows = list(csv.DictReader(open(inp, newline='', encoding='utf-8')))
seen, kept, issues = {}, [], []
for i, r in enumerate(rows, start=2):  # line 1 = header
    sku = (r.get('sku') or '').strip()
    title = (r.get('title') or '').strip()
    cat = (r.get('category') or '').strip().title()
    cur = (r.get('currency') or '').strip().upper()
    fixes = []
    if title != (r.get('title') or ''): fixes.append('title trimmed')
    if cat != (r.get('category') or ''): fixes.append('category normalized')
    if cur != (r.get('currency') or ''): fixes.append('currency uppercased')
    try:
        price = float(r.get('price'))
        if price <= 0: issues.append((i, sku, 'REJECT', f'price {price} not > 0')); continue
        price_s = f'{price:.2f}'
        if price_s != str(r.get('price')).strip(): fixes.append('price formatted to 2dp')
    except (TypeError, ValueError):
        issues.append((i, sku, 'REJECT', f"price {r.get('price')!r} not a number")); continue
    try:
        stock = int(r.get('stock'))
        if stock < 0: issues.append((i, sku, 'REJECT', f'stock {stock} negative')); continue
    except (TypeError, ValueError):
        issues.append((i, sku, 'REJECT', f"stock {r.get('stock')!r} not an integer")); continue
    if not sku: issues.append((i, sku, 'REJECT', 'missing sku')); continue
    if not title: issues.append((i, sku, 'REJECT', 'missing title')); continue
    if not cat: issues.append((i, sku, 'FLAG', 'missing category — kept, needs buyer decision'))
    if sku in seen:
        issues.append((i, sku, 'DEDUP', f'duplicate of line {seen[sku]} — removed')); continue
    seen[sku] = i
    if fixes: issues.append((i, sku, 'FIXED', '; '.join(fixes)))
    kept.append(OrderedDict(sku=sku, title=title, price=price_s, currency=cur, category=cat, stock=stock))

with open(cleaned_path, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['sku','title','price','currency','category','stock'])
    w.writeheader(); w.writerows(kept)

lines = ['# Product-feed validator report (sample)', '',
         f'Input rows: {len(rows)} · Kept: {len(kept)} · Issues: {len(issues)}', '',
         '| Line | SKU | Action | Reason |', '|---:|---|---|---|']
lines += [f'| {i} | {sku or "—"} | {a} | {why} |' for i, sku, a, why in issues]
lines += ['', 'How to verify (2 minutes): re-run `python3 validate_feed.py product-feed-messy.csv cleaned.csv report.md`',
          'and diff the outputs — deterministic, no hidden steps. Rejected rows are never silently dropped:',
          'every removal above names its line and reason.']
open(report_path, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(f'rows={len(rows)} kept={len(kept)} issues={len(issues)}')
