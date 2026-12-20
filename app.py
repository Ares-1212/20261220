
import io
import os

import pandas as pd
import requests
import streamlit as st
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

APP_NAME = "台南開放資料瀏覽器"
SHORT_NAME = "台南資料"
THEME = "#0d9488"
DEFAULT_URL = os.getenv("CSV_URL", "https://data.tainan.gov.tw/File/ResourceCsvDownload/3b4cbf35-d75f-4f66-8427-3148b5b7509f")
ALL_COLS = "全部欄位"

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="auto",
)

# ------------------------------------------------------------
# RWD 樣式
# ------------------------------------------------------------
st.markdown(
    """
<style>
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 1200px; padding-top: 2rem;
    padding-left: max(1rem, env(safe-area-inset-left));
    padding-right: max(1rem, env(safe-area-inset-right));
    padding-bottom: max(2rem, env(safe-area-inset-bottom));
}
.hero {
    background: linear-gradient(135deg, #0d9488 0%, #0891b2 100%);
    color: #fff; border-radius: 18px; padding: 26px 28px; margin-bottom: 18px;
    box-shadow: 0 8px 24px rgba(13,148,136,.28);
}
.hero h1 { margin: 0 0 4px; padding: 0; font-size: 2rem; color: #fff; }
.hero p  { margin: 0; opacity: .92; font-size: 1rem; }
[data-testid="stMetric"] {
    background: rgba(13,148,136,.08); border: 1px solid rgba(13,148,136,.25);
    border-radius: 14px; padding: 14px 16px;
}
.stButton > button, .stDownloadButton > button {
    min-height: 44px; border-radius: 10px; font-weight: 600;
}
.stTabs [data-baseweb="tab-list"] { gap: 6px; overflow-x: auto; }

/* 平板 */
@media (max-width: 1024px) {
    [data-testid="stMainBlockContainer"], .block-container { max-width: 100%; }
}
/* 手機 */
@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"], .block-container {
        padding-top: 1rem; padding-left: .75rem; padding-right: .75rem;
    }
    .hero { padding: 18px 16px; border-radius: 14px; }
    .hero h1 { font-size: 1.4rem; }
    .hero p  { font-size: .9rem; }
    [data-testid="stMetricValue"] { font-size: 1.5rem; }
}
</style>
""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# PWA:把 manifest / meta / Service Worker 注入到父頁面的 <head>
# (Streamlit 不能直接改 head,這裡透過同源 iframe 操作 parent document)
# ------------------------------------------------------------
PWA_HTML = """
<script>
(function () {
  var P = window.parent, d = P.document;
  if (P.__tainanPWA) return;
  P.__tainanPWA = true;

  function add(tag, attrs) {
    var el = d.createElement(tag);
    for (var k in attrs) el.setAttribute(k, attrs[k]);
    d.head.appendChild(el);
  }
  d.querySelectorAll('link[rel="manifest"]').forEach(function (x) { x.remove(); });
  add("link", {rel: "manifest", href: "/app/static/manifest.json"});
  add("meta", {name: "theme-color", content: "#0d9488"});
  add("meta", {name: "application-name", content: "台南資料"});
  add("meta", {name: "mobile-web-app-capable", content: "yes"});
  add("meta", {name: "apple-mobile-web-app-capable", content: "yes"});
  add("meta", {name: "apple-mobile-web-app-title", content: "台南資料"});
  add("meta", {name: "apple-mobile-web-app-status-bar-style", content: "black-translucent"});
  add("link", {rel: "apple-touch-icon", href: "/app/static/icons/apple-touch-icon.png"});
  add("link", {rel: "icon", type: "image/png", href: "/app/static/icons/icon-192.png"});

  if ("serviceWorker" in P.navigator) {
    P.navigator.serviceWorker.register("/app/static/sw.js").catch(console.warn);
  }

  var deferred = null, btn = null;
  function showBtn() {
    if (btn) { btn.style.display = "inline-flex"; return; }
    btn = d.createElement("button");
    btn.textContent = "📲 安裝 App";
    btn.style.cssText = "position:fixed;right:16px;bottom:max(16px,env(safe-area-inset-bottom));" +
      "z-index:999999;padding:12px 18px;border:0;border-radius:999px;cursor:pointer;" +
      "background:#0d9488;color:#fff;font-weight:600;font-size:.95rem;" +
      "box-shadow:0 6px 18px rgba(0,0,0,.25);align-items:center;display:inline-flex;";
    btn.onclick = function () {
      if (!deferred) return;
      deferred.prompt();
      deferred.userChoice.finally(function () { deferred = null; btn.style.display = "none"; });
    };
    d.body.appendChild(btn);
  }
  P.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault(); deferred = e; showBtn();
  });
  P.addEventListener("appinstalled", function () { if (btn) btn.style.display = "none"; });
})();
</script>
"""
if hasattr(st, "iframe"):
    st.iframe(PWA_HTML, height=1)
else:  # 舊版 Streamlit
    import streamlit.components.v1 as components
    components.html(PWA_HTML, height=0)


# ------------------------------------------------------------
# 資料處理
# ------------------------------------------------------------
@st.cache_data(ttl=3600, show_spinner="📥 下載資料中…")
def load_data(url: str) -> pd.DataFrame:
    response = requests.get(url, verify=False, timeout=30)
    response.raise_for_status()
    with open("data01.csv", "wb") as file:
        file.write(response.content)
    df = pd.read_csv(io.BytesIO(response.content), encoding="utf-8-sig")  # 繁體中文
    return df.dropna().reset_index(drop=True)


def filter_df(df: pd.DataFrame, keyword: str, column: str) -> pd.DataFrame:
    keyword = (keyword or "").strip()
    if not keyword:
        return df
    if column == ALL_COLS:
        mask = df.astype(str).apply(
            lambda s: s.str.contains(keyword, case=False, na=False, regex=False)
        ).any(axis=1)
    else:
        mask = df[column].astype(str).str.contains(keyword, case=False, na=False, regex=False)
    return df[mask]


def column_summary(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "欄位": df.columns,
            "型態": [str(t) for t in df.dtypes],
            "相異值數": [df[c].nunique() for c in df.columns],
            "範例": [str(df[c].iloc[0]) if len(df) else "" for c in df.columns],
        }
    )


# ------------------------------------------------------------
# 介面
# ------------------------------------------------------------
st.markdown(
    f"<div class='hero'><h1>🏙️ {APP_NAME}</h1>"
    "<p>下載 · 搜尋 · 圖表 · 匯出台南市政府開放資料</p></div>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### ⚙️ 資料設定")
    url = st.text_input("CSV 連結", DEFAULT_URL)
    if st.button("🔄 重新載入資料", width="stretch", type="primary"):
        st.cache_data.clear()
        st.rerun()
    st.caption("資料快取 1 小時,按上方按鈕可強制重新下載。")
    st.divider()
    st.caption("📲 可安裝成 App:Chrome / Edge 點網址列的安裝圖示;iPhone 請用 Safari「分享 → 加入主畫面」。")

try:
    df = load_data(url.strip() or DEFAULT_URL)
except Exception as e:
    st.error(f"❌ 資料載入失敗:{e}")
    st.stop()

if df.empty:
    st.warning("資料為空(dropna 之後沒有任何完整的資料列)。")
    st.stop()

# 搜尋區(放在主畫面,手機上會自動直向堆疊)
c1, c2 = st.columns([3, 2])
keyword = c1.text_input("🔍 關鍵字", placeholder="輸入想搜尋的文字…")
scope = c2.selectbox("搜尋欄位", [ALL_COLS] + list(df.columns))
result = filter_df(df, keyword, scope)

m1, m2, m3 = st.columns(3)
m1.metric("總筆數", f"{len(df):,}")
m2.metric("欄位數", f"{df.shape[1]:,}")
m3.metric("符合筆數", f"{len(result):,}")

tab_table, tab_chart, tab_summary = st.tabs(["📋 資料表", "📊 圖表", "🧾 欄位摘要"])

with tab_table:
    shown = st.multiselect("顯示欄位", list(df.columns), default=list(df.columns))
    view = result[shown] if shown else result
    st.dataframe(view, width="stretch", height=480, hide_index=True)
    d1, d2 = st.columns(2)
    d1.download_button(
        "⬇️ 下載篩選結果 (CSV)",
        data=result.to_csv(index=False).encode("utf-8-sig"),
        file_name="filtered.csv",
        mime="text/csv",
        width="stretch",
    )
    d2.download_button(
        "⬇️ 下載完整資料 (CSV)",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="data01.csv",
        mime="text/csv",
        width="stretch",
    )

with tab_chart:
    num_cols = result.select_dtypes("number").columns.tolist()
    cat_cols = [c for c in result.columns if c not in num_cols]
    if result.empty:
        st.info("目前沒有符合條件的資料。")
    elif not num_cols or not cat_cols:
        st.info("圖表需要至少一個文字欄位(分類)與一個數值欄位。")
    else:
        g1, g2, g3 = st.columns(3)
        x = g1.selectbox("分類欄位 (X)", cat_cols)
        y = g2.selectbox("數值欄位 (Y)", num_cols, index=min(1, len(num_cols) - 1))
        agg = g3.selectbox("彙總方式", ["加總", "平均", "最大", "最小", "筆數"])
        topn = st.slider("顯示前 N 名", 5, 50, 15)
        func = {"加總": "sum", "平均": "mean", "最大": "max", "最小": "min", "筆數": "count"}[agg]
        grouped = (
            result.groupby(x)[y].agg(func).sort_values(ascending=False).head(topn)
        )
        st.caption(f"依「{x}」{agg}「{y}」,前 {len(grouped)} 名")
        st.bar_chart(grouped, color=THEME, width="stretch")

with tab_summary:
    st.dataframe(column_summary(df), width="stretch", hide_index=True)

st.caption("資料來源:台南市政府資料開放平台 · 為相容政府網站憑證,下載時使用 verify=False")
