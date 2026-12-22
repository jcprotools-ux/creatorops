"""Normalize common English YouTube Studio per-video export headers."""
ALIASES = {
    "video_id": ("video_id", "video id", "content"),
    "title": ("title", "video title"),
    "views": ("views",),
    "impressions": ("impressions", "thumbnail impressions"),
    "ctr_percent": ("ctr_percent", "impressions click-through rate (%)", "impressions click-through rate", "thumbnail click-through rate (%)", "thumbnail click-through rate"),
    "watch_hours": ("watch_hours", "watch time (hours)"),
}

def normalize(reader, include_totals=False):
    headers = {h.strip().casefold(): h for h in (reader.fieldnames or []) if h}
    mapping = {field: next((headers[a] for a in aliases if a in headers), None)
               for field, aliases in ALIASES.items()}
    if not mapping["video_id"] or not any(mapping[f] for f in ("views", "impressions", "ctr_percent", "watch_hours")):
        raise ValueError("Expected per-video IDs and at least one recognized analytics metric.")
    for row in reader:
        key = (row.get(mapping["video_id"]) or "").strip()
        is_total = key.casefold() == "total" or (not key and (row.get(mapping["title"]) or "").strip().casefold() == "total")
        if is_total and not include_totals:
            continue
        item = {field: row.get(header, "") if header else "" for field, header in mapping.items()}
        if is_total:
            item["video_id"] = "Total"
        yield item
