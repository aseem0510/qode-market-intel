from __future__ import annotations
import re
import pandas as pd
from .utils import get_logger

LOGGER = get_logger("processor")

ALLOWED_COLUMNS = [
    "tweet_id","username","user_id","timestamp","content",
    "retweets","likes","replies","quotes","hashtags","mentions","source","lang"
]

_URL_RE = re.compile(r"https?://\S+")
_WS_RE = re.compile(r"\s+")

def _clean_text(s: str) -> str:
    if not isinstance(s, str):
        s = str(s or "")
    s = _URL_RE.sub(" ", s)
    s = s.replace("\u200b","")  # zero-width space
    s = _WS_RE.sub(" ", s).strip()
    return s

def normalize(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.copy()
    # enforce allowed schema
    df = df[[c for c in ALLOWED_COLUMNS if c in df.columns]]
    df["content"] = df["content"].astype(str).map(_clean_text)
    df["username"] = df["username"].astype(str).str.lower()
    df["hashtags"] = df["hashtags"].apply(lambda xs: [str(x).lower() for x in (xs or [])])
    df["mentions"] = df["mentions"].apply(lambda xs: [str(x).lower() for x in (xs or [])])
    # drop empties
    df = df[df["content"].str.len() > 0]
    df = df.drop_duplicates(subset=["tweet_id","content"])
    LOGGER.info(f"Normalized rows: {len(df)}")
    return df
