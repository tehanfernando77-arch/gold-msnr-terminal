import os
import requests
import pandas as pd

API_KEY = os.environ.get("TWELVE_DATA_API_KEY")

def fetch_timeframe(interval, outputsize=60):
    url = f"https://api.twelvedata.com/time_series?symbol=XAU/USD&interval={interval}&outputsize={outputsize}&apikey={API_KEY}"
    res = requests.get(url, timeout=15).json()
    if "values" not in res:
        raise ValueError(f"Twelve Data Error ({interval}): {res.get('message', res)}")
    df = pd.DataFrame(res["values"])
    df = df.iloc[::-1].reset_index(drop=True)
    for col in ["open", "high", "low", "close"]:
        df[col] = df[col].astype(float)
    df.rename(columns={"open": "Open", "high": "High", "low": "Low", "close": "Close"}, inplace=True)
    return df

def get_mtf_gold_data():
    return {
        "1D": fetch_timeframe("1day", 40),
        "H4": fetch_timeframe("4h", 50),
        "H1": fetch_timeframe("1h", 50),
        "M15": fetch_timeframe("15min", 60),
        "M5": fetch_timeframe("5min", 60),
    }
