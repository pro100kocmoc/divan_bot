# web.py
import os
from fastapi import FastAPI
import asyncio
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from handlers import common, booking, delivery
from utils.db import init_db

load_dotenv()

# Инициализация бота
bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher()
dp.include_router(common.router)
dp.include_router(booking.router)
dp.include_router(delivery.router)

# FastAPI приложение
app = FastAPI()

@app.on_event("startup")
async def on_startup():
    init_db()
    # Запускаем Telegram-бота в фоне
    asyncio.create_task(dp.start_polling(bot))

@app.get("/health")
async def health():
    return {"status": "ok", "service": "divan_bot"}

# Не нужно uvicorn.run() здесь — Render сам его вызовет