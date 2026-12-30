import os
import json
import re
import google.generativeai as genai

genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-3.5-flash-lite")

def evaluate_gold_setup(mtf_data, mtf_metrics, time_info):
    last_m5 = mtf_data["M5"].iloc[-1]
    current_price = float(last_m5["Close"])

    prompt = f"""
You are an elite Institutional XAU/USD (Gold) Trader specializing in MSNR (Malaysian Support & Resistance), LIT (Liquidity & Inducement), CRT (Candle Range Theory), and Quarterly Theory.

CURRENT MARKET DATA (XAU/USD):
- Current Price: {current_price}
- Time & Quarter Info: {json.dumps(time_info)}
- MTF Technical Metrics (1D, H4, H1, M15, M5): {json.dumps(mtf_metrics)}

TRADING RULES (STRICT):
1. Multi-Timeframe Analysis: Use 1D and H4 for overall bias/key MSNR zones, H1 and M15 for structure/liquidity sweeps, and M5 for sniper entry timing.
2. Confluence Rule: Require at least 3 strong confluences aligning (e.g., Fresh MSNR A/V Level + Liquidity Sweep/Inducement + MTF Trend/CRT/Quarterly bias).
3. Order Type:
   - Use "BUY" or "SELL" if price is ALREADY at the MSNR entry zone right now (Market Execution).
   - Use "BUY LIMIT" or "SELL LIMIT" if price is approaching a fresh MSNR/Order Block zone and waiting for a pullback (set "entry" to that exact limit price).
4. Stop Loss (SL): MUST be strictly between 10 and 100 pips ($1.00 to $10.00 distance from entry). If a logical structural SL cannot fit within $1.00 - $10.00, output WAIT.
5. Take Profit (TP):
   - TP1 MUST be approximately 120 pips ($12.00) from entry.
   - TP2 MUST be approximately 200 pips ($20.00) from entry.
6. Confidence: Only output a trade signal if confidence is 7/10 or higher. Otherwise output WAIT.

OUTPUT FORMAT:
Return ONLY a valid single-line JSON object with NO markdown formatting, NO code blocks, and NO newlines inside string values:
{{
  "decision": "BUY" | "SELL" | "BUY LIMIT" | "SELL LIMIT" | "WAIT",
  "entry": {current_price},
  "sl": 0.0,
  "tp1": 0.0,
  "tp2": 0.0,
  "confidence": 0,
  "confluences": "Short list of the 3+ confluences across TFs",
  "reason": "Brief 1-sentence explanation"
}}
"""

    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()

        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            return {"decision": "WAIT", "reason": "No JSON returned"}

        clean_json = match.group(0).replace("\n", " ").replace("\r", " ")
        data = json.loads(clean_json, strict=False)

        if data.get("decision") in ["BUY", "SELL", "BUY LIMIT", "SELL LIMIT"]:
            entry = round(float(data.get("entry", current_price)), 2)
            sl = round(float(data.get("sl", 0)), 2)
            conf = int(data.get("confidence", 0))
            sl_dist = abs(entry - sl)

            # Safety Validation: Confidence >= 7 සහ SL 10-100 pips ($1 - $10) අතරද බලනවා
            if conf < 7 or not (1.0 <= sl_dist <= 10.0):
                data["decision"] = "WAIT"
                data["reason"] = f"Filtered out (Conf: {conf}, SL dist: ${sl_dist:.2f})"
            else:
                # TP1 (120 pips / $12), TP2 (200 pips / $20) සහ sl_pips හරියටම සෙට් කරනවා
                is_buy = "BUY" in data["decision"]
                data["entry"] = entry
                data["sl"] = sl
                data["sl_pips"] = round(sl_dist * 10)
                data["tp1"] = round(entry + 12.0, 2) if is_buy else round(entry - 12.0, 2)
                data["tp2"] = round(entry + 20.0, 2) if is_buy else round(entry - 20.0, 2)

        return data

    except Exception as e:
        print(f"AI Parse/Eval Error: {e}")
        return {"decision": "WAIT", "reason": str(e)}
