# 🏙️ 台南開放資料瀏覽器(Streamlit · PWA · RWD)

以 [Streamlit](https://streamlit.io/) 製作,下載台南市政府資料開放平台的 CSV,
提供搜尋、圖表、欄位摘要與 CSV 匯出。支援 **RWD**(手機 / 平板 / 桌機)與 **PWA** 安裝。

## 功能

- 🔍 全欄位或指定欄位的關鍵字搜尋,可自選顯示欄位
- 📊 圖表:選分類欄位、數值欄位、彙總方式與前 N 名
- 🧾 欄位摘要(型態、相異值數、範例)
- ⬇️ 下載篩選結果與完整資料(CSV,`utf-8-sig`,Excel 開啟不亂碼)
- 📱 RWD:手機上欄位與卡片自動直向堆疊、按鈕符合觸控大小
- 📲 PWA:提供 manifest 與圖示,支援的瀏覽器可安裝到主畫面

## 專案結構

```
.
├── app.py                 # Streamlit 主程式
├── requirements.txt
├── render.yaml            # Render Blueprint(可選)
├── .gitignore
├── .streamlit/
│   └── config.toml        # 啟用靜態檔服務等設定
└── static/                # 以 /app/static/ 對外提供(PWA 檔案)
    ├── manifest.json
    ├── sw.js
    └── icons/             # 192 / 512 / maskable / apple-touch
```

> ⚠️ 上傳到 GitHub 時,**`static/` 與 `.streamlit/` 兩個資料夾都要一起上傳**,且要保持資料夾結構。
> `.streamlit` 是以點開頭的隱藏資料夾,Windows / macOS 預設會隱藏,拖曳上傳時容易漏掉。
> 即使漏了,Render 的啟動指令已經帶了必要參數,程式仍可運作。

## 本機執行

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## 更換資料來源

修改 `app.py` 的 `DEFAULT_URL`,或設定環境變數 `CSV_URL`;也可在左側欄的「CSV 連結」輸入後按「重新載入資料」。

## 部署到 Render

**Blueprint**:推上 GitHub → Render **New → Blueprint** → 選擇儲存庫(讀取 `render.yaml`)。

**手動建立 Web Service**:

| 項目 | 值 |
|---|---|
| Runtime | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true --server.enableStaticServing true` |
| Health Check Path | `/_stcore/health` |
| 環境變數 | `PYTHON_VERSION=3.11.9`、`CSV_URL=你的連結`(可選) |

> 免費方案閒置約 15 分鐘會休眠,再次開啟需等待喚醒。

## 部署後檢查

1. `https://你的網址/_stcore/health` 顯示 `ok`
2. `https://你的網址/app/static/manifest.json` 看到 JSON(若 404,代表靜態檔服務沒開或 `static/` 沒上傳)
3. 開首頁後按 F12 → Application → Manifest / Service workers 查看狀態

## PWA 的限制

- Streamlit 的靜態檔只能放在 `/app/static/`,Service Worker 的控制範圍因此受限,**瀏覽器不一定會顯示安裝圖示**。
  若沒有,可試 Chrome 選單 ⋮ → 投射、儲存和分享 → 安裝網頁為應用程式;iPhone 用 Safari「分享 → 加入主畫面」。
- Streamlit 靠 WebSocket 運作,**離線時無法使用**;Service Worker 只快取圖示。
- 需要 HTTPS(Render 預設提供)。

## 注意事項

- 為相容政府網站憑證,下載時使用 `verify=False`,僅建議用於公開資料。
- 資料快取 1 小時,`data01.csv` 寫在執行目錄,服務重啟後會消失。
