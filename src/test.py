import pandas as pd
import os

# ✅ Ensure data folder exists
os.makedirs("../data", exist_ok=True)

dummy_tweets = pd.DataFrame({
    "id": [1, 2, 3, 4, 5],
    "date": pd.to_datetime([
        "2025-08-30 10:00:00",
        "2025-08-30 11:00:00",
        "2025-08-30 12:00:00",
        "2025-08-30 13:00:00",
        "2025-08-30 14:00:00",
    ]),
    "content": [
        "Nifty50 looking bullish today 🚀",
        "Sensex is crashing, be careful!",
        "BankNifty showing strong momentum",
        "Intraday trading opportunities in Nifty",
        "Sensex closed higher after volatile session"
    ],
    "likes": [10, 50, 20, 15, 30],
    "retweets": [2, 10, 5, 3, 7],
    "replies": [1, 4, 2, 0, 1],
    "quotes": [0, 1, 0, 0, 2]
})

# ✅ Save one level up (../data), since you are inside src/
dummy_tweets.to_parquet("../data/tweets.parquet", engine="pyarrow", index=False)

print("✅ tweets.parquet created successfully!")
