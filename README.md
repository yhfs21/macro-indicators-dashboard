# Macro Indicators Dashboard (JAPAN)

日本の主要な景気指標（景気動向指数、鉱工業生産、完全失業率）を確認できるダッシュボードアプリです。
e-Stat APIからデータを取得し、直感的なグラフとトレンド判定を表示します。

## Features
- **指標確認**: 景気動向指数(CI一致)、鉱工業生産指数、完全失業率の推移をグラフ化
- **トレンド判定**: 直近データに基づき「上昇」「下降」「横ばい」を自動判定
- **期間フィルター**: 直近1年～10年、全期間での表示切り替え

## Setup
### Prerequisites
- Python 3.9+
- `uv` package manager (recommended) or `pip`

### Installation
1.  Clone the repository
2.  Install dependencies:
    ```bash
    uv sync
    # or
    pip install -r requirements.txt
    ```
3.  Set up environment variables:
    Create a `.env` file and set your e-Stat API Key:
    ```
    E_STAT_API_KEY=your_api_key_here
    ```

## Usage
```bash
uv run streamlit run main.py
```
