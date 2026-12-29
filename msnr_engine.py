import pytz
from datetime import datetime
import pandas as pd

def get_time_and_quarter():
    ny_now = datetime.now(pytz.timezone("America/New_York"))
    h = ny_now.hour
    if 18 <= h < 24: q, opt_q = "Q1 - Accumulation (Asian)", False
    elif 0 <= h < 6: q, opt_q = "Q2 - Manipulation (London)", True
    elif 6 <= h < 12: q, opt_q = "Q3 - Distribution (NY AM)", True
    else: q, opt_q = "Q4 - Reversal/Cont (NY PM)", False

    in_kz = (2 <= h < 5) or (7 <= h < 10) or (13 <= h < 15)
    kz_name = "London KZ" if (2 <= h < 5) else ("NY AM KZ" if (7 <= h < 10) else ("NY PM KZ" if (13 <= h < 15) else "Outside KZ"))
    return {"ny_time": ny_now.strftime("%I:%M %p"), "quarter": q, "opt_q": opt_q, "in_kz": in_kz, "kz_name": kz_name}

def analyze_timeframe(df):
    close, high, low = df["Close"], df["High"], df["Low"]
    ema50 = close.ewm(span=50, adjust=False).mean().iloc[-1]
    trend = "BULLISH" if close.iloc[-1] > ema50 else "BEARISH"
    
    # Fresh MSNR A (Resistance) & V (Support) from Close prices
    msnr_a = close.iloc[-30:-2].max()
    msnr_v = close.iloc[-30:-2].min()
    
    # LIT Inducement Sweep (Last 6 candles swing)
    last, prev = df.iloc[-1], df.iloc[-2]
    idm_high = high.iloc[-8:-1].max()
    idm_low = low.iloc[-8:-1].min()
    lit_bear = bool(last["High"] > idm_high and last["Close"] < idm_high)
    lit_bull = bool(last["Low"] < idm_low and last["Close"] > idm_low)
    
    # CRT Manipulation (Previous candle high/low sweep & close inside)
    crt_bear = bool(last["High"] > prev["High"] and last["Close"] < prev["High"])
    crt_bull = bool(last["Low"] < prev["Low"] and last["Close"] > prev["Low"])
    
    return {
        "price": round(float(last["Close"]), 2),
        "trend": trend,
        "msnr_a": round(float(msnr_a), 2),
        "msnr_v": round(float(msnr_v), 2),
        "lit_sweep": "BEAR_SWEEP" if lit_bear else ("BULL_SWEEP" if lit_bull else "NONE"),
        "crt_manip": "BEAR_CRT" if crt_bear else ("BULL_CRT" if crt_bull else "NONE"),
        "recent_high": round(float(high.iloc[-5:].max()), 2),
        "recent_low": round(float(low.iloc[-5:].min()), 2)
    }
