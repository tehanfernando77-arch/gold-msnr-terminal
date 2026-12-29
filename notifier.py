import requests
import config

def send_telegram(message):
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": config.TELEGRAM_CHAT_ID, "text": message, "parse_mode": "Markdown"}, timeout=10)

def alert_new_signal(sig):
    emoji = "🚀" if sig["decision"] == "BUY" else "🔻"
    msg = (
        f"{emoji} *GOLD (XAU/USD) SNIPER {sig['decision']}*\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🎯 *Entry:* `{sig['entry']}`\n"
        f"🛑 *SL:* `{sig['sl']}` ({sig['sl_pips']} pips)\n"
        f"✅ *TP1 (1:2):* `{sig['tp1']}`\n"
        f"🔥 *TP2 (1:3):* `{sig['tp2']}`\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🤖 *AI Confidence:* {sig['confidence']}/10\n"
        f"📝 *Reason:* {sig['reason']}"
    )
    send_telegram(msg)
