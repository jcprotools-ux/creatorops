# Packaging review recommendations

Run `python recommendations.py examples/analytics.csv --target-ctr 5 --min-impressions 1000`.

The engine ranks videos by impressions multiplied by the positive gap between a user-selected CTR benchmark and observed CTR. This estimates hypothetical additional impression clicks at unchanged impressions, not predicted views or guaranteed growth. The default 5% and 1000 impressions are configurable examples, not universal YouTube standards. Missing metrics are excluded. Compare similar reporting periods, traffic sources and video ages before acting. No metadata is changed automatically.
