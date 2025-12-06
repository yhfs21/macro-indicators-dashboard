# e-Stat API Settings
API_VERSION = "3.0"
BASE_URL = f"https://api.e-stat.go.jp/rest/{API_VERSION}/app/json/getStatsData"

# Stats IDs
STATS_ID_CI = "0003446461"            # 景気動向指数（長期系列）
STATS_ID_IIP = "0004015800"           # 鉱工業生産指数（季節調整済・月次・2020基準・付加価値額生産）
STATS_ID_UNEMPLOYMENT = "0003005865"  # 完全失業率

# Indicators Configuration
INDICATORS = {
    "CI (Consistent)": {
        "id": "CI",
        "stats_id": STATS_ID_CI,
        "name": "景気動向指数（一致指数）",
        "cat_filter": {
            "@tab": "100",   # CI Index
            "@cat01": "110"  # Coincident Index
        }
    },
    "IIP (Production)": {
        "id": "IIP",
        "stats_id": STATS_ID_IIP,
        "name": "鉱工業生産指数（季節調整済）",
        "cat_filter": {
            "@cat01": "0001000" # Mining and Manufacturing Total
        } 
    },
    "Unemployment Rate": {
        "id": "UNEMP",
        "stats_id": STATS_ID_UNEMPLOYMENT,
        "name": "完全失業率（季節調整値）",
        "cat_filter": {"@cat02": "08", "@cat03": "0"} 
    }
}
