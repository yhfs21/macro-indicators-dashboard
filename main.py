import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

def main():
    # e-Stat APIの失業率データ（労働力調査）
    API_KEY = os.getenv("E_STAT_API_KEY")
    URL = "https://api.e-stat.go.jp/rest/3.0/app/json/getStatsData"
    # 完全失業率（全国、男女計）を指定する統計表ID
    # https://www.e-stat.go.jp/stat-search/database?page=1&layout=datalist&toukei=00200531&tstat=000000110001&cycle=1&tclass1=000001040276&tclass2=000001040299&tclass3=000001040300&statdisp_id=0003005865&tclass4val=0
    params = {
        "appId": API_KEY,
        "statsDataId": "0003005865",  # 総務省 統計ID（例：労働力調査 失業率）
        "metaGetFlg": "Y",
        "cntGetFlg": "N",
        "explanationGetFlg": "Y",
        "annotationGetFlg": "Y",
        "sectionHeaderFlg": "1",
        "replaceSpChars": "0"
    }

    response = requests.get(URL, params=params)
    data = response.json()

    # 統計データ部分を抽出
    values = data["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
    records = []
    for v in values:
        try:
            year_month = v["@time"]
            value = v["$"]
            records.append((year_month, float(value)))
        except:
            continue
    
    df = pd.DataFrame(records, columns=["年月", "完全失業率（％）"])
    print(df.tail())

if __name__ == "__main__":
    main()
