# CreatorOps

[![Tests](https://github.com/jcprotools-ux/creatorops/actions/workflows/tests.yml/badge.svg)](https://github.com/jcprotools-ux/creatorops/actions/workflows/tests.yml)

Free, open-source metadata auditing and management tools for independent video creators.

**Status: early prototype.** Public YouTube metadata import is implemented but not live-tested. Owner analytics and write access are planned, not implemented.

## Features
- Audit missing and duplicate titles, missing descriptions and character limits.
- Extract URLs and identify configured legacy domains.
- Save local metadata snapshots and compare changes.
- Import CSV and export audit reports through a Tkinter desktop interface.

## Quick start
Requires Python 3.9 or newer. No API keys or third-party Python packages required.

```sh
git clone https://github.com/jcprotools-ux/creatorops.git
cd creatorops
python creatorops.py examples/videos.csv
python link_audit.py examples/videos.csv --domain example.com
python snapshot.py save examples/videos.csv snapshot.json
python -m unittest discover -v
```

For the desktop interface, run `python desktop.py` with Tkinter installed. See [desktop setup](DESKTOP.md).

CSV columns: title, description, optional tags, and video_id (required and unique for snapshots).

## YouTube import
See [YouTube setup](YOUTUBE.md) for optional public metadata import using an API key.

## Privacy
Auditing and snapshots operate locally. The optional importer contacts Google's YouTube API. No YouTube changes or network link checks are performed. Do not commit private exports, snapshots, or credentials.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Report reproducible issues using synthetic data.

## Roadmap
Improve validation and desktop usability, add analytics import, and explore read-only YouTube API integration.

See [usage notes](USAGE.md) and [MIT license](LICENSE).
