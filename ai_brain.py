import os
import json
import re
import google.generativeai as genai
import config

genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-3.5-flash-lite")

def evaluate_gold_setup(mtf_data, mtf_metrics, time_info):
    last_m15 = mtf_data["M15"].iloc[-1]
    current_price = float(last_m15["Close"])

    prompt = f"""
You are an elite Institutional XAU/USD (Gold) Trader specializing in MSNR (Malaysian Support & Resistance), LIT (Liquidity & Inducement), CRT (Candle Range Theory), and Quarterly Theory.

CURRENT MARKET DATA (XAU/USD):
- Current Price: {current_price}
- Time & Quarter Info: {json.dumps(time_info)}
- MTF Technical Metrics (H4, H1, M15): {json.dumps(mtf_metrics)}

TRADING RULES (STRICT):
1. Confluence Rule: Look for at least 3 strong confluences aligning (e.g., Fresh MSNR A/V Level + Liquidity Sweep/Inducement + MTF Trend/CRT/Quarterly bias). You do NOT need all 4 to be 100% perfect if 3 strong confluences clearly support a high-probability trade.
2. Stop Loss (SL): MUST be strictly between 60 and 100 pips ($6.00 to $10.00 distance from entry). If a logical structural SL cannot fit within $6.00 - $10.00, output WAIT.
3. Take Profit (TP): TP1 at 1:2 RR, TP2 at 1:3 RR.
4. Confidence: Only output BUY or SELL if confidence is 7/10 or higher. Otherwise output WAIT.

OUTPUT FORMAT:
Return ONLY a valid single-line JSON object with NO markdown formatting, NO code blocks, and NO newlines inside string values:
{{
  "decision": "BUY" | "SELL" | "WAIT",
  "entry": {current_price},
  "sl": 0.0,
  "tp1": 0.0,
  "tp2": 0.0,
  "confidence": 0,
  "confluences": "Short list of the 3+ confluences",
  "reason": "Brief 1-sentence explanation"
}}
"""

    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()

        # JSON කොටස විතරක් ආරක්ෂිතව වෙන් කරගන්නවා
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            return {"decision": "WAIT", "reason": "No JSON returned"}

        clean_json = match.group(0).replace("\n", " ").replace("\r", " ")
        data = json.loads(clean_json, strict=False)

        # Safety Validation: Confidence >= 7 සහ SL 60-100 pips ($6 - $10) අතරද බලනවා
        if data.get("decision") in ["BUY", "SELL"]:
            entry = float(data.get("entry", current_price))
            sl = float(data.get("sl", 0))
            conf = int(data.get("confidence", 0))
            sl_dist = abs(entry - sl)

            if conf < 7 or not (6.0 <= sl_dist <= 10.0):
                data["decision"] = "WAIT"
                data["reason"] = f"Filtered out (Conf: {conf}, SL dist: ${sl_dist:.2f})"

        return data

    except Exception as e:
        print(f"AI Parse/Eval Error: {e}")
        return {"decision": "WAIT", "reason": str(e)}
