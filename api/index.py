import os
import random
import string
from datetime import datetime
from pathlib import Path
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
    static_url_path="/static",
)

allowed_origins = os.getenv("ALLOWED_ORIGINS", "*")
origins = [o.strip() for o in allowed_origins.split(",")] if allowed_origins != "*" else "*"
CORS(app, resources={r"/api/*": {"origins": origins}})

BROTHS = [
    {
        "id": "sichuan-mala",
        "name": "川味赤焰麻辣鍋",
        "en": "Sichuan Ember Mala",
        "spice": 3,
        "price": 180,
        "tag": "鎮店招牌",
        "desc": "選用重慶大紅袍、青花椒與二十四味中藥材小火煸炒，辣而不燥、麻而回甘，附無限續加滑嫩鴨血與板豆腐。",
        "color": "#C8432D",
    },
    {
        "id": "golden-chicken",
        "name": "黃金豚骨老母雞",
        "en": "Golden Chicken & Pork Broth",
        "spice": 0,
        "price": 150,
        "tag": "人氣必點",
        "desc": "老母雞與豬大骨慢熬八小時至乳金濃郁，加入干貝、紅棗與白胡椒提鮮，溫潤順口、涮肉最顯甘甜。",
        "color": "#D4A76A",
    },
    {
        "id": "yuzu-kombu",
        "name": "北海道昆布柚子鍋",
        "en": "Yuzu Kombu Dashi",
        "spice": 0,
        "price": 120,
        "tag": "清爽推薦",
        "desc": "利尻昆布與厚削柴魚冷泡慢煮，起鍋前刨入新鮮日本柚子皮，清冽果香完美襯托海鮮與和牛原味。",
        "color": "#8BA888",
    },
    {
        "id": "herbal-mushroom",
        "name": "養生藥膳蕈菇鍋",
        "en": "Wild Mushroom Herbal Broth",
        "spice": 0,
        "price": 160,
        "tag": "蔬食友善",
        "desc": "牛肝菌、猴頭菇、巴西蘑菇與枸杞黃耆燉煮出琥珀色澤，香氣馥郁醇厚，不含肉類亦可盡情享用。",
        "color": "#A67B5B",
    },
]

MENU_ITEMS = [
    # 頂級肉品
    {"id": "wagyu-a5", "category": "頂級肉品", "name": "日本宮崎 A5 和牛霜降", "spec": "180g", "price": 1280, "badge": "主廚推薦", "desc": "油花如雪花細緻分布，輕涮三秒入口即化。"},
    {"id": "prime-short-rib", "category": "頂級肉品", "name": "美國 Prime 無骨牛小排", "spec": "200g", "price": 680, "badge": "招牌", "desc": "厚度精切 2.2mm，鎖住飽滿肉汁與堅果香氣。"},
    {"id": "iberian-pork", "category": "頂級肉品", "name": "西班牙伊比利梅花豚", "spec": "180g", "price": 520, "badge": "", "desc": "橡實飼養的柔嫩油香，五分至七分熟最迷人。"},
    {"id": "matsusaka-pork", "category": "頂級肉品", "name": "台灣霜降松阪豬", "spec": "160g", "price": 380, "badge": "", "desc": "手工逆紋薄片，涮煮後脆彈不膩口。"},
    {"id": "lamb-shoulder", "category": "頂級肉品", "name": "紐西蘭小羔羊肩捲", "spec": "180g", "price": 420, "badge": "", "desc": "嫩滑無膻味，搭配麻辣湯底與芝麻醬絕配。"},
    # 生猛海鮮
    {"id": "seafood-platter", "category": "生猛海鮮", "name": "BOOBAM 嚴選海鮮盛合", "spec": "2 人份", "price": 980, "badge": "限定", "desc": "北海道生食級干貝、草蝦、鮮蚵、透抽與鯛魚片一次滿足。"},
    {"id": "hokkaido-scallop", "category": "生猛海鮮", "name": "北海道生食級大干貝", "spec": "4 顆", "price": 360, "badge": "招牌", "desc": "厚實鮮甜，下鍋微燙十秒保留半生嫩芯。"},
    {"id": "tiger-prawn", "category": "生猛海鮮", "name": "汶萊藍鑽大草蝦", "spec": "6 隻", "price": 320, "badge": "", "desc": "肉質緊實彈牙，煮熟後呈現誘人橙紅光澤。"},
    {"id": "abalone", "category": "生猛海鮮", "name": "九孔活鮑魚", "spec": "3 顆", "price": 340, "badge": "", "desc": "每日產地直送，鮮味飽滿、口感彈嫩。"},
    # 手打鍋料
    {"id": "shrimp-paste", "category": "手打鍋料", "name": "竹筒手打鮮蝦滑", "spec": "1 管", "price": 220, "badge": "招牌", "desc": "超過 80% 整尾草蝦仁現打製作，每一口都吃得到蝦肉。"},
    {"id": "egg-dumpling", "category": "手打鍋料", "name": "古早味現煎蛋餃", "spec": "6 顆", "price": 160, "badge": "", "desc": "金黃薄蛋皮包入溫體豬絞肉與鮮蔥，吸飽湯汁更香。"},
    {"id": "tofu-roll", "category": "手打鍋料", "name": "響鈴豆皮捲", "spec": "6 捲", "price": 120, "badge": "", "desc": "入麻辣鍋輕浸三秒，外脆內吸滿紅油精華。"},
    {"id": "beef-tendon", "category": "手打鍋料", "name": "秘製滷牛筋／大腸頭", "spec": "各半份", "price": 280, "badge": "主廚推薦", "desc": "先以老滷慢燉入味，下麻辣鍋愈煮愈軟糯彈牙。"},
    # 季節時蔬
    {"id": "veggie-basket", "category": "季節時蔬", "name": "小農當季鮮蔬籃", "spec": "2 人份", "price": 240, "badge": "人氣", "desc": "高麗菜、青江菜、水蓮、玉米筍、南瓜與當日鮮菇。"},
    {"id": "mushroom-mix", "category": "季節時蔬", "name": "綜合森林鮮菇盤", "spec": "1 盤", "price": 190, "badge": "", "desc": "香菇、杏鮑菇、鴻喜菇與金針菇，為湯頭增添自然鮮甜。"},
    {"id": "lotus-root", "category": "季節時蔬", "name": "脆切白蓮藕與山藥", "spec": "1 盤", "price": 140, "badge": "", "desc": "清脆爽口，煮入清湯與麻辣鍋各有風味。"},
    # 特調飲品
    {"id": "plum-juice", "category": "特調飲品", "name": "古法煙燻烏梅汁", "spec": "1 壺 / 900ml", "price": 180, "badge": "解辣必點", "desc": "洛神、山楂、烏梅慢煮冰鎮，酸甜回甘解膩第一名。"},
    {"id": "yuzu-soda", "category": "特調飲品", "name": "青森柚子氣泡飲", "spec": "1 杯", "price": 130, "badge": "", "desc": "清新柚子果露搭配細緻氣泡，爽口解熱。"},
    {"id": "oolong-tea", "category": "特調飲品", "name": "冷泡杉林溪烏龍", "spec": "1 瓶", "price": 120, "badge": "", "desc": "低溫萃取 16 小時，茶韻清香不苦澀。"},
]

BRANCHES = [
    {
        "id": "xinyi",
        "name": "台北信義旗艦店",
        "address": "台北市信義區松壽路 88 號 2 樓",
        "mrt": "捷運市政府站 3 號出口步行 4 分鐘",
        "phone": "02-2720-8866",
        "hours": "每日 11:30 – 23:30（最後點餐 22:30）",
    },
    {
        "id": "daan",
        "name": "台北大安概念店",
        "address": "台北市大安區仁愛路四段 112 巷 19 號",
        "mrt": "捷運忠孝敦化站 5 號出口步行 6 分鐘",
        "phone": "02-2706-3399",
        "hours": "平日 17:00 – 23:30｜假日 11:30 – 23:30",
    },
]

CATEGORIES = ["全部", "頂級肉品", "生猛海鮮", "手打鍋料", "季節時蔬", "特調飲品"]


@app.route("/", methods=["GET"])
def home():
    return render_template(
        "index.html",
        broths=BROTHS,
        menu_items=MENU_ITEMS,
        categories=CATEGORIES,
        branches=BRANCHES,
    )


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "ok",
        "service": "boobam-hotpot",
        "timestamp": datetime.utcnow().isoformat() + "Z",
    })


@app.route("/api/broths", methods=["GET"])
def get_broths():
    return jsonify({"ok": True, "broths": BROTHS})


@app.route("/api/menu", methods=["GET"])
def get_menu():
    category = request.args.get("category", "").strip()
    if category and category != "全部":
        items = [item for item in MENU_ITEMS if item["category"] == category]
    else:
        items = MENU_ITEMS
    return jsonify({"ok": True, "category": category or "全部", "items": items})


@app.route("/api/reservations", methods=["POST"])
def create_reservation():
    payload = request.get_json(silent=True) or {}

    branch_id = str(payload.get("branch", "")).strip()
    date_str = str(payload.get("date", "")).strip()
    time_str = str(payload.get("time", "")).strip()
    name = str(payload.get("name", "")).strip()
    phone = str(payload.get("phone", "")).strip()
    seating = str(payload.get("seating", "皆可")).strip()
    notes = str(payload.get("notes", "")).strip()[:200]

    try:
        guests = int(payload.get("guests", 2))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "用餐人數格式不正確"}), 400

    if not all([branch_id, date_str, time_str, name, phone]):
        return jsonify({"ok": False, "error": "請填寫完整的訂位資訊（門市、日期、時段、姓名、電話）"}), 400

    if guests < 1 or guests > 12:
        return jsonify({"ok": False, "error": "線上訂位人數為 1–12 位，超過請來電預約包廂"}), 400

    branch = next((b for b in BRANCHES if b["id"] == branch_id), None)
    if not branch:
        return jsonify({"ok": False, "error": "找不到選擇的門市"}), 400

    code_suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    booking_code = f"BB-{code_suffix}"

    return jsonify({
        "ok": True,
        "booking_code": booking_code,
        "message": "訂位申請已送出！此為無資料庫展示版，請保留預約編號或致電門市確認。",
        "reservation": {
            "branch": branch["name"],
            "branch_phone": branch["phone"],
            "date": date_str,
            "time": time_str,
            "guests": guests,
            "seating": seating,
            "name": name,
            "phone": phone,
            "notes": notes,
        },
    }), 201


@app.errorhandler(404)
def not_found(_err):
    if request.path.startswith("/api/"):
        return jsonify({"ok": False, "error": "Endpoint not found"}), 404
    return render_template(
        "index.html",
        broths=BROTHS,
        menu_items=MENU_ITEMS,
        categories=CATEGORIES,
        branches=BRANCHES,
    ), 404


@app.errorhandler(500)
def internal_error(_err):
    return jsonify({"ok": False, "error": "Internal server error"}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True)
