# Baby-Care Product Recommendation Engines

Five recommendation engines (popularity, content-based TF-IDF, item-item collaborative filtering, matrix
factorization with SVD, and a tuned hybrid) built and compared on 71,317 Amazon Baby-category products.

## Summary of findings

Using the Amazon Baby product catalog and 6,000 shoppers simulated from its real "also bought" / "bought together"
links (the dataset has no customer IDs or ratings), I compared five recommenders on each shopper's held-out latest
purchases. A **hybrid** that blends item-item collaborative filtering (50%), SVD matrix factorization (20%), TF-IDF
text similarity (10%) and popularity (20%), with weights tuned on a separate group of 1,200 shoppers, performed best:
on 4,800 evaluation shoppers it put at least one real next purchase in the top 10 for **18.3%** of them, versus
16.0% for item-item CF (the best single model, **+15%**) and 11.9% for a best-seller list (**+54%**). It led at
every history length, including shoppers with only 1–3 purchases, while recommending 37% of the catalog at
least once (best sellers showed the same 16 products to everyone). Text similarity was weak on its own (6.4%) but is
the only method that can recommend brand-new products: for 65% of never-bought products, its top-10 similar items
included a real co-purchase partner. Because the shoppers are simulated from the same co-purchase graph that the
collaborative models learn from, the gaps between models are the finding; absolute rates should be re-checked on
real purchase or review data before deployment.

| Model | HitRate@10 | Recall@10 | NDCG@10 | Catalog coverage |
|---|---|---|---|---|
| Popularity | 11.9% | 4.9% | 0.034 | 0.2% |
| Content (TF-IDF) | 6.4% | 3.2% | 0.020 | 75.2% |
| Item-item CF | 16.0% | 7.6% | 0.050 | 64.4% |
| Matrix factorization (SVD) | 13.0% | 6.1% | 0.041 | 5.3% |
| **Hybrid** | **18.3%** | **8.7%** | **0.056** | 37.3% |

## Data

**Amazon product data (2014), Baby category metadata** — Julian McAuley, UC San Diego.

- Dataset page: https://cseweb.ucsd.edu/~jmcauley/datasets/amazon/links.html (Baby → "metadata")
- Direct file listing (`meta_Baby.json.gz`, 30 MB): https://cseweb.ucsd.edu/~jmcauley/pml/data/

Each line is one product as a Python-dict literal: `asin`, `title`, `description`, `brand`, `price`, `categories`,
`imUrl`, `salesRank` and `related` (`also_bought`, `also_viewed`, `bought_together`, `buy_after_viewing`).
Data files are not committed (see `.gitignore`).

If you use the data, please cite:
J. McAuley, C. Targett, Q. Shi, A. van den Hengel. *Image-based recommendations on styles and substitutes.* SIGIR 2015.

## How to run

```bash
pip install -r requirements.txt
# download meta_Baby.json.gz into data/ (link above), then:
python convert_json_to_csv.py        # writes data/meta_Baby.csv (71,317 rows)
jupyter notebook baby_care_recommenders.ipynb
```

In Jupyter use **Kernel → Restart & Run All**. The notebook runs top to bottom on a fresh kernel in about a minute
on a laptop, and every random step is seeded (`SEED = 42`), so the numbers above reproduce exactly. The committed
notebook already contains all outputs. To read the CSV from another location, set the `BABY_DATA` environment
variable to its path.

## Repository contents

| Path | What it is |
|---|---|
| `baby_care_recommenders.ipynb` | Final notebook, executed with outputs saved: data loading, EDA, shopper simulation, five recommenders, evaluation, cold-start analysis, sample recommendations |
| `convert_json_to_csv.py` | Converts `meta_Baby.json(.gz)` to `data/meta_Baby.csv` (list columns joined with `\|`) |
| `Slides/baby_care_recommenders_slides.pdf` | 14-slide deck for a 15-minute presentation |
| `Slides/speaker_notes.md` | Speaker notes, about one minute per slide |
| `baby_care_recommenders_report.pdf` | Final report (8 pages): data, method, results, limitations |
| `requirements.txt` | Python packages (tested with Python 3.13) |
| `data/` | Where the downloaded and converted data go (git-ignored) |

## Method in brief

1. **Catalog**: 71,241 titled products; 8 sub-categories derived from title keywords (the source labels everything "Baby").
2. **Shoppers**: 6,000 synthetic shoppers in 6 personas (e.g. feeding focused, on-the-go parent). Baskets of 4–30
   products are random walks: 65% follow a real co-purchase link, 25% jump within the persona's categories, 10% random popular product.
3. **Split**: last 20% of each basket (at least 2 products) held out; 1,200 shoppers tune the hybrid, 4,800 are evaluated.
4. **Models**: popularity; TF-IDF on title, brand and description; item-item cosine CF with shrinkage
   (`sim × c / (c + 10)`); 64-factor truncated SVD on an IDF-weighted matrix; min-max-scaled weighted hybrid.
5. **Metrics**: HitRate, Precision, Recall and NDCG at 10, catalog coverage and novelty; segment analysis by history
   length and persona; item cold-start test for products no shopper bought.

## Limitations

- Shoppers are simulated, not observed, and are generated from the same co-purchase graph the collaborative models
  learn from, which flatters those models.
- Sub-categories come from keyword rules; about a quarter of products fall into "Other".
- Next steps: validate on the matching review data (`reviews_Baby.json`), add baby-age signals, A/B test against the
  existing "also bought" widget.
