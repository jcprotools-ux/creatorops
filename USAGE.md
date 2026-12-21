# CreatorOps: early development

CreatorOps is an offline metadata auditing toolkit for independent video creators. Requires Python 3.9 or newer; no third-party packages or API keys.

## Quick start

```sh
python creatorops.py examples/videos.csv
python -m unittest -v
```

Input is a UTF-8 CSV with `title` and `description` columns and an optional `video_id` column. The program outputs a JSON report. It does not modify YouTube or contact external websites. Links are extracted, not checked for availability. Duplicate titles are potential review items, not proof of duplicate footage.

Use synthetic data for public bug reports. Keep real channel exports and credentials private.

## Roadmap

- Metadata audit improvements and CSV export
- Configurable legacy-link rules
- Local metadata snapshots and comparisons
- Analytics import and reporting

This is an early prototype, not a production release.
