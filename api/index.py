import os
from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
from dotenv import load_dotenv

# 本地開發時自動讀取 .env（Vercel 上會直接讀取 Environment Variables）
load_dotenv()

app = Flask(__name__)

# 暫時開放 CORS，方便未來接任何前端或工具測試
# 正式上線若想限制來源，可在環境變數設定 ALLOWED_ORIGINS（例如 "https://your-site.vercel.app"）
allowed_origins = os.getenv("ALLOWED_ORIGINS", "*")
origins = [o.strip() for o in allowed_origins.split(",")] if allowed_origins != "*" else "*"
CORS(app, resources={r"/api/*": {"origins": origins}})

# 外部請求預設超時秒數（避免超過 Vercel Serverless Function 執行上限）
DEFAULT_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "8"))


@app.route("/", methods=["GET"])
def home():
    """首頁狀態確認，避免直接開網址時看到 404。"""
    return jsonify({
        "status": "ok",
        "service": "flask-vercel-api",
        "endpoints": [
            "GET /api/health",
            "GET /api/proxy-example?url=https://api.github.com/zen",
        ],
    })


@app.route("/api/health", methods=["GET"])
def health_check():
    """健康檢查端點，用來確認服務與環境變數狀態。"""
    return jsonify({
        "status": "ok",
        "has_api_key": bool(os.getenv("EXTERNAL_API_KEY")),
        "timeout_seconds": DEFAULT_TIMEOUT,
    })


@app.route("/api/proxy-example", methods=["GET"])
def proxy_example():
    """
    範例：轉發第三方 API 請求。
    ⚠️ 提醒：正式上線前建議改為「白名單網域」或寫死目標 API，
    避免變成開放式代理（Open Proxy）被他人濫用。
    """
    target_url = request.args.get("url", "https://api.github.com/zen")

    if not target_url.startswith(("http://", "https://")):
        return jsonify({"error": "Invalid URL scheme. Only http/https allowed."}), 400

    headers = {
        "User-Agent": "flask-vercel-api/1.0",
    }

    # 如果有設定第三方 API Key，可依目標 API 規範帶入 Header
    api_key = os.getenv("EXTERNAL_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    try:
        resp = requests.get(target_url, headers=headers, timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()

        content_type = resp.headers.get("Content-Type", "")
        if "application/json" in content_type:
            data = resp.json()
        else:
            # 非 JSON 時先回傳前 2000 字元預覽（可用 BeautifulSoup 進一步解析 HTML）
            data = resp.text[:2000]

        return jsonify({
            "ok": True,
            "source": target_url,
            "status_code": resp.status_code,
            "data": data,
        })
    except requests.Timeout:
        return jsonify({"ok": False, "error": "Upstream request timed out"}), 504
    except requests.RequestException as exc:
        return jsonify({"ok": False, "error": str(exc)}), 502


@app.errorhandler(404)
def not_found(_err):
    return jsonify({"ok": False, "error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(_err):
    return jsonify({"ok": False, "error": "Internal server error"}), 500


if __name__ == "__main__":
    # 本地測試用：python api/index.py
    port = int(os.getenv("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True)
