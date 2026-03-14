# Reddit Clip Picker

A lightweight Python script that fetches top posts from public Reddit subreddits to identify content for a TikTok storytelling channel.

## What This Tool Does

- Reads top posts from a configurable list of public subreddits (e.g. r/AmItheAsshole, r/tifu)
- Filters by upvote count, word count, and recency
- Outputs a ranked JSON list of candidate posts for manual review

## What This Tool Does NOT Do

- Does **not** post, vote, comment, or write anything to Reddit
- Does **not** access any user account data or private information
- Does **not** store or transmit Reddit data to third parties
- Does **not** scrape — all access is through the official Reddit API via [PRAW](https://praw.readthedocs.io/)

## API Access Pattern

| Property | Value |
|---|---|
| Access type | Read-only |
| Auth method | OAuth2 app credentials (script type, no user login) |
| Rate limiting | Handled automatically by PRAW (≤ 60 requests/minute) |
| Data accessed | Public subreddit listings only |
| Endpoints used | `GET /r/{subreddit}/top` |

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Add your Reddit API credentials to .env
python fetch_reddit_posts.py
```

## Configuration

Edit the constants at the top of `fetch_reddit_posts.py`:

```python
SUBREDDITS = ["AmItheAsshole", "TrueOffMyChest", ...]  # Target subreddits
MIN_UPVOTES = 500       # Minimum upvotes to consider
MIN_WORDS = 300         # Minimum post length
MAX_WORDS = 800         # Maximum post length
HOURS_BACK = 72         # How far back to search
```

## Output

Produces `reddit_candidates.json` — a locally saved list of candidate posts. No data is sent anywhere.

## Reddit API Credentials

Create a "script" type app at [reddit.com/prefs/apps](https://www.reddit.com/prefs/apps). No user login or OAuth flow is required — app credentials alone are sufficient for read-only public data access.

## License

MIT
