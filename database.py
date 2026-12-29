from datetime import datetime, timezone
from supabase import create_client
import config

def get_db():
    return create_client(config.SUPABASE_URL, config.SUPABASE_KEY)

def get_today_signal_count():
    db = get_db()
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    res = db.table("signals").select("id").gte("created_at", f"{today}T00:00:00Z").execute()
    return len(res.data)

def save_signal(sig):
    db = get_db()
    db.table("signals").insert({
        "direction": sig["decision"],
        "entry_price": sig["entry"],
        "sl_price": sig["sl"],
        "tp1_price": sig["tp1"],
        "tp2_price": sig["tp2"],
        "sl_pips": sig["sl_pips"],
        "confidence": sig["confidence"],
        "reason": sig["reason"],
        "status": "ACTIVE"
    }).execute()

def update_active_trades(current_high, current_low):
    db = get_db()
    active = db.table("signals").select("*").eq("status", "ACTIVE").execute().data
    updated_msgs = []
    
    for t in active:
        new_status = None
        if t["direction"] == "BUY":
            if current_low <= float(t["sl_price"]): new_status = "LOSS"
            elif current_high >= float(t["tp2_price"]): new_status = "WIN_TP2"
            elif current_high >= float(t["tp1_price"]): new_status = "WIN_TP1"
        else:
            if current_high >= float(t["sl_price"]): new_status = "LOSS"
            elif current_low <= float(t["tp2_price"]): new_status = "WIN_TP2"
            elif current_low <= float(t["tp1_price"]): new_status = "WIN_TP1"
            
        if new_status:
            db.table("signals").update({"status": new_status}).eq("id", t["id"]).execute()
            updated_msgs.append(f"Trade #{t['id']} ({t['direction']}) -> {new_status}")
    return updated_msgs
