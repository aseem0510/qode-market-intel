# Real-Time Market Intelligence System

This project implements a **real-time data collection and analysis pipeline** for Indian stock market discussions on Twitter/X.  
It was developed as part of the **Software Developer Assignment** for **Qode Advisors LLP**.

---

## 📌 Overview

The goal of this project is to build a **robust and scalable system** that can:

1. **Collect tweets** related to the Indian stock market from the last 24 hours (without paid APIs).
2. **Process and clean** the raw data to ensure consistency and quality.
3. **Store the data efficiently** in a columnar format (Parquet).
4. **Convert text into trading signals** using Natural Language Processing (NLP).
5. **Visualize insights** in a memory-efficient way.
6. **Handle performance & scalability** concerns (rate limits, concurrency, deduplication).

---

## 🚀 Features

- 🔍 **Data Collection**
  - Scrapes tweets with hashtags: `#nifty50`, `#sensex`, `#intraday`, `#banknifty`.
  - Extracts: username, timestamp, tweet text, hashtags, mentions, likes, retweets, replies, quotes.
  - Uses **snscrape** (no paid APIs required).
  - Concurrent scraping with `ThreadPoolExecutor`.

- 🧹 **Data Processing**
  - Cleans text (removes URLs, special characters, zero-width spaces).
  - Normalizes usernames & hashtags to lowercase.
  - Deduplicates tweets based on ID & content.
  - Handles multilingual/Unicode content.

- 💾 **Data Storage**
  - Saves tweets in **Parquet** format (`pyarrow` backend).
  - Efficient, compressed, columnar storage optimized for analytics.

- 📊 **Analysis & Insights**
  - Converts tweets to **TF-IDF vectors**.
  - Weighted scoring using engagement (likes/retweets/replies/quotes).
  - Aggregates into **composite trading signals**.
  - Calculates **confidence intervals** for top terms via bootstrapping.
  - Visualizes top signals as a bar chart (`matplotlib`).

- ⚡ **Performance Optimizations**
  - Concurrency for faster scraping.
  - Sampling for large datasets (memory efficiency).
  - Logging & error handling for robustness.
  - Designed to scale to **10x more data**.

---

## 🛠 Tech Stack

- **Python 3.9+**
- **snscrape** → Twitter scraping (no API keys)
- **pandas** + **pyarrow** → Data cleaning & storage
- **scikit-learn** → TF-IDF vectorization
- **matplotlib** → Visualization
- **concurrent.futures** → Concurrency
- **logging** → Structured logs

---

## 📦 Project Structure

```
qode-market-intel/
├─ src/
│  ├─ main.py          # Entry point
│  ├─ scraper.py       # Tweet scraping logic
│  ├─ processor.py     # Cleaning & normalization
│  ├─ storage.py       # Parquet saving
│  ├─ analysis.py      # TF-IDF, signals, plotting
│  └─ utils.py         # Logging, helpers
├─ data/               # Output data (tweets.parquet, signals.csv, signals.png)
├─ logs/               # Log files
├─ requirements.txt    # Python dependencies
├─ .gitignore          # Ignore rules
└─ README.md           # Documentation
```

---

## ⚡ Setup Instructions

### 1️⃣ Clone the repository
```bash
git clone https://github.com/aseem0510/qode-market-intel.git
cd qode-market-intel
```

### 2️⃣ Create and activate virtual environment

#### Windows (PowerShell)
```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.env\Scripts\Activate.ps1
```

#### Linux / Mac
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Install dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### ⚠️ Important Note about `snscrape`

The official PyPI release of **snscrape** is outdated and uses the deprecated
`find_module` API, which breaks on Python ≥3.12.

To fix this, we do two things:
1. Our `requirements.txt` installs `snscrape` directly from the maintained GitHub repo:
   ```
   git+https://github.com/JustAnotherArchivist/snscrape.git
   ```
2. If you still encounter errors, update the file:
   ```
   venv\Lib\site-packages\snscrape\modules\__init__.py
   ```
   Replace its contents with:

   ```python
   import pkgutil
   import importlib

   __all__ = []

   def _import_modules():
       prefixLen = len(__name__) + 1
       for _, moduleName, isPkg in pkgutil.iter_modules(__path__, prefix=f'{__name__}.'):
           assert not isPkg
           moduleNameWithoutPrefix = moduleName[prefixLen:]
           __all__.append(moduleNameWithoutPrefix)
           module = importlib.import_module(moduleName)
           globals()[moduleNameWithoutPrefix] = module

   _import_modules()
   ```

This ensures compatibility with Python 3.12+.

---

### 4️⃣ Run the system
```bash
python -m src.main --min-total 2000 --hours 24
```

**Arguments**:
- `--min-total`: Minimum number of tweets to collect (default: 2000).  
- `--hours`: Time window (last N hours, default: 24).  

---

## 📊 Outputs

After running, you’ll find:

- `data/tweets.parquet` → Cleaned tweets dataset
- `data/signals_top.csv` → Top signals with confidence intervals
- `data/signals.png` → Visualization of top signals

---

## ✅ Deliverables (per assignment PDF)

- [x] Complete codebase with documentation  
- [x] README with setup instructions & overview  
- [x] Requirements file & environment setup  
- [x] Sample output data (tweets.parquet, signals.csv)  
- [x] Analysis results (signals.png)  
- [x] Technical documentation  

---

## 🙌 Author
Developed by **Aseem Ranjan**  
(Assignment submission for Qode Advisors LLP)
