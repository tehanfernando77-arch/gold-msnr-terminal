import requests
import pandas as pd
import config

def get_gold_candles(interval, count=60):
    url = f"https://api.twelvedata.com/time_series?symbol={config.SYMBOL}&interval={interval}&outputsize={count}&apikey={config.TWELVE_DATA_API_KEY}"
    res = requests.get(url, timeout=15).json()
    if "values" not in res:
        raise ValueError(f"Twelve Data Error ({interval}): {res.get('message', 'Unknown')}")
    df = pd.DataFrame(res["values"]).iloc[::-1].reset_index(drop=True)
    for col in ["open", "high", "low", "close"]:
        df[col] = df[col].astype(float)
    df.rename(columns={"datetime": "Time", "open": "Open", "high": "High", "low": "Low", "close": "Close"}, inplace=True)
    return df

def get_mtf_gold_data():
    # Auto Multi-Timeframe: H4 (Storyline), H1 (Bias/CRT), M15 (Entry Trigger)
    return {
        "H4": get_gold_candles("4h", 50),
        "H1": get_gold_candles("1h", 50),
        "M15": get_gold_candles("15min", 60)
    }
