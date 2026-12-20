# 🏙️ 臺南市開放資料檢視器

以 Gradio 製作的 CSV 開放資料檢視工具。輸入 CSV 連結後，可自動下載、處理中文編碼、移除空值、關鍵字搜尋，並匯出結果。

## ✨ 功能

- 輸入任意 CSV 連結（預設為臺南市開放資料）
- 可選擇是否略過 SSL 驗證、是否刪除含空值的列（`dropna`）
- 自動嘗試 `utf-8-sig`、`utf-8`、`big5`、`cp950` 編碼
- 資料摘要：筆數、欄位數、欄位名稱
- 指定欄位或全部欄位進行關鍵字搜尋
- 下載原始 CSV 與篩選後 CSV（`utf-8-sig`，Excel 開啟不亂碼）

## 📁 專案結構

```
.
├── app.py             # Gradio 主程式
├── requirements.txt   # 套件清單
├── render.yaml        # Render Blueprint 設定（選用）
├── .python-version    # 指定 Python 版本
├── .gitignore
└── README.md
```

## 💻 本機執行

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

開啟 http://localhost:7860 即可使用。

## 🚀 部署到 Render

### 1. 上傳到 GitHub

```bash
git init
git add .
git commit -m "init: tainan opendata viewer"
git branch -M main
git remote add origin https://github.com/<你的帳號>/<你的repo>.git
git push -u origin main
```

### 2. 在 Render 建立服務

**方法 A：手動建立（建議）**

1. 登入 [Render](https://render.com)，點 **New → Web Service**
2. 連結你的 GitHub repo
3. 設定：

| 欄位 | 值 |
|---|---|
| Language / Runtime | `Python 3` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python app.py` |
| Instance Type | `Free` |

4. （建議）在 **Environment** 加入 `PYTHON_VERSION = 3.11.9`
5. 點 **Create Web Service**，等待部署完成，即可使用 Render 提供的 `https://xxx.onrender.com` 網址

**方法 B：Blueprint**

在 Render 選 **New → Blueprint**，選擇此 repo，會自動讀取 `render.yaml`。

### 3. 環境變數（選用）

| 名稱 | 說明 |
|---|---|
| `DEFAULT_CSV_URL` | 覆寫預設的 CSV 連結 |
| `PYTHON_VERSION` | 指定 Python 版本（建議 3.11.9） |

`PORT` 由 Render 自動注入，程式已綁定 `0.0.0.0` 並讀取該變數，不需手動設定。

## ⚠️ 注意事項

- **Free 方案會休眠**：閒置約 15 分鐘後休眠，下次開啟需等待約 30–60 秒喚醒。
- **檔案不會永久保存**：下載與匯出的檔案存在暫存資料夾，服務重啟後會消失。
- **SSL 驗證**：預設略過驗證是為了相容部分政府網站憑證問題；若資料來源憑證正常，建議取消勾選。
- 若載入失敗，請確認連結是否為直接下載的 CSV，以及 Render 主機是否能連到該網站。

## 📜 授權

MIT
