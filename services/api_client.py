import os
import requests
import pandas as pd
import streamlit as st
from utils.constants import BASE_URL

@st.cache_data
def fetch_indicator_data(indicator_conf):
    """
    Fetch data from e-Stat API for a given indicator configuration.
    Returns a DataFrame with index 'Date' and column 'Value'.
    """
    stats_id = indicator_conf["stats_id"]
    cat_filter = indicator_conf.get("cat_filter", {})
    
    api_key = os.getenv("E_STAT_API_KEY")
    if not api_key:
        st.error("API Key missing")
        return pd.DataFrame()

    params = {
        "appId": api_key,
        "statsDataId": stats_id,
        "metaGetFlg": "Y",
        "cntGetFlg": "N",
        "explanationGetFlg": "N",
        "annotationGetFlg": "N",
        "sectionHeaderFlg": "1",
        "replaceSpChars": "0"
    }

    try:
        response = requests.get(BASE_URL, params=params)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        st.error(f"API Request failed: {e}")
        return pd.DataFrame()

    # Parse Data
    try:
        # Check basic structure
        if "GET_STATS_DATA" not in data or "STATISTICAL_DATA" not in data["GET_STATS_DATA"]:
            return pd.DataFrame()

        val_wrapper = data["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]
        
        # Handle case where VALUE is not a list (single item) or missing
        if "VALUE" not in val_wrapper:
             return pd.DataFrame()
             
        values = val_wrapper["VALUE"]
        if isinstance(values, dict):
            values = [values]
        
        # Build ID to Name mappings from Metadata (for Time decoding)
        code_map = {}
        try:
            class_obj = data["GET_STATS_DATA"]["STATISTICAL_DATA"]["CLASS_INF"]["CLASS_OBJ"]
            for obj in class_obj:
                # Cache mappings for 'time' class
                if obj["@id"] == "time" or "time" in obj["@name"].lower() or "時間" in obj["@name"]:
                     items = obj.get("CLASS", [])
                     if isinstance(items, dict): items = [items]
                     for item in items:
                         code_map[item["@code"]] = item["@name"]
        except:
             pass 

        records = []
        for v in values:
            # Apply filters
            match = True
            for k, val in cat_filter.items():
                if v.get(k) != val:
                    match = False
                    break
            
            if match:
                time_code = v.get("@time", "")
                date_str = None
                
                # Try 1: Standard YYYY00MMMM (10 digit)
                if len(time_code) == 10 and time_code.isdigit():
                    year = time_code[:4]
                    month = time_code[6:8]
                    if month != "00":
                         date_str = f"{year}-{month}-01"
                
                # Try 2: Standard YYYYMM (6 digit)
                elif len(time_code) == 6 and time_code.isdigit():
                    year = time_code[:4]
                    month = time_code[4:6]
                    if month != "00":
                        date_str = f"{year}-{month}-01"
                        
                # Try 3: Look up in code_map
                if not date_str and time_code in code_map:
                    # e.g. "2020年10月" or "201801"
                    name = code_map[time_code]
                    name = name.replace("年", "").replace("月", "")
                    if len(name) >= 6 and name[:6].isdigit():
                        date_str = f"{name[:4]}-{name[4:6]}-01"

                if not date_str:
                    continue
                
                try:
                    val_num = float(v["$"])
                    records.append({"Date": pd.to_datetime(date_str), "Value": val_num})
                except:
                    continue
        
        if not records:
            return pd.DataFrame()

        df = pd.DataFrame(records)
        df = df.set_index("Date").sort_index()
        
        # Aggregate if multiple values per date (Safety measure)
        if df.index.duplicated().any():
            df = df.groupby(level=0).mean()
            
        return df

    except KeyError as e:
        st.error(f"Data parsing error: {e}")
        return pd.DataFrame()
