import json
import google.generativeai as genai
import config

def evaluate_gold_setup(mtf_data, mtf_metrics, time_info):
    genai.configure(api_key=config.GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-3.5-flash-lite")
    
    m15_candles = mtf_data["M15"][["Time", "Open", "High", "Low", "Close"]].tail(20).to_string(index=False)
    curr_price = mtf_metrics["M15"]["price"]

    prompt = f"""
    You are an elite institutional Gold (XAU/USD) trader strictly trained in:
    1. Malaysian Support & Resistance (MSNR - Fresh A/V close levels, H4 Storyline, Roadblocks)
    2. Advanced Liquidity & Inducement (LIT Concept)
    3. Advanced CRT (Candle Range Theory)
    4. Quarterly Theory & Time & Price Killzones

    CURRENT MARKET CONTEXT:
    - Pair: XAU/USD | Live Price: {curr_price}
    - NY Time: {time_info['ny_time']} | Quarter: {time_info['quarter']} | Killzone: {time_info['kz_name']}
    - H4 (Storyline): Trend={mtf_metrics['H4']['trend']}, Fresh A={mtf_metrics['H4']['msnr_a']}, Fresh V={mtf_metrics['H4']['msnr_v']}
    - H1 (Bias & CRT): Trend={mtf_metrics['H1']['trend']}, Fresh A={mtf_metrics['H1']['msnr_a']}, Fresh V={mtf_metrics['H1']['msnr_v']}, CRT={mtf_metrics['H1']['crt_manip']}
    - M15 (Trigger): Trend={mtf_metrics['M15']['trend']}, LIT={mtf_metrics['M15']['lit_sweep']}, CRT={mtf_metrics['M15']['crt_manip']}, Recent High={mtf_metrics['M15']['recent_high']}, Recent Low={mtf_metrics['M15']['recent_low']}

    Last 20 M15 Candles:
    {m15_candles}

    STRICT RULES:
    - Only output BUY or SELL if there is a HIGH-PROBABILITY A+ confluence across H4/H1/M15. Otherwise output WAIT.
    - For Gold, 10 pips = $1.00. Stop Loss MUST be between $6.00 (60 pips) and $10.00 (100 pips) from Entry.
    - Respond ONLY in valid JSON format with NO markdown formatting:
    {{
        "decision": "BUY" or "SELL" or "WAIT",
        "entry": {curr_price},
        "sl": 0.0,
        "confidence": 1 to 10,
        "reason": "Short 2-line institutional explanation"
    }}
    """
    
    response = model.generate_content(prompt)
    raw = response.text.strip().replace("```json", "").replace("```", "").strip()
    data = json.loads(raw, strict=False)
    
    if data["decision"] in ["BUY", "SELL"]:
        entry = float(data["entry"])
        sl = float(data["sl"])
        risk = abs(entry - sl)
        sl_pips = round(risk * 10, 1) # $1.00 = 10 pips on Gold
        
        # Strict 60-100 Pips SL Enforcement
        if sl_pips < config.MIN_SL_PIPS or sl_pips > config.MAX_SL_PIPS or int(data["confidence"]) < config.MIN_AI_CONFIDENCE:
            data["decision"] = "WAIT"
            return data
            
        if data["decision"] == "BUY":
            data["tp1"] = round(entry + (risk * config.TP1_RR), 2)
            data["tp2"] = round(entry + (risk * config.TP2_RR), 2)
        else:
            data["tp1"] = round(entry - (risk * config.TP1_RR), 2)
            data["tp2"] = round(entry - (risk * config.TP2_RR), 2)
        data["sl_pips"] = sl_pips
        
    return data
