# CreatorOps desktop prototype

Install Python 3.9+ with Tkinter support. On some Linux distributions Tkinter is a separate system package. Clone or download this repository and run `python desktop.py` from its directory.

1. Click Import CSV and choose `examples/videos.csv` or your own metadata export.
2. Review the issue and link columns.
3. Click Export report to save JSON locally.

The application does not connect to YouTube, modify videos, or check whether URLs are reachable. It requires a desktop graphical environment; Android is not supported by this interface. Keep real channel exports private.

Run `python -m unittest -v` to exercise the core audit tests. Desktop interaction requires manual testing.
