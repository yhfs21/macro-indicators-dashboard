import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from services.api_client import fetch_indicator_data
from services.analyzer import analyze_indicator
from utils.constants import INDICATORS

# Init
load_dotenv()
st.set_page_config(page_title="景気指標チェックダッシュボード", layout="wide")

# Styles
st.markdown("""
<style>
    .metric-container {
        padding: 10px;
        border-radius: 5px;
        background-color: #f0f2f6;
        margin-bottom: 10px;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #555;
    }
    .metric-value {
        font-size: 1.5rem;
        font-weight: bold;
    }
    .metric-comment {
        font-size: 1.0rem;
        color: #333;
        margin-top: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Application Header
st.title("🇯🇵 景気指標チェックダッシュボード")
st.markdown("日本の主要な景気指標（景気動向指数、鉱工業生産、失業率）を可視化し、景気の現状をチェックします。")

# --- Sidebar ---
st.sidebar.header("設定")

# 1. Indicator Selection
selected_indicator_names = st.sidebar.multiselect(
    "表示する指標",
    options=list(INDICATORS.keys()),
    default=list(INDICATORS.keys())
)

# 2. Period Selection
period_options = {
    "直近1年": 1,
    "直近3年": 3,
    "直近5年": 5,
    "直近10年": 10,
    "全期間": 0
}
selected_period_label = st.sidebar.selectbox("表示期間", list(period_options.keys()), index=2) # Default 5 years
selected_years = period_options[selected_period_label]

st.sidebar.markdown("---")
st.sidebar.caption("Data Source: e-Stat API")

# --- Main Content ---

if not selected_indicator_names:
    st.info("サイドバーから指標を選択してください。")
else:
    for name in selected_indicator_names:
        conf = INDICATORS[name]
        st.subheader(f"📊 {conf['name']}")
        
        # Fetch Data
        with st.spinner(f"{name} のデータを取得中..."):
            df = fetch_indicator_data(conf)
        
        if df.empty:
            st.warning("データを取得できませんでした。APIキーの設定やネットワーク接続を確認してください。")
            continue

        # Filter by Period
        if selected_years > 0:
            cutoff_date = pd.Timestamp.now() - pd.DateOffset(years=selected_years)
            df_display = df[df.index >= cutoff_date]
        else:
            df_display = df
            
        if df_display.empty:
            st.warning("選択された期間のデータがありません。")
            continue

        # Analyze
        analysis = analyze_indicator(df_display, conf["id"])
        
        # Display Metrics & Chart
        col1, col2 = st.columns([1, 3])
        
        with col1:
            st.markdown('<div class="metric-container">', unsafe_allow_html=True)
            
            # Direction / Latest Value
            direction = analysis["direction"]
            color = "black"
            if analysis.get("is_positive") is True:
                color = "green"
                direction = f"↗ {direction}"
            elif analysis.get("is_positive") is False:
                color = "red"
                direction = f"↘ {direction}"
            
            st.markdown(f'<div class="metric-label">最新値 ({df_display.index[-1].strftime("%Y年%m月")})</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="metric-value">{analysis["latest_value"]:.1f}</div>', unsafe_allow_html=True)
            
            st.markdown(f'<div class="metric-label">トレンド判定</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="metric-value" style="color: {color};">{direction}</div>', unsafe_allow_html=True)
            
            st.markdown(f'<div class="metric-comment">{analysis["comment"]}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.line_chart(df_display)
        
        st.divider()

# Footer
st.markdown("""
---
<small>出典：政府統計の総合窓口(e-Stat)（<a href="https://www.e-stat.go.jp/" target="_blank" rel="noopener noreferrer">https://www.e-stat.go.jp/</a>）のAPI機能を使用していますが、内容を改変している場合があります。</small>
""", unsafe_allow_html=True)
