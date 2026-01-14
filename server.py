import os
from fastapi import FastAPI
import asyncio
from main import bot, dp  # импортируем бота из main.py
from utils.db import init_db

init_db()
app = FastAPI()

@app.on_event("startup")
async def start_bot():
    asyncio.create_task(dp.start_polling(bot))

@app.get("/health")
def health():
    return {"status": "ok"}