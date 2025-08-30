from __future__ import annotations
import pandas as pd
from pathlib import Path
from .utils import ensure_dir, get_logger

LOGGER = get_logger("storage")

def save_parquet(df: pd.DataFrame, path: str = "data/tweets.parquet") -> str:
    ensure_dir(Path(path).parent)
    df.to_parquet(path, engine="pyarrow", index=False)
    LOGGER.info(f"Saved parquet -> {path} ({len(df)} rows)")
    return path
