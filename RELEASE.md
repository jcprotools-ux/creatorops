# Beta distribution

The Beta source package workflow runs unit tests and produces a ZIP archive of the tracked source and a SHA-256 checksum. Download the artifact from the successful workflow run (GitHub sign-in may be required). Extract the outer artifact and source ZIP, install Python 3.9+ with Tkinter, and run python desktop.py from the extracted creatorops directory.

This is source distribution, not a standalone executable. No private exports or credentials belong in tracked files.

For an official GitHub prerelease, a maintainer should verify the acceptance checklist, create a tag v0.1.0-beta.1 at the tested commit, and publish the source archive and checksum with known limitations. Do not claim Windows/macOS or live API validation until performed.
