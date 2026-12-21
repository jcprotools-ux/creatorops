# CreatorOps

[![Tests](https://github.com/jcprotools-ux/creatorops/actions/workflows/tests.yml/badge.svg)](https://github.com/jcprotools-ux/creatorops/actions/workflows/tests.yml)

Free, open-source, local-first tools for independent video creators.

**Status: 0.1.0 beta candidate.** Automated core tests pass; desktop and live API validation remain pending.

## Features
- Metadata audits, legacy domain detection and local snapshots.
- Optional public YouTube metadata import using an API key.
- Offline per-video analytics and common English Studio CSV header recognition.
- Configurable CTR opportunity ranking and CSV report exports.
- Tkinter desktop interface.

## Quick start
Install Python 3.9 or newer (with Tkinter for desktop use). No third-party Python packages required.

```sh
git clone https://github.com/jcprotools-ux/creatorops.git
cd creatorops
python desktop.py
```

Without a GUI, try:
```sh
python creatorops.py examples/videos.csv
python analytics.py examples/analytics.csv
python recommendations.py examples/analytics.csv
python -m unittest discover -v
```

## Documentation
- [Metadata usage](USAGE.md)
- [Desktop setup](DESKTOP.md)
- [Public YouTube import](YOUTUBE.md)
- [Analytics](ANALYTICS.md)
- [Recommendations](RECOMMENDATIONS.md)
- [Beta testing checklist](BETA_TESTING.md)

## Privacy and limitations
Local audits and analytics do not send data to a server. Optional public metadata imports contact Google's API. No owner OAuth, automatic channel edits, or live link checking. CTR opportunities are hypothetical, not forecasts. Do not commit private exports or credentials.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Report reproducible issues with synthetic data via [GitHub Issues](https://github.com/jcprotools-ux/creatorops/issues).

[MIT license](LICENSE).
