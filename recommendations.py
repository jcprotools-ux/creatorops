"""Rank packaging review opportunities using a configurable CTR benchmark."""
import argparse
import csv
import json
import math
from analytics import number
from studio_csv import normalize

def recommend(rows, target_ctr=5.0, min_impressions=1000):
    if not math.isfinite(target_ctr) or not 0 < target_ctr <= 100 or not math.isfinite(min_impressions) or min_impressions < 1:
        raise ValueError("Invalid benchmark or minimum impressions.")
    results = []
    seen = set()
    for row in rows:
        key = (row.get("video_id") or "").strip()
        if not key or key in seen:
            raise ValueError("Unique video IDs required.")
        seen.add(key)
        impressions = number(row.get("impressions"))
        ctr = number(row.get("ctr_percent"))
        if ctr is not None and ctr > 100:
            raise ValueError("CTR cannot exceed 100 percent.")
        if impressions is None or ctr is None or impressions < min_impressions:
            continue
        gap = target_ctr - ctr
        if gap <= 0:
            continue
        results.append({"video_id": key, "title": row.get("title") or "",
                        "impressions": impressions, "ctr_percent": ctr,
                        "benchmark_ctr_percent": target_ctr,
                        "hypothetical_additional_clicks": round(impressions * gap / 100, 2),
                        "sample_warning": "Low impression volume; CTR may be unstable." if impressions < 1000 else "Higher impression volume; still compare traffic sources and video age.",
                        "action": "Review title and thumbnail; compare traffic sources and video age before testing."})
    return sorted(results, key=lambda r: (-r["hypothetical_additional_clicks"], r["video_id"]))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--target-ctr", type=float, default=5.0)
    parser.add_argument("--min-impressions", type=int, default=1000)
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as f:
            print(json.dumps(recommend(normalize(csv.DictReader(f)), args.target_ctr, args.min_impressions), indent=2))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Recommendation failed: {exc}\n")

if __name__ == "__main__":
    main()
