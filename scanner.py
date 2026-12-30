from datetime import datetime
import pytz
import config
from data_feed import get_mtf_gold_data
from msnr_engine import get_time_and_quarter, analyze_timeframe
from ai_brain import evaluate_gold_setup
from database import get_today_signal_count, save_signal, update_active_trades
from notifier import alert_new_signal, send_telegram

def run_auto_scan():
    # ශ්‍රී ලංකා වේලාවෙන් උදේ 6.00 සිට රෑ 10.00 දක්වා පමණක් run වෙන්න
    sl_now = datetime.now(pytz.timezone("Asia/Colombo"))
    if not (6 <= sl_now.hour < 22):
        print(f"Outside active hours (SL Time: {sl_now.strftime('%I:%M %p')}). Skipping.")
        return

    mtf_data = get_mtf_gold_data()
    last_m5 = mtf_data["M5"].iloc[-1]

    # 1. Active trades වල Win/Loss auto update කරනවා
    updates = update_active_trades(float(last_m5["High"]), float(last_m5["Low"]))
    for u in updates:
        send_telegram(f"📊 *TRADE UPDATE:* {u}")

    # 2. Daily Signal Limit check කරනවා
    if get_today_signal_count() >= config.MAX_DAILY_SIGNALS:
        print("Daily max signals reached.")
        return

    # 3. 5-Timeframe Auto-MTF Analysis (1D, H4, H1, M15, M5)
    time_info = get_time_and_quarter()
    mtf_metrics = {tf: analyze_timeframe(df) for tf, df in mtf_data.items()}
    sig = evaluate_gold_setup(mtf_data, mtf_metrics, time_info)

    if sig["decision"] in ["BUY", "SELL", "BUY LIMIT", "SELL LIMIT"]:
        save_signal(sig)
        alert_new_signal(sig)
        print(f"New Signal Generated: {sig['decision']} @ {sig['entry']}")
    else:
        print(f"No A+ Setup found. Reason: {sig.get('reason', 'Waiting...')}")

if __name__ == "__main__":
    run_auto_scan()

  
