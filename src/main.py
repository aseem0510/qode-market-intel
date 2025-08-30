from __future__ import annotations
import argparse
from pathlib import Path
from .utils import get_logger
from .scraper import scrape_tweets
from .processor import normalize
from .storage import save_parquet
from .analysis import text_to_signals, attach_confidence, plot_top

LOGGER = get_logger("main")

def run(min_total: int, hours: int):
    tweets = scrape_tweets(min_total=min_total, hours=hours, max_workers=4)
    tweets = normalize(tweets)
    parquet_path = save_parquet(tweets, path="data/tweets.parquet")
    LOGGER.info(f"Saved cleaned data -> {parquet_path}")

    signals = text_to_signals(tweets, max_features=20000, min_df=3)
    top_ci = attach_confidence(signals, tweets, top_n=50)
    top_csv = "data/signals_top.csv"
    top_ci.to_csv(top_csv, index=False)
    LOGGER.info(f"Saved signals -> {top_csv}")

    plot_top(top_ci, out_path="data/signals.png", top_k=20)
    LOGGER.info("All done.")

def parse_args():
    ap = argparse.ArgumentParser(description="Real-time Market Intelligence (Twitter/X)")
    ap.add_argument("--min-total", type=int, default=2000, help="Minimum tweets to target (across hashtags)")
    ap.add_argument("--hours", type=int, default=24, help="Lookback window in hours")
    return ap.parse_args()

if __name__ == "__main__":
    args = parse_args()
    run(min_total=args.min_total, hours=args.hours)
