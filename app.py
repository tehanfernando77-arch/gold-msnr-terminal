import streamlit as st
import pandas as pd
from supabase import create_client

st.set_page_config(page_title="GOLD MSNR AI TERMINAL", page_icon="🏆", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #0b0e11; color: #f0f0f0; }
.title-gold { color: #f5c518; font-weight: 800; font-size: 2rem; }
.card { background: #161a1e; border: 1px solid #2b3139; border-radius: 10px; padding: 16px; margin-bottom: 12px; }
.limit-card { background: #1c1a14; border: 1px solid #f5c518; border-radius: 10px; padding: 16px; margin-bottom: 12px; }
.buy-badge { color: #0ecb81; font-weight: bold; font-size: 1.1rem; }
.sell-badge { color: #f6465d; font-weight: bold; font-size: 1.1rem; }
.limit-tag { background: #f5c518; color: #000; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 0.8rem; }
.win-badge { background: #0ecb81; color: #000; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 0.8rem; }
.win2-badge { background: #f5c518; color: #000; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 0.8rem; }
.loss-badge { background: #f6465d; color: #fff; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 0.8rem; }
.active-badge { background: #2b3139; color: #f0f0f0; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 0.8rem; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="title-gold">🏆 XAU/USD INSTITUTIONAL MSNR AI TERMINAL</div>', unsafe_allow_html=True)
st.caption("5M • 15M • 1H • 4H • 1D | SL: 10–100 Pips | TP1: 120 Pips • TP2: 200 Pips")

if st.button("🔄 Refresh Signals"):
    st.rerun()

url = st.secrets["SUPABASE_URL"]
key = st.secrets["SUPABASE_KEY"]
supabase = create_client(url, key)

res = supabase.table("signals").select("*").order("id", desc=True).limit(100).execute()
signals = res.data or []

def get_dec(s):
    val = s.get("decision") or s.get("direction") or s.get("signal_type") or s.get("type") or s.get("action") or ""
    return str(val).upper().strip()

def get_val(s, keys):
    for k in keys:
        if s.get(k) is not None and s.get(k) != "":
            return s.get(k)
    return "-"

def is_win(status):
    st_up = str(status or "").upper()
    return "WIN" in st_up or "TP1" in st_up or "TP2" in st_up

def is_loss(status):
    st_up = str(status or "").upper()
    return "LOSS" in st_up or "SL" in st_up

def get_status_html(status):
    st_up = str(status or "ACTIVE").upper()
    if "TP2" in st_up:
        return '<span class="win2-badge">🚀 2TP WIN</span>'
    elif is_win(st_up):
        return '<span class="win-badge">✅ 1TP WIN</span>'
    elif is_loss(st_up):
        return '<span class="loss-badge">❌ LOSS</span>'
    return '<span class="active-badge">⏳ ACTIVE</span>'

# Scoreboard ගණනය කිරීම
total_trades = len(signals)
wins = sum(1 for s in signals if is_win(s.get("status")))
losses = sum(1 for s in signals if is_loss(s.get("status")))
closed = wins + losses
win_rate = round((wins / closed) * 100, 1) if closed > 0 else 0.0

c1, c2, c3, c4 = st.columns(4)
c1.metric("📊 Total Signals", total_trades)
c2.metric("✅ Wins (1TP + 2TP)", wins)
c3.metric("❌ Losses", losses)
c4.metric("🎯 Win Rate", f"{win_rate}%")

st.markdown("---")

market_sigs = [s for s in signals if get_dec(s) in ["BUY", "SELL"]]
limit_sigs = [s for s in signals if "LIMIT" in get_dec(s)]
history_sigs = [s for s in signals if is_win(s.get("status")) or is_loss(s.get("status"))]

tab1, tab2, tab3 = st.tabs([
    f"⚡ Market Signals ({len(market_sigs)})",
    f"⏳ Limit Signals ({len(limit_sigs)})",
    f"📜 Trade History ({len(history_sigs)})"
])

def render_cards(sig_list, is_limit, empty_msg):
    if not sig_list:
        st.info(empty_msg)
        return
    for s in sig_list:
        dec = get_dec(s)
        badge_cls = "buy-badge" if "BUY" in dec else "sell-badge"
        card_cls = "limit-card" if is_limit else "card"
        tag_html = '<span class="limit-tag">PENDING LIMIT</span> &nbsp;' if is_limit else ''
        status_html = get_status_html(s.get("status", "ACTIVE"))
        conf = get_val(s, ["confidence"])
        entry = get_val(s, ["entry", "entry_price"])
        sl = get_val(s, ["sl", "sl_price", "stop_loss"])
        tp1 = get_val(s, ["tp1", "tp1_price", "take_profit_1"])
        tp2 = get_val(s, ["tp2", "tp2_price", "take_profit_2"])
        reason = get_val(s, ["reason", "analysis"])

        st.markdown(f"""
        <div class="{card_cls}">
            {tag_html}<span class="{badge_cls}">{dec}</span> &nbsp;|&nbsp;
            {status_html} &nbsp;|&nbsp;
            <b>Confidence:</b> {conf}/10<br><br>
            <b>Entry:</b> {entry} &nbsp;&nbsp;|&nbsp;&nbsp;
            <b>SL:</b> {sl} &nbsp;&nbsp;|&nbsp;&nbsp;
            <b>TP1:</b> {tp1} (120p) &nbsp;&nbsp;|&nbsp;&nbsp;
            <b>TP2:</b> {tp2} (200p)<br><br>
            <small><b>Reason:</b> {reason}</small>
        </div>
        """, unsafe_allow_html=True)

with tab1:
    render_cards(market_sigs, False, "⏳ තාම Market Signals හැදිලා නෑ.")

with tab2:
    render_cards(limit_sigs, True, "⏳ තාම Limit Signals හැදිලා නෑ.")

with tab3:
    if not history_sigs:
        st.info("📜 තාම Closed Trades (Win/Loss) නෑ.")
    else:
        rows = []
        for s in history_sigs:
            st_up = str(s.get("status", "")).upper()
            res_label = "🚀 2TP WIN" if "TP2" in st_up else ("✅ 1TP WIN" if is_win(st_up) else "❌ LOSS")
            rows.append({
                "Type": get_dec(s),
                "Result": res_label,
                "Entry": get_val(s, ["entry", "entry_price"]),
                "SL": get_val(s, ["sl", "sl_price", "stop_loss"]),
                "TP1": get_val(s, ["tp1", "tp1_price", "take_profit_1"]),
                "TP2": get_val(s, ["tp2", "tp2_price", "take_profit_2"]),
                "Conf": f"{get_val(s, ['confidence'])}/10"
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
