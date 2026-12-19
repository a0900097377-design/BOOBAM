# Flask + Vercel 無狀態 API 工具

輕量 Flask 後端 API 骨架，專為 **GitHub 管理 → Vercel Serverless 部署** 設計，適合轉發第三方 API 或靜態 HTML 爬蟲整理資料。

## 專案結構

```text
.
├── api/
│   └── index.py        # Flask 主程式（Vercel Serverless 入口）
├── requirements.txt    # Python 依賴套件
├── vercel.json         # Vercel 路由轉發設定
├── .env.example        # 環境變數範本（可推上 GitHub）
├── .gitignore          # 排除 .env、虛擬環境與暫存檔
└── README.md
```

## 本地開發與測試

1. 建立並啟用虛擬環境（建議）：
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. 安裝套件：
   ```powershell
   pip install -r requirements.txt
   ```

3. （選填）建立本地環境變數檔：
   ```powershell
   copy .env.example .env
   ```

4. 啟動本地伺服器：
   ```powershell
   python api/index.py
   ```
   開啟瀏覽器測試：
   - `http://127.0.0.1:5000/`
   - `http://127.0.0.1:5000/api/health`
   - `http://127.0.0.1:5000/api/proxy-example?url=https://api.github.com/zen`

## 上傳至 GitHub

```powershell
git init
git add .
git status   # 確認沒有出現 .env 或 .venv
git commit -m "Initial Flask Vercel API skeleton"
git branch -M main
git remote add origin https://github.com/<你的帳號>/<你的repo>.git
git push -u origin main
```

## 部署至 Vercel

1. 前往 Vercel 後台 → **Add New Project** → 匯入剛剛的 GitHub Repository。
2. Framework Preset 保持預設（Vercel 會讀取 `vercel.json` 與 `api/index.py`）。
3. 若未來有使用 `EXTERNAL_API_KEY` 等機密變數，在 **Settings → Environment Variables** 填入（不要寫死在程式碼）。
4. 點擊 **Deploy** 即可獲得 HTTPS 網址，之後每次 `git push` 到 `main` 都會自動重新部署。

## 注意事項（爬蟲 / 轉發 API）

- **Serverless 執行時間限制**：外部請求務必加上 `timeout`（目前預設 8 秒，可透過 `REQUEST_TIMEOUT` 調整）。
- **無狀態限制**：不要把資料存成本地檔案或 SQLite（冷啟動後會消失）。
- **不要跑 Playwright / Selenium**：Vercel Serverless 不適合重型無頭瀏覽器；建議使用 `requests` + `beautifulsoup4`。
- **上線前收斂轉發端點**：`/api/proxy-example` 僅供示範，正式上線前請改為白名單網域或寫死目標 API，避免成為 Open Proxy 被濫用。
