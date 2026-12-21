"""Find configured legacy URLs in video metadata without network requests."""
import argparse
import csv
import json
import re
from urllib.parse import urlsplit

def matches(url, domain):
    host = urlsplit(url).hostname or ""
    domain = domain.strip().lower().rstrip(".")
    host = host.lower().rstrip(".")
    return bool(domain) and (host == domain or host.endswith("." + domain))

def scan(rows, domains):
    findings = []
    for number, row in enumerate(rows, 2):
        for url in re.findall(r'https?://[^\s<>"]+', row.get("description") or ""):
            url = url.rstrip(".,;!?)")
            try:
                matched = any(matches(url, domain) for domain in domains)
            except ValueError:
                continue
            if matched:
                findings.append({"row": number, "video_id": row.get("video_id", ""), "url": url})
    return findings

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--domain", action="append", required=True, help="Legacy domain; repeat for multiple domains")
    args = parser.parse_args()
    with open(args.csv_file, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if "description" not in (reader.fieldnames or []):
            parser.error("CSV requires a description column")
        print(json.dumps(scan(reader, args.domain), indent=2))

if __name__ == "__main__":
    main()
