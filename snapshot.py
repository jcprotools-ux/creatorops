"""Create and compare local video metadata snapshots."""
import argparse
import csv
import json
from pathlib import Path

def snapshot(rows):
    result = {}
    for row in rows:
        key = (row.get("video_id") or "").strip()
        if not key or key in result:
            raise ValueError("Every video_id must be nonempty and unique.")
        result[key] = {field: row.get(field) or "" for field in ("title", "description", "tags")}
    return result

def compare(before, after):
    return {"added": sorted(after.keys() - before.keys()),
            "removed": sorted(before.keys() - after.keys()),
            "changed": {key: [field for field in before[key] if before[key][field] != after[key].get(field)]
                        for key in sorted(before.keys() & after.keys()) if before[key] != after[key]}}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    save = commands.add_parser("save")
    save.add_argument("csv_file")
    save.add_argument("output")
    diff = commands.add_parser("compare")
    diff.add_argument("before")
    diff.add_argument("after")
    args = parser.parse_args()
    if args.command == "save":
        with open(args.csv_file, encoding="utf-8-sig", newline="") as f:
            data = snapshot(csv.DictReader(f))
        with open(args.output, "x", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    else:
        before = json.loads(Path(args.before).read_text(encoding="utf-8"))
        after = json.loads(Path(args.after).read_text(encoding="utf-8"))
        print(json.dumps(compare(before, after), indent=2))

if __name__ == "__main__":
    main()
