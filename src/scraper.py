from __future__ import annotations
import datetime as dt
from concurrent.futures import ThreadPoolExecutor, as_completed
import random, time
import snscrape.modules.twitter as sntwitter
import pandas as pd
from typing import List, Dict, Any
from .utils import get_logger, timeit

LOGGER = get_logger("scraper")

HASHTAGS = ["#nifty50", "#sensex", "#intraday", "#banknifty"]

def _tweet_to_dict(t) -> Dict[str, Any]:
    content = getattr(t, "rawContent", None) or getattr(t, "content", "")
    hashtags = getattr(t, "hashtags", None) or []
    mentioned = getattr(t, "mentionedUsers", None) or []
    mentions = [u.username for u in mentioned if getattr(u, "username", None)]
    return {
        "tweet_id": t.id,
        "username": t.user.username if t.user else None,
        "user_id": t.user.id if t.user else None,
        "timestamp": t.date,
        "content": content,
        "retweets": getattr(t, "retweetCount", 0),
        "likes": getattr(t, "likeCount", 0),
        "replies": getattr(t, "replyCount", 0),
        "quotes": getattr(t, "quoteCount", 0),
        "hashtags": [str(h).lower() for h in hashtags],
        "mentions": [m.lower() for m in mentions],
        "source": getattr(t, "sourceLabel", None),
        "lang": getattr(t, "lang", None),
    }

def _build_query(tag: str, since_date: str, until_date: str) -> str:
    # keep replies/quotes to retain engagement signals
    # restrict to language heuristically (eng + hindi commonly in en/hi)
    return f'({tag}) since:{since_date} until:{until_date}'

@timeit
def scrape_tweets(min_total: int = 2000, hours: int = 24, max_workers: int = 4) -> pd.DataFrame:
    """
    Scrape tweets for the given hashtags from the last `hours`.
    Uses snscrape (no paid API). Returns a DataFrame.
    """
    now = dt.datetime.utcnow()
    since_dt = now - dt.timedelta(hours=hours)
    # snscrape supports date (UTC) granularity; we filter precisely after fetching
    since_date = since_dt.date().isoformat()
    until_date = (now + dt.timedelta(days=1)).date().isoformat()

    per_tag_target = (min_total // len(HASHTAGS)) + 50  # small buffer

    def fetch_for_tag(tag: str) -> List[Dict]:
        q = _build_query(tag, since_date, until_date)
        LOGGER.info(f"Query[{tag}]: {q}")
        items = []
        try:
            for i, tw in enumerate(sntwitter.TwitterSearchScraper(q).get_items()):
                # hard stop to prevent runaway scrape (tune as needed)
                if i >= per_tag_target * 3:
                    break
                d = _tweet_to_dict(tw)
                # strict last-24h filter
                if d["timestamp"] and d["timestamp"] < since_dt:
                    continue
                items.append(d)

                # gentle pacing (avoid looking too botty)
                if i % 200 == 0 and i > 0:
                    time.sleep(random.uniform(0.5, 1.2))
        except Exception as e:
            LOGGER.warning(f"Tag {tag} scraping error: {e}")
        LOGGER.info(f"Fetched {len(items)} items for {tag}")
        return items

    all_rows: List[Dict] = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(fetch_for_tag, tag) for tag in HASHTAGS]
        for f in as_completed(futures):
            all_rows.extend(f.result())

    df = pd.DataFrame(all_rows)
    if not df.empty:
        # keep only last 24h strictly
        df = df[df["timestamp"] >= since_dt]
        df = df.drop_duplicates(subset=["tweet_id"]).reset_index(drop=True)
    LOGGER.info(f"Collected total {len(df)} tweets after filtering/dedup")
    return df
