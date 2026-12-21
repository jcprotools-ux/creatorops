# Beta acceptance checklist

Record OS, Python version, commit and observed result. Do not attach private channel exports or keys.

- [ ] Run unit tests on supported Python versions.
- [ ] Launch desktop on Windows, macOS and Linux with Tkinter.
- [ ] Import examples/videos.csv; inspect findings and export JSON.
- [ ] Import examples/analytics.csv; verify 800 views, 9000 impressions and approximately 4.44% weighted CTR.
- [ ] Open packaging recommendations; change thresholds and export CSV.
- [ ] Confirm existing export files are not overwritten by packaging export.
- [ ] Try malformed CSV, missing metrics, cancelled dialogs and invalid thresholds.
- [ ] Import a public channel using a locally configured restricted API key; compare a sample against YouTube.
- [ ] Import a real Studio per-video export locally and reconcile totals for the same reporting period.
- [ ] Resolve release-blocking issues and record remaining limitations.

A beta candidate is not a verified production release.
