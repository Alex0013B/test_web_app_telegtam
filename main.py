from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from typing import List
import hmac
import hashlib
import urllib.parse

app = FastAPI()

# -----------------------------
# МОК ДАННЫХ (вместо БД)
# -----------------------------
CATEGORIES = [
    {"id": 1, "name": "Фигурки", "slug": "figures"},
    {"id": 2, "name": "Декор", "slug": "decor"},
    {"id": 3, "name": "Гаджеты", "slug": "gadgets"},
]

MODELS = [
    {
        "id": 1,
        "name": "Робот-пес",
        "description": "Крутая фигурка для печати",
        "image_url": "https://via.placeholder.com/300x200.png?text=Robot+Dog",
        "category_id": 1,
        "downloads": 150,
        "created_at": "2024-04-01",
        "print_time_hours": 2.5,
        "difficulty": "medium"
    },
    {
        "id": 2,
        "name": "Подставка для AirPods",
        "description": "Удобная и стильная",
        "image_url": "https://via.placeholder.com/300x200.png?text=Airtag+Holder",
        "category_id": 3,
        "downloads": 200,
        "created_at": "2024-03-15",
        "print_time_hours": 1.0,
        "difficulty": "easy"
    },
    {
        "id": 3,
        "name": "3D-рамка для фото",
        "description": "Красивый домашний декор",
        "image_url": "https://via.placeholder.com/300x200.png?text=Photo+Frame",
        "category_id": 2,
        "downloads": 95,
        "created_at": "2024-05-10",
        "print_time_hours": 3.0,
        "difficulty": "hard"
    },
]

# -----------------------------
# ПРОВЕРКА TELEGRAM initData
# -----------------------------
def verify_telegram_data(query_string: str) -> dict:
    """
    Проверяет подлинность данных от Telegram.
    Возвращает user, если валидно.
    """
    if not query_string:
        return None

    data = dict(urllib.parse.parse_qsl(query_string))
    if "hash" not in data:
        return None

    hash = data.pop("hash")
    data_pairs = sorted(data.items())
    data_check_string = "\n".join([f"{k}={v}" for k, v in data_pairs])

    # Получи токен бота из https://t.me/BotFather
    # ⚠️ Замени на настоящий токен, когда будешь подключать бота
    BOT_TOKEN = "8264210396:AAHZjoAG3BjbnHGw19LBaAXZ5sVLp40r5Y8"  # фейковый

    secret_key = hashlib.sha256(BOT_TOKEN.encode()).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    if calculated_hash == hash:
        return data.get("user")  # вернёт JSON-строку, парсим ниже
    return None

# -----------------------------
# API ЭНДПОИНТЫ
# -----------------------------
@app.get("/api/categories")
async def get_categories():
    return JSONResponse(CATEGORIES)

@app.get("/api/models/popular")
async def get_popular_models():
    # Сортировка по количеству скачиваний
    sorted_models = sorted(MODELS, key=lambda x: x["downloads"], reverse=True)
    return JSONResponse(sorted_models)

@app.get("/api/user")
async def get_user(request: Request):
    query_string = request.query_params.get("initData", "")
    user_data = verify_telegram_data(query_string)
    if not user_data:
        raise HTTPException(status_code=401, detail="Invalid auth")
    import json
    return JSONResponse(json.loads(user_data))

# -----------------------------
# СТАТИКА: WebApp
# -----------------------------
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/webapp")
async def webapp():
    return JSONResponse(content={"message": "Open /webapp/index.html"}, status_code=200)

# Для простоты: ручной редирект
@app.get("/")
async def root():
    return {"message": "API работает. Открой /webapp/index.html"}

# -----------------------------
# ЗАПУСК: uvicorn main:app --reload
# -----------------------------