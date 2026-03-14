#!/usr/bin/env python3
"""
fetch_reddit_posts.py

A read-only tool that fetches top posts from public Reddit subreddits
using the Reddit API (PRAW). Used to identify content for a TikTok
storytelling channel.

Access pattern:
- Read-only (no posting, no voting, no user data access)
- OAuth2 app credentials (script type, no user login required)
- Respects PRAW's built-in rate limiting (60 requests/minute max)
- Targets only public subreddits

Usage:
  pip install -r requirements.txt
  cp .env.example .env       # Add your Reddit API credentials
  python fetch_reddit_posts.py

Output:
  reddit_candidates.json     # Ranked list of posts for review
"""

import json
import os
import time
from datetime import datetime, timezone, timedelta

import praw
from dotenv import load_dotenv

load_dotenv()

# Subreddits to fetch from (all public)
SUBREDDITS = [
    "AmItheAsshole",
    "TrueOffMyChest",
    "relationship_advice",
    "tifu",
    "confessions",
]

# Filters
MIN_UPVOTES = 500
MIN_WORDS = 300
MAX_WORDS = 800
HOURS_BACK = 72


def get_reddit_client() -> praw.Reddit:
    """Initialize read-only Reddit client using app credentials."""
    return praw.Reddit(
        client_id=os.getenv("REDDIT_CLIENT_ID"),
        client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
        user_agent=os.getenv("REDDIT_USER_AGENT", "reddit-clip-picker/1.0 by /u/your_username"),
        # No username/password — read-only app access only
    )


def estimate_read_time_seconds(text: str) -> int:
    """Estimate TTS read time at ~150 words/minute."""
    return int((len(text.split()) / 150) * 60)


def clean_text(text: str) -> str:
    """Remove Reddit formatting, URLs, and usernames."""
    import re
    text = re.sub(r'\n*(edit|update):.*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'u/\w+', 'someone', text)
    text = re.sub(r'r/\w+', 'this community', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def fetch_posts(reddit: praw.Reddit) -> list[dict]:
    """
    Fetch top posts from target subreddits.
    Uses only public read endpoints — no authentication required.
    PRAW automatically respects Reddit's rate limits.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS_BACK)
    posts = []

    for subreddit_name in SUBREDDITS:
        print(f"Fetching r/{subreddit_name}...")
        subreddit = reddit.subreddit(subreddit_name)

        try:
            for submission in subreddit.top(time_filter="week", limit=50):
                # Skip posts outside time window
                created = datetime.fromtimestamp(submission.created_utc, tz=timezone.utc)
                if created < cutoff:
                    continue

                # Skip low-engagement posts
                if submission.score < MIN_UPVOTES:
                    continue

                # Skip link posts or removed content
                if not submission.selftext or submission.selftext in ("[removed]", "[deleted]"):
                    continue

                text = clean_text(submission.selftext)
                word_count = len(text.split())

                if word_count < MIN_WORDS or word_count > MAX_WORDS:
                    continue

                posts.append({
                    "id": submission.id,
                    "subreddit": subreddit_name,
                    "title": submission.title,
                    "url": f"https://reddit.com{submission.permalink}",
                    "upvotes": submission.score,
                    "num_comments": submission.num_comments,
                    "word_count": word_count,
                    "read_time_seconds": estimate_read_time_seconds(text),
                    "created_utc": created.isoformat(),
                })

        except Exception as e:
            print(f"  Error fetching r/{subreddit_name}: {e}")

        time.sleep(1)  # Polite delay between subreddits

    return posts


def main():
    print("Connecting to Reddit API (read-only)...")
    reddit = get_reddit_client()

    print(f"Fetching posts from last {HOURS_BACK} hours...\n")
    posts = fetch_posts(reddit)

    print(f"\nFound {len(posts)} posts matching filters.")

    # Sort by upvotes as a simple proxy for quality
    posts.sort(key=lambda x: x["upvotes"], reverse=True)

    with open("reddit_candidates.json", "w") as f:
        json.dump(posts, f, indent=2, ensure_ascii=False)

    print(f"Saved to reddit_candidates.json")

    # Print summary
    for i, post in enumerate(posts[:10]):
        print(f"\n[{i}] r/{post['subreddit']} — {post['upvotes']:,} upvotes")
        print(f"    {post['title'][:80]}")
        print(f"    {post['read_time_seconds']}s read | {post['url']}")


if __name__ == "__main__":
    main()
