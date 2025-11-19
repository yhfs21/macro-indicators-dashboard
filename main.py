import streamlit as st
import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

st.title("完全失業率 推移")

@st.cache_data
def fetch_data():
    # e-Stat APIの失業率データ（労働力調査）
    API_KEY = os.getenv("E_STAT_API_KEY")
    if not API_KEY:
        st.error("APIキーが設定されていません。.envファイルを確認してください。")
        return pd.DataFrame()

    URL = "https://api.e-stat.go.jp/rest/3.0/app/json/getStatsData"
    # 完全失業率（全国、男女計）を指定する統計表ID
    params = {
        "appId": API_KEY,
        "statsDataId": "0003005865",
        "metaGetFlg": "Y",
        "cntGetFlg": "N",
        "explanationGetFlg": "Y",
        "annotationGetFlg": "Y",
        "sectionHeaderFlg": "1",
        "replaceSpChars": "0"
    }

    response = requests.get(URL, params=params)
    if response.status_code != 200:
        st.error(f"データの取得に失敗しました: {response.status_code}")
        return pd.DataFrame()

    data = response.json()

    # 統計データ部分を抽出
    try:
        values = data["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
    except KeyError:
        st.error("データの形式が予期したものと異なります。")
        return pd.DataFrame()

    records = []
    for v in values:
        try:
            # 必要なデータのみ抽出
            # @cat02=08: 完全失業者（率）
            # @cat03=0: 総数（男女計）
            if v.get("@cat02") != "08" or v.get("@cat03") != "0":
                continue

            year_month = v["@time"]
            # 年月のフォーマット変換
            # API仕様: YYYY00MMMM (例: 2000000101 -> 2000年1月)
            if len(year_month) == 10:
                year = year_month[:4]
                month = year_month[6:8]
                year_month = f"{year}-{month}"
            # 6桁（YYYYMM）の場合のフォールバック
            elif len(year_month) == 6:
                year_month = f"{year_month[:4]}-{year_month[4:]}"
            else:
                continue
            
            value = v["$"]
            records.append((year_month, float(value)))
        except:
            continue
    
    df = pd.DataFrame(records, columns=["年月", "完全失業率（％）"])
    # 年月を日付型に変換してインデックスに設定（グラフ描画のため）
    df["年月"] = pd.to_datetime(df["年月"], format="%Y-%m")
    df = df.set_index("年月")
    return df

df = fetch_data()

if not df.empty:
    st.subheader("推移グラフ")
    st.line_chart(df)

    st.subheader("データ一覧")
    st.dataframe(df.sort_index(ascending=False))
