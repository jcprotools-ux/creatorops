"""Analyze per-video CSV metrics for one consistent reporting period."""
import argparse
import csv
import json
import math

def number(value):
    if value is None or not str(value).strip():
        return None
    n = float(str(value).strip().replace(",", "").rstrip("%"))
    if not math.isfinite(n) or n < 0:
        raise ValueError("Metrics must be finite and nonnegative.")
    return n

def summarize(rows):
    videos = []
    seen = set()
    for row in rows:
        key = (row.get("video_id") or "").strip()
        if not key or key in seen:
            raise ValueError("Unique video_id values are required; exclude totals rows.")
        seen.add(key)
        item = {"video_id": key, "title": row.get("title") or ""}
        for field in ("views", "impressions", "ctr_percent", "watch_hours"):
            item[field] = number(row.get(field))
        if item["ctr_percent"] is not None and item["ctr_percent"] > 100:
            raise ValueError("CTR must be between 0 and 100 percent.")
        videos.append(item)
    totals = {}
    for field in ("views", "impressions", "watch_hours"):
        values = [v[field] for v in videos if v[field] is not None]
        totals[field] = sum(values) if values else None
    eligible = [v for v in videos if v["impressions"] and v["ctr_percent"] is not None]
    denominator = sum(v["impressions"] for v in eligible)
    weighted = sum(v["impressions"] * v["ctr_percent"] for v in eligible) / denominator if denominator else None
    return {"videos": len(videos), "totals": totals, "weighted_ctr_percent": weighted,
            "ctr_covered_impressions": denominator,
            "metric_coverage": {f: sum(v[f] is not None for v in videos) for f in ("views", "impressions", "ctr_percent", "watch_hours")},
            "top_by_views": sorted((v for v in videos if v["views"] is not None), key=lambda v: -v["views"])[:10]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as f:
            print(json.dumps(summarize(csv.DictReader(f)), indent=2))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Analytics import failed: {exc}\n")

if __name__ == "__main__":
    main()
