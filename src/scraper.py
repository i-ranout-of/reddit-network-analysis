import praw
import pandas as pd
from datetime import timezone, datetime, timedelta
import sys
import os

# Ensure src module is accessible
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.config import *

def get_posts():
    """
    Scrape recent posts from configured subreddits and save them to CSV.
    """
    reddit = praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_SECRET,
        user_agent=USER_AGENT
    )

    cutoff_date = datetime.now(timezone.utc) - timedelta(days=DAYS_BACK)
    all_posts = []

    for sub in SUBREDDITS:
        subreddit = reddit.subreddit(sub)
        for post in subreddit.new(limit=1000):
            post_time = datetime.fromtimestamp(post.created_utc, tz=timezone.utc)
            if post_time < cutoff_date:
                continue
            all_posts.append({
                'id': post.id,
                'title': post.title,
                'subreddit': sub,
                'author': str(post.author),
                'score': post.score,
                'num_comments': post.num_comments,
                'created_utc': post_time
            })

    os.makedirs("data", exist_ok=True)
    df = pd.DataFrame(all_posts)
    df.to_csv("data/reddit_posts.csv", index=False)
    print("Saved", len(df), "posts.")

if __name__ == '__main__':
    get_posts()
