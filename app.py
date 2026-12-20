import io
import os
import tempfile

import pandas as pd
import requests
import urllib3
import gradio as gr

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DEFAULT_URL = os.getenv(
    "DEFAULT_CSV_URL",
    "https://data.tainan.gov.tw/File/ResourceCsvDownload/3b4cbf35-d75f-4f66-8427-3148b5b7509f",
)
ALL_COLS = "全部欄位"
ENCODINGS = ("utf-8-sig", "utf-8", "big5", "cp950")


def _tmp_path(filename: str) -> str:
    """每次請求使用獨立暫存資料夾，避免多人同時使用時檔案互相覆蓋。"""
    return os.path.join(tempfile.mkdtemp(prefix="tainan_"), filename)


def load_data(url, skip_ssl, drop_na):
    """下載 CSV、讀取並（可選）刪除空值列。"""
    url = (url or "").strip()
    if not url:
        raise gr.Error("請輸入 CSV 連結。")
    try:
        resp = requests.get(url, verify=not skip_ssl, timeout=30)
        resp.raise_for_status()
    except Exception as e:
        raise gr.Error(f"下載失敗：{e}")

    raw_path = _tmp_path("data01.csv")
    with open(raw_path, "wb") as f:
        f.write(resp.content)

    df = None
    for enc in ENCODINGS:
        try:
            df = pd.read_csv(io.BytesIO(resp.content), encoding=enc)
            break
        except UnicodeDecodeError:
            continue
        except Exception as e:
            raise gr.Error(f"CSV 解析失敗：{e}")
    if df is None:
        raise gr.Error("無法辨識檔案編碼，請確認連結是否為 CSV。")

    raw_rows = len(df)
    if drop_na:
        df = df.dropna()
    df = df.reset_index(drop=True)

    summary = (
        "### 📊 資料摘要\n"
        f"- 原始筆數：**{raw_rows:,}**\n"
        f"- 目前筆數：**{len(df):,}**（移除 {raw_rows - len(df):,} 筆含空值資料）\n"
        f"- 欄位數：**{df.shape[1]}**\n"
        f"- 欄位：`{'`、`'.join(map(str, df.columns))}`"
    )
    col_update = gr.update(choices=[ALL_COLS] + list(df.columns), value=ALL_COLS)
    return df, df, df, summary, col_update, raw_path, f"顯示全部 {len(df):,} 筆"


def do_search(df, col, keyword):
    """關鍵字篩選。"""
    if df is None:
        raise gr.Error("請先載入資料。")
    keyword = (keyword or "").strip()
    if not keyword:
        return df, df, f"顯示全部 {len(df):,} 筆"
    if col == ALL_COLS:
        mask = (
            df.astype(str)
            .apply(lambda s: s.str.contains(keyword, case=False, na=False, regex=False))
            .any(axis=1)
        )
    else:
        mask = df[col].astype(str).str.contains(keyword, case=False, na=False, regex=False)
    result = df[mask]
    return result, result, f"符合條件：**{len(result):,}** 筆"


def do_reset(df):
    if df is None:
        return None, None, "", ""
    return df, df, "", f"顯示全部 {len(df):,} 筆"


def export_filtered(df):
    if df is None or len(df) == 0:
        raise gr.Error("沒有可匯出的資料。")
    path = _tmp_path("filtered_result.csv")
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return path


CSS = """
.gradio-container {max-width: 1200px !important; margin: auto;}
#title {text-align: center;}
"""

with gr.Blocks(
    theme=gr.themes.Soft(primary_hue="indigo"),
    css=CSS,
    title="臺南市開放資料檢視器",
) as demo:
    gr.Markdown(
        "# 🏙️ 臺南市開放資料檢視器\n輸入 CSV 連結 → 載入 → 搜尋篩選 → 匯出",
        elem_id="title",
    )

    full_df = gr.State(None)   # 完整資料
    shown_df = gr.State(None)  # 目前顯示（篩選後）資料

    with gr.Group():
        url_in = gr.Textbox(label="CSV 連結", value=DEFAULT_URL, lines=1)
        with gr.Row():
            skip_ssl = gr.Checkbox(label="略過 SSL 驗證（verify=False）", value=True)
            drop_na = gr.Checkbox(label="刪除含空值的列（dropna）", value=True)
        load_btn = gr.Button("🚀 載入資料", variant="primary")

    summary_md = gr.Markdown()

    with gr.Row():
        col_dd = gr.Dropdown(label="搜尋欄位", choices=[ALL_COLS], value=ALL_COLS, scale=1)
        kw_in = gr.Textbox(label="關鍵字", placeholder="輸入關鍵字後按 Enter 或點搜尋", scale=2)
        search_btn = gr.Button("🔍 搜尋", scale=1)
        reset_btn = gr.Button("♻️ 重置", scale=1)

    count_md = gr.Markdown()
    table = gr.Dataframe(label="資料表", interactive=False, wrap=True)

    with gr.Row():
        raw_file = gr.File(label="📥 原始 CSV（data01.csv）")
        export_btn = gr.Button("💾 匯出目前篩選結果")
        export_file = gr.File(label="📥 篩選結果 CSV")

    load_btn.click(
        load_data,
        [url_in, skip_ssl, drop_na],
        [full_df, shown_df, table, summary_md, col_dd, raw_file, count_md],
    )
    search_btn.click(do_search, [full_df, col_dd, kw_in], [table, shown_df, count_md])
    kw_in.submit(do_search, [full_df, col_dd, kw_in], [table, shown_df, count_md])
    reset_btn.click(do_reset, full_df, [table, shown_df, kw_in, count_md])
    export_btn.click(export_filtered, shown_df, export_file)

demo.queue()

if __name__ == "__main__":
    # Render 會透過 PORT 環境變數指定連接埠，且必須綁定 0.0.0.0
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("PORT", 7860)),
    )
