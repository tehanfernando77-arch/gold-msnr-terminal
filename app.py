import streamlit as st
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
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="title-gold">🏆 XAU/USD INSTITUTIONAL MSNR AI TERMINAL</div>', unsafe_allow_html=True)
st.caption("5M • 15M • 1H • 4H • 1D | SL: 10–100 Pips | TP1: 120 Pips • TP2: 200 Pips")

if st.button("🔄 Refresh Signals"):
    st.rerun()

url = st.secrets["SUPABASE_URL"]
key = st.secrets["SUPABASE_KEY"]
supabase = create_client(url, key)

res = supabase.table("signals").select("*").order("id", desc=True).limit(30).execute()
signals = res.data or []

def get_dec(s):
    val = s.get("decision") or s.get("direction") or s.get("signal_type") or s.get("type") or s.get("action") or ""
    return str(val).upper().strip()

market_sigs = [s for s in signals if get_dec(s) in ["BUY", "SELL"]]
limit_sigs = [s for s in signals if "LIMIT" in get_dec(s)]

tab1, tab2 = st.tabs([f"⚡ Market Signals ({len(market_sigs)})", f"⏳ Limit Signals ({len(limit_sigs)})"])

def render_cards(sig_list, is_limit, empty_msg):
    if not sig_list:
        st.info(empty_msg)
        return
    for s in sig_list:
        dec = get_dec(s)
        badge_cls = "buy-badge" if "BUY" in dec else "sell-badge"
        card_cls = "limit-card" if is_limit else "card"
        tag_html = '<span class="limit-tag">PENDING LIMIT</span> &nbsp;' if is_limit else ''
        status = s.get("status", "ACTIVE")
        conf = s.get("confidence", "-")
        entry = s.get("entry") or s.get("entry_price") or "-"
        sl = s.get("sl") or s.get("stop_loss") or "-"
        tp1 = s.get("tp1") or s.get("take_profit_1") or "-"
        tp2 = s.get("tp2") or s.get("take_profit_2") or "-"
        confluences = s.get("confluences", "-")
        reason = s.get("reason") or s.get("analysis") or "-"

        st.markdown(f"""
        <div class="{card_cls}">
            {tag_html}<span class="{badge_cls}">{dec}</span> &nbsp;|&nbsp;
            <b>Status:</b> {status} &nbsp;|&nbsp;
            <b>Confidence:</b> {conf}/10<br><br>
            <b>Entry:</b> {entry} &nbsp;&nbsp;|&nbsp;&nbsp;
            <b>SL:</b> {sl} &nbsp;&nbsp;|&nbsp;&nbsp;
            <b>TP1:</b> {tp1} (120p) &nbsp;&nbsp;|&nbsp;&nbsp;
            <b>TP2:</b> {tp2} (200p)<br><br>
            <small><b>Confluences:</b> {confluences}</small><br>
            <small><b>Reason:</b> {reason}</small>
        </div>
        """, unsafe_allow_html=True)

with tab1:
    render_cards(market_sigs, False, "⏳ තාම Market Signals හැදිලා නෑ. Setup එකක් ආපු ගමන් මෙතනයි Telegram එකෙයි auto වැටෙනවා!")

with tab2:
    render_cards(limit_sigs, True, "⏳ තාම Limit Signals හැදිලා නෑ. Fresh MSNR pullback zone එකක් set වුණ ගමන් මෙතනයි Telegram එකෙයි (LIMIT කියලා) auto වැටෙනවා!")
