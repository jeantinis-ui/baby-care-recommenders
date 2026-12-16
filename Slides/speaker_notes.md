# Speaker notes — Baby-Care Recommendation Engines

15-minute talk, about one minute per slide.

## Slide 1: Recommending the next baby-care purchase

Hi everyone. Over the next fifteen minutes I'll walk through how I built and compared five recommendation engines for baby-care products: what the data looks like, how I created shoppers to test on, which model won, and what I'd ship. One thing to flag up front: the data has products but no customers, so the shoppers are simulated. I'll explain how and why that's still useful.

## Slide 2: Parents shop in bursts, and each purchase hints at the next one

Baby care is a great recommendation problem because needs come in bursts and are strongly linked: one purchase predicts the next. So the task is simple to state: for every shopper, produce a top-ten list of products they haven't bought, and judge it by whether it contains what they actually bought next.

## Slide 3: 71,317 Amazon baby products, but no customers

The dataset is Amazon's product metadata for the Baby category: 71 thousand products with text, brand, price, and crucially the "customers also bought" and "bought together" links. Median price is about twenty dollars. What it does not have is customers: there are no user IDs or ratings. And everything is labelled just "Baby", so I wrote keyword rules to split products into eight shopper-meaningful sub-categories.

## Slide 4: A small head of products drives most co-purchases

Two things stand out in the catalog. First, popularity is extremely concentrated: the top one percent of products receive more than half of all "also bought" mentions. Products like the Soothie pacifier and the OXO bottle brush are everywhere. That makes a best-seller list tempting, and we'll see it's a trap. Second, Nursery & Sleep and Feeding are the biggest sub-categories. About a quarter of titles didn't match any keyword rule and sit in "Other".

## Slide 5: 6,000 shoppers whose baskets follow real co-purchase links

Since there are no customers, I simulated them, but grounded in real behaviour. Each shopper gets one of six personas, like "feeding focused" or "on-the-go parent", which sets which categories they care about. Their basket is a random walk: most steps follow a real Amazon "also bought" link from their last product, some jump to another popular product in their categories, and ten percent is pure noise. That gives 6,000 shoppers and about 69 thousand purchases. The honest caveat: the absolute accuracy numbers won't transfer to production, but comparing models on the same shoppers is still meaningful.

## Slide 6: Hide the latest purchases, then see who finds them

The evaluation is a classic hold-out. For every shopper I hide the last twenty percent of their basket and ask each model for a top ten. A separate group of 1,200 shoppers is used only to tune the hybrid, so the 4,800 evaluation shoppers are never seen during tuning. I score on four things: hit rate, recall, NDCG which rewards ranking hits higher, and coverage, which tells us whether the model shows variety or the same few products to everyone.

## Slide 7: From “best sellers” to a tuned blend

Here are the five contenders. Popularity is the baseline. Content-based uses TF-IDF on product text, so it needs no other shoppers. Item-item collaborative filtering is the classic "bought this, also bought that"; one fix mattered a lot here: shrinking similarities for pairs only one or two shoppers share, otherwise rare products look perfectly similar. SVD learns 64 latent taste factors. And the hybrid blends all four, with weights picked by grid search on the tuning shoppers: half item-item CF, then SVD and popularity, and a little text.

## Slide 8: The hybrid finds a real next purchase for 1 in 5.5 shoppers

Here's the headline. The hybrid gets at least one correct next purchase into the top ten for 18.3 percent of shoppers, roughly one in five and a half. That's 15 percent better than the best single model, item-item CF, and 54 percent better than recommending best sellers. Content-based alone is the weakest on accuracy, but keep it in mind: it's about to earn its place. Remember these are simulated shoppers, so focus on the gaps between models rather than the absolute numbers.

## Slide 9: Best sellers show the same 16 products to everyone

Accuracy isn't the only thing a store cares about. Coverage asks how much of the catalog ever gets recommended. Popularity covers 0.2 percent: the same sixteen products for everyone. SVD is also narrow. Content and item-item CF spread across most of the catalog. The hybrid sits in a healthy middle: best on hit rate, recall and NDCG, while still surfacing over a third of the catalog.

## Slide 10: The hybrid leads at every history length

A common worry is the cold-start shopper with almost no history. Splitting evaluation shoppers by history length, the hybrid is best in every segment. Interesting detail: for shoppers with just one to three purchases, plain text similarity already beats best sellers. Scores fall for long histories because those baskets have wandered further from where they started, which makes the next product harder to guess.

## Slide 11: Cold start: new products

This is where content-based filtering earns its keep. Collaborative models are blind to a product nobody has bought yet, which in our setup is almost 24 thousand products. I took 441 of those and asked the text model for its ten most similar products. 65 percent of the time, that list contained a product Amazon says customers actually bought alongside it. So text similarity is how a new product gets into recommendations on day one.

## Slide 12: A newborn’s parent moving from bottles to solids

To make this concrete, here's one shopper. They've bought changing gear, a teether, a bottle, and most recently silicone spoons, so they're starting solids. The hybrid's top recommendation is a suction bowl, and that's exactly what they bought next. The rest of the list reads sensibly too: replacement nipples for the bottle they own, more feeding gear, food storage. To be fair, I picked this shopper because they got a hit; on average about one in five and a half shoppers does.

## Slide 13: Ship the hybrid, keep text as the safety net, then prove it live

So my recommendation: ship the hybrid as the default engine, because it's the most accurate overall and for every kind of shopper, while still showing real variety. Keep content-based similarity as the safety net for new products. Next steps are to re-run this on real review data, which exists as a companion file to this dataset, add a baby-age signal so we can recommend next-stage products, and A/B test against the current "also bought" widget. And the limitation once more: simulated shoppers favour collaborative methods, so the gaps matter more than the absolute rates.

## Slide 14: Questions?

To wrap up: the hybrid beats best sellers by more than half on hit rate, shows far more of the catalog, and text similarity handles brand-new products. Happy to take questions. The full notebook with all code and outputs is available if anyone wants to dig in.
