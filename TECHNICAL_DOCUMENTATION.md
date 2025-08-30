# Technical Documentation

This document explains the **system architecture, design decisions, and technical approach** for the Real-Time Market Intelligence System.

---

## 1. Data Collection

- **Tool**: `snscrape` (no paid APIs required).
- **Hashtags targeted**: `#nifty50`, `#sensex`, `#intraday`, `#banknifty`.
- **Fields extracted**: username, user_id, timestamp, tweet text, likes, retweets, replies, quotes, hashtags, mentions, language.
- **Filtering**: Last 24 hours using `since:` and `until:` parameters + timestamp filtering.
- **Concurrency**: `ThreadPoolExecutor` used to parallelize across hashtags.
- **Rate-limiting mitigation**: Added small random delays.
- **Deduplication**: Based on `tweet_id` and `content`.

---

## 2. Data Processing

- **Cleaning**:
  - Remove URLs, zero-width spaces, and excessive whitespace.
  - Strip line breaks and normalize formatting.
- **Normalization**:
  - Lowercase usernames and hashtags.
  - Ensure UTF-8 compliance for multilingual Indian languages.
- **Schema enforcement**:
  - Restricted to fixed columns for consistency.
- **Deduplication**:
  - Dropped duplicate tweet IDs and contents.

---

## 3. Data Storage

- **Chosen Format**: **Parquet** (`pyarrow` backend).
- **Reasons**:
  - Columnar format → optimized for analytics.
  - Compressed → smaller size compared to CSV/JSON.
  - Faster I/O for large datasets.

---

## 4. Analysis & Insights

- **TF-IDF Vectorization**:
  - Converts text into numerical vectors.
  - Unigrams + bigrams.
  - Vocabulary capped (`max_features=20000`) to save memory.
- **Engagement-weighted scoring**:
  - Each tweet weighted by engagement (likes, retweets, replies, quotes).
  - Formula: `score = 1 + 0.6*log(1+retweets) + 0.3*log(1+likes) + 0.4*log(1+(replies+quotes))`
- **Signal Aggregation**:
  - Aggregate TF-IDF scores weighted by engagement.
  - Top signals sorted in descending order.
- **Confidence Intervals**:
  - Bootstrapped estimates for top terms.
- **Visualization**:
  - Memory-efficient bar chart of top signals.

---

## 5. Performance & Scalability

- **Concurrency**:
  - Multi-threaded scraping → faster collection.
- **Sampling**:
  - If dataset >100k tweets → sampled to prevent memory issues.
- **Deduplication**:
  - Reduces redundant storage and computation.
- **Logging**:
  - Rotating log handler for structured debugging.
- **Scalability**:
  - Can handle 10x data by tuning workers and batching.

---

## 6. System Flow

1. **Scraper** fetches tweets → raw DataFrame.
2. **Processor** cleans, normalizes, deduplicates → cleaned DataFrame.
3. **Storage** saves to Parquet for persistence.
4. **Analysis** generates signals via TF-IDF + engagement weighting.
5. **Visualization** outputs CSV + PNG plots.

---

## 7. Limitations & Future Improvements

- **Rate limits**: Heavy scraping may be throttled, though mitigated by delays.
- **Language support**: Current TF-IDF is English-focused; can extend to multilingual embeddings.
- **Streaming support**: Could be extended with Kafka or WebSockets for real-time feeds.
- **Deployment**: Can add Docker/Kubernetes for production-ready deployments.

### Dependency Patch: snscrape

- **Issue**: The PyPI release of `snscrape` uses `find_module`, which is removed in Python 3.12+.
- **Fix**:
  1. Use the GitHub version of snscrape in `requirements.txt`:
     ```
     git+https://github.com/JustAnotherArchivist/snscrape.git
     ```
  2. If needed, patch `snscrape/modules/__init__.py` to replace `find_module` with `importlib.import_module`.

This ensures the scraper remains functional on modern Python versions.

---

## 8. Conclusion

The system is:
- **Robust**: Error-handling, logging, deduplication.
- **Efficient**: Uses columnar storage, concurrency, memory sampling.
- **Scalable**: Designed to process 10x data volume with small modifications.
- **Production-ready**: Modular structure, documented, and reproducible.
