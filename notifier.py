import os
import requests

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

def send_telegram(message):
    if not BOT_TOKEN or not CHAT_ID:
        print("Telegram credentials missing.")
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    requests.post(url, json=payload, timeout=10)

def alert_new_signal(sig):
    dec = sig.get("decision", "")
    is_limit = "LIMIT" in dec
    sl_pips = round(abs(float(sig["entry"]) - float(sig["sl"])) * 10)

    if is_limit:
        header = f"⏳ *LIMIT SIGNAL ALERT: {dec}* ⏳\n_(Pending Order - Price එනකන් ඉන්න)_"
    else:
        icon = "🟢" if "BUY" in dec else "🔴"
        header = f"{icon} *MARKET SIGNAL: {dec}* {icon}\n_(Instant Execution)_"

    msg = (
        f"{header}\n\n"
        f"🏆 *Pair:* XAU/USD (Gold)\n"
        f"🎯 *Entry:* `{sig['entry']}`\n"
        f"🛑 *SL:* `{sig['sl']}` ({sl_pips} Pips)\n"
        f"✅ *TP1:* `{sig['tp1']}` (120 Pips)\n"
        f"🚀 *TP2:* `{sig['tp2']}` (200 Pips)\n\n"
        f"📊 *Confidence:* {sig.get('confidence', '-')}/10\n"
        f"🧩 *Confluences:* {sig.get('confluences', '-')}\n"
        f"📝 *Note:* {sig.get('reason', '-')}"
    )
    send_telegram(msg)
