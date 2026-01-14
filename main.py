import asyncio
import os
from aiogram import Bot, Dispatcher
from fastapi import FastAPI
import uvicorn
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

# FastAPI приложение для Render
app = FastAPI()

@app.on_event("startup")
async def on_startup():
    init_db()
    # Запускаем polling в фоне
    asyncio.create_task(dp.start_polling(bot))

@app.get("/health")
async def health_check():
    return {"status": "ok"}

# Точка входа для локального запуска
if __name__ == "__main__":
    port = int(os.getenv("PORT", 10000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
