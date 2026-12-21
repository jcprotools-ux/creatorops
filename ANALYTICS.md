# Offline analytics

Export per-video analytics from YouTube Studio for a single reporting period. Normalize column names to video_id,title,views,impressions,ctr_percent,watch_hours (English numeric formatting). Remove totals rows. CTR is a percentage, not a fraction. Run `python analytics.py examples/analytics.csv`.

Missing metrics remain unknown, and totals may be partial; inspect metric_coverage. Weighted CTR uses only rows with known CTR and positive impressions and is an estimate based on exported rounded values. This is not a direct Studio export parser or authenticated Analytics API integration. Keep private exports out of the public repository.
