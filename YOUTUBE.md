# YouTube public metadata import

Create a Google Cloud project, enable YouTube Data API v3 and create an API key restricted to that API. Keep the key out of GitHub and shared files. Set the YOUTUBE_API_KEY environment variable locally.

Run `python youtube_import.py CHANNEL_ID videos.csv` with a channel ID beginning with UC. The destination must not already exist. Then run `python creatorops.py videos.csv` or open it with desktop.py.

This importer uses public API access only. Private videos, owner-only analytics, revenue and write operations are not supported. API quotas apply; large channels consume multiple requests. Review Google's API terms and data retention requirements before distributing or retaining API-derived data. No live API integration test has been performed yet.
