"""Offline YouTube metadata audit."""
import argparse
import csv
import json
import re
from collections import Counter


def audit(rows):
    titles = Counter((r.get('title') or '').strip().casefold() for r in rows)
    findings = []
    for index, row in enumerate(rows, 2):
        title = (row.get('title') or '').strip()
        description = row.get('description') or ''
        issues = []
        if not title:
            issues.append('missing_title')
        elif titles[title.casefold()] > 1:
            issues.append('duplicate_title')
        if len(title) > 100:
            issues.append('title_over_100_characters')
        if not description.strip():
            issues.append('missing_description')
        if len(description) > 5000:
            issues.append('description_over_5000_characters')
        links = re.findall(r'https?://[^\s<>]+', description)
        if issues or links:
            findings.append({'row': index, 'video_id': row.get('video_id', ''), 'issues': issues, 'links': links})
    return {'videos': len(rows), 'findings': findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_file')
    args = parser.parse_args()
    with open(args.csv_file, encoding='utf-8-sig', newline='') as source:
        reader = csv.DictReader(source)
        if not {'title', 'description'}.issubset(reader.fieldnames or []):
            parser.error('CSV must contain title and description columns')
        report = audit(list(reader))
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
