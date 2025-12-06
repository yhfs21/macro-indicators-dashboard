import pandas as pd
import numpy as np

def analyze_indicator(df, indicator_id):
    """
    Analyze the indicator dataframe and return signal, metrics, and comment.
    df: DataFrame with 'Value' column and DateTime index.
    indicator_id: 'CI', 'IIP', or 'UNEMP'
    """
    if df.empty or len(df) < 3:
        return {
            "latest_value": None,
            "direction": "Unknown",
            "diff": 0,
            "comment": "データ不足により判定できません"
        }

    latest = df.iloc[-1]["Value"]
    prev = df.iloc[-2]["Value"]
    diff = latest - prev
    
    result = {
        "latest_value": latest,
        "diff": diff,
        "raw_direction": "Flat"
    }

    if indicator_id == "CI":
        # CI: Simple Diff
        if diff > 0:
            result["direction"] = "上昇"
            result["is_positive"] = True
            result["comment"] = "景気は改善傾向にあります。"
        elif diff < 0:
            result["direction"] = "下降"
            result["is_positive"] = False
            result["comment"] = "景気は後退懸念があります。"
        else:
            result["direction"] = "横ばい"
            result["is_positive"] = None
            result["comment"] = "景気は横ばい状態です。"

    elif indicator_id == "IIP":
        # IIP: 3-month MA slope
        # Calculate MA3
        ma3 = df["Value"].rolling(window=3).mean()
        if len(ma3) < 3 or np.isnan(ma3.iloc[-1]) or np.isnan(ma3.iloc[-2]):
             # Fallback to simple diff
             slope = diff
        else:
            slope = ma3.iloc[-1] - ma3.iloc[-2]
            
        if slope > 0:
            result["direction"] = "上昇基調"
            result["is_positive"] = True
            result["comment"] = "生産活動は持ち直しています。"
        elif slope < 0:
            result["direction"] = "低下基調"
            result["is_positive"] = False
            result["comment"] = "生産活動は弱含んでいます。"
        else:
            result["direction"] = "横ばい"
            result["is_positive"] = None
            result["comment"] = "生産活動は一進一退です。"

    elif indicator_id == "UNEMP":
        # Unemployment: Diff (Negative is good)
        if diff < 0:
            result["direction"] = "改善" # Lower rate is better
            result["is_positive"] = True
            result["comment"] = "雇用情勢は改善しています。"
        elif diff > 0:
            result["direction"] = "悪化"
            result["is_positive"] = False
            result["comment"] = "雇用情勢は厳しさを増しています。"
        else:
            result["direction"] = "横ばい"
            result["is_positive"] = None
            result["comment"] = "雇用情勢は変化が見られません。"
    else:
        result["direction"] = "-"
        result["comment"] = ""

    return result
