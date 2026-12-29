import os

# API Keys (GitHub Secrets හෝ Streamlit Secrets වලින් auto ගන්නවා)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TWELVE_DATA_API_KEY = os.getenv("TWELVE_DATA_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Gold (XAU/USD) Strict Trading Rules
SYMBOL = "XAU/USD"
MIN_SL_PIPS = 60.0    # $6.00
MAX_SL_PIPS = 100.0   # $10.00 (මීට වැඩි නම් signal reject)
TP1_RR = 2.0          # 1:2 Risk:Reward
TP2_RR = 3.0          # 1:3 Risk:Reward
MAX_DAILY_SIGNALS = 4 # දවසට උපරිම A+ signals 4යි
MIN_AI_CONFIDENCE = 8 # 10න් 8ක්වත් තියෙන්න ඕනේ
