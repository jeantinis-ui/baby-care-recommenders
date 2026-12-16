"""Convert the Amazon Baby product metadata (meta_Baby.json or meta_Baby.json.gz) to data/meta_Baby.csv.

Each line of the source is a Python-dict literal (single quotes), so it is parsed with ast.literal_eval.
Related-product lists are joined with "|"; HTML entities such as "&amp;" are decoded.

Usage:  python convert_json_to_csv.py [path/to/meta_Baby.json(.gz)] [output.csv]
"""
import ast, csv, gzip, html, os, sys

src = sys.argv[1] if len(sys.argv) > 1 else next(
    (p for p in ["data/meta_Baby.json.gz", "data/meta_Baby.json"] if os.path.exists(p)), "data/meta_Baby.json.gz")
dst = sys.argv[2] if len(sys.argv) > 2 else "data/meta_Baby.csv"
LISTS = ["also_bought", "also_viewed", "bought_together", "buy_after_viewing"]
COLS = ["asin", "title", "brand", "price", "description", "categories", "sales_rank", "image_url",
        *LISTS, *["n_" + k for k in LISTS]]

opener = gzip.open if src.endswith(".gz") else open
n = 0
with opener(src, "rt", encoding="utf-8") as f, open(dst, "w", newline="", encoding="utf-8") as g:
    w = csv.DictWriter(g, fieldnames=COLS)
    w.writeheader()
    for line in f:
        d = ast.literal_eval(line)
        rel = d.get("related") or {}
        row = {
            "asin": d["asin"],
            "title": html.unescape(d.get("title", "")),
            "brand": html.unescape(d.get("brand", "")),
            "price": d.get("price", ""),
            "description": html.unescape(d.get("description", "")),
            "categories": " | ".join(" > ".join(c) for c in d.get("categories", [])),
            "sales_rank": "; ".join(f"{k}: {v}" for k, v in (d.get("salesRank") or {}).items()),
            "image_url": d.get("imUrl", ""),
        }
        for k in LISTS:
            v = rel.get(k, [])
            row[k] = "|".join(v)
            row["n_" + k] = len(v)
        w.writerow(row)
        n += 1
print(f"Wrote {n:,} products to {dst}")
