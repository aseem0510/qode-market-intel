from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
import matplotlib.pyplot as plt
from pathlib import Path
from .utils import ensure_dir, get_logger, timeit

LOGGER = get_logger("analysis")

def _engagement_weights(df: pd.DataFrame) -> np.ndarray:
    # Use log1p to reduce heavy-tail; tune weights if desired
    w = 1.0 + 0.6*np.log1p(df["retweets"].fillna(0)) \
            + 0.3*np.log1p(df["likes"].fillna(0)) \
            + 0.4*np.log1p((df["replies"].fillna(0) + df["quotes"].fillna(0)))
    return w.astype(float).values

@timeit
def text_to_signals(df: pd.DataFrame, max_features: int = 20000, min_df: int = 3):
    # Memory guard: sample when extremely large (keeps distribution similar)
    if len(df) > 100_000:
        df = df.sample(100_000, random_state=42)
        LOGGER.info("Sampled 100k rows for memory efficiency.")

    corpus = df["content"].astype(str).tolist()
    vec = TfidfVectorizer(
        max_features=max_features,
        min_df=min_df,
        ngram_range=(1,2),
        strip_accents="unicode",
        lowercase=True,
    )
    X = vec.fit_transform(corpus)  # csr_matrix
    weights = _engagement_weights(df)
    # weighted feature importance: sum_i w_i * tfidf_i
    weighted = X.multiply(weights[:, None])
    scores = np.asarray(weighted.sum(axis=0)).ravel()
    vocab = np.array(vec.get_feature_names_out())
    signals = pd.DataFrame({"term": vocab, "score": scores})
    signals = signals.sort_values("score", ascending=False).reset_index(drop=True)
    return signals

def _bootstrap_ci(values: np.ndarray, n_boot: int = 80, alpha: float = 0.05):
    if len(values) == 0:
        return (np.nan, np.nan)
    means = []
    n = len(values)
    rng = np.random.default_rng(42)
    for _ in range(n_boot):
        samp = rng.choice(values, size=n, replace=True)
        means.append(samp.mean())
    lo, hi = np.quantile(means, [alpha/2, 1-alpha/2])
    return (float(lo), float(hi))

@timeit
def attach_confidence(df_signals: pd.DataFrame, df_raw: pd.DataFrame, top_n: int = 50):
    # crude CI: for each top term, collect per-tweet contributions and bootstrap mean
    top = df_signals.head(top_n).copy()
    # Recompute contributions only for top terms to save memory
    from sklearn.feature_extraction.text import TfidfVectorizer
    vec = TfidfVectorizer(vocabulary=top["term"].tolist(), lowercase=True, ngram_range=(1,2))
    X_small = vec.fit_transform(df_raw["content"].astype(str))
    w = _engagement_weights(df_raw)
    contrib = X_small.multiply(w[:, None])  # csr
    means = np.asarray(contrib.mean(axis=0)).ravel()
    cis = [ _bootstrap_ci(contrib.getcol(i).toarray().ravel()) for i in range(contrib.shape[1]) ]
    top["mean"] = means
    top["ci_lo"] = [c[0] for c in cis]
    top["ci_hi"] = [c[1] for c in cis]
    return top

def plot_top(df_signals_ci: pd.DataFrame, out_path: str = "data/signals.png", top_k: int = 20):
    ensure_dir(Path(out_path).parent)
    sub = df_signals_ci.head(top_k)
    plt.figure(figsize=(12,6))
    plt.bar(sub["term"], sub["mean"])
    plt.xticks(rotation=45, ha="right")
    plt.title("Top text-derived signals (weighted TF-IDF) — last 24h")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
