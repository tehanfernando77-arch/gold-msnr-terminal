import os
import streamlit as st
import pandas as pd
from supabase import create_client

st.set_page_config(page_title="GOLD MSNR AI TERMINAL", page_icon="🏆", layout="wide")

# Custom Dark-Gold Institutional UI CSS
st.markdown("""
<style>
    .stApp { background-color: #0b0e14; color: #f0f2f6; }
    .signal-card { background: #151922; border-left: 5px solid #d4af37; padding: 20px; border-radius: 10px; margin-bottom: 15px; }
    .gold-text { color: #d4af37; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

st.markdown("<h1>🏆 <span class='gold-text'>XAU/USD</span> INSTITUTIONAL MSNR AI TERMINAL</h1>", unsafe_allow_html=True)
st.caption("Auto-MTF (H4 + H1 + M15) • MSNR + LIT + CRT + Quarterly Theory • Strict 60-100 Pips SL")

# Connect to Supabase using Streamlit Secrets
db = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])
data = db.table("signals").select("*").order("created_at", desc=True).limit(50).execute().data

if not data:
    st.info("⏳ තාම Signals හැදිලා නෑ. Killzone එකේදී A+ Gold setup එකක් ආපු ගමන් මෙතනයි උඹේ Telegram එකෙයි auto වැටෙනවා!")
else:
    df = pd.DataFrame(data)
    wins = len(df[df["status"].isin(["WIN_TP1", "WIN_TP2"])])
    losses = len(df[df["status"] == "LOSS"])
    active = len(df[df["status"] == "ACTIVE"])
    win_rate = round((wins / (wins + losses)) * 100, 1) if (wins + losses) > 0 else 0.0

    # Performance Metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Win Rate", f"{win_rate}%")
    c2.metric("Total Wins ✅", wins)
    c3.metric("Total Losses ❌", losses)
    c4.metric("Active Trades 🔥", active)

    st.markdown("---")
    st.subheader("🎯 Latest Direct Signal")
    latest = df.iloc[0]
    color = "#00e676" if latest["direction"] == "BUY" else "#ff5252"
    
    st.markdown(f"""
    <div class="signal-card">
        <h2 style="color:{color}; margin:0;">{latest['direction']} XAU/USD @ {latest['entry_price']}   |   Status: {latest['status']}</h2>
        <p style="font-size:18px; margin-top:10px;">
            🛑 <b>SL:</b> {latest['sl_price']} ({latest['sl_pips']} pips)   
            ✅ <b>TP1 (1:2):</b> {latest['tp1_price']}   
            🔥 <b>TP2 (1:3):</b> {latest['tp2_price']}   
            🤖 <b>AI Score:</b> {latest['confidence']}/10
        </p>
        <p style="color:#a0aec0;">📝 {latest['reason']}</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📜 Signal History & Auto Win/Loss Log")
    st.dataframe(df[["created_at", "direction", "entry_price", "sl_price", "tp1_price", "tp2_price", "sl_pips", "confidence", "status"]], use_container_width=True, hide_index=True)
