import os
from datetime import datetime
import pytz
from supabase import create_client

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def get_today_signal_count():
    sl_tz = pytz.timezone("Asia/Colombo")
    today_start = datetime.now(sl_tz).strftime("%Y-%m-%dT00:00:00")
    res = supabase.table("signals").select("id").gte("created_at", today_start).execute()
    return len(res.data) if res.data else 0

def save_signal(sig):
    sl_pips = sig.get("sl_pips", round(abs(float(sig["entry"]) - float(sig["sl"])) * 10))
    row = {
        "direction": sig["decision"],
        "entry_price": float(sig["entry"]),
        "sl_price": float(sig["sl"]),
        "tp1_price": float(sig["tp1"]),
        "tp2_price": float(sig["tp2"]),
        "sl_pips": int(sl_pips),
        "confidence": int(sig.get("confidence", 0)),
        "reason": sig.get("reason", ""),
        "status": "ACTIVE"
    }
    supabase.table("signals").insert(row).execute()

def update_active_trades(high_price, low_price):
    updates = []
    res = supabase.table("signals").select("*").in_("status", ["ACTIVE", "WIN_TP1", "TP1 WIN"]).execute()
    trades = res.data or []

    for t in trades:
        tid = t["id"]
        status = str(t.get("status", "ACTIVE")).upper()
        dec = str(t.get("direction") or t.get("decision") or t.get("signal_type") or "").upper()
        is_buy = "BUY" in dec

        tp1 = float(t.get("tp1_price") or t.get("tp1") or 0)
        tp2 = float(t.get("tp2_price") or t.get("tp2") or 0)
        sl = float(t.get("sl_price") or t.get("sl") or 0)

        new_status = None
        msg = None

        if is_buy:
            if tp2 and high_price >= tp2:
                new_status = "WIN_TP2"
                msg = f"🚀 *2TP WIN!* ({dec}) — TP2 (`{tp2}`) Hit! (+200 Pips)"
            elif status == "ACTIVE" and tp1 and high_price >= tp1:
                new_status = "WIN_TP1"
                msg = f"✅ *1TP WIN!* ({dec}) — TP1 (`{tp1}`) Hit! (+120 Pips) | Watching TP2..."
            elif status == "ACTIVE" and sl and low_price <= sl:
                new_status = "LOSS"
                msg = f"❌ *SL HIT (LOSS)* ({dec}) — SL (`{sl}`)"
        else:
            if tp2 and low_price <= tp2:
                new_status = "WIN_TP2"
                msg = f"🚀 *2TP WIN!* ({dec}) — TP2 (`{tp2}`) Hit! (+200 Pips)"
            elif status == "ACTIVE" and tp1 and low_price <= tp1:
                new_status = "WIN_TP1"
                msg = f"✅ *1TP WIN!* ({dec}) — TP1 (`{tp1}`) Hit! (+120 Pips) | Watching TP2..."
            elif status == "ACTIVE" and sl and high_price >= sl:
                new_status = "LOSS"
                msg = f"❌ *SL HIT (LOSS)* ({dec}) — SL (`{sl}`)"

        if new_status and new_status != status:
            supabase.table("signals").update({"status": new_status}).eq("id", tid).execute()
            updates.append(msg)

    return updates
