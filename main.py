import os
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from handlers import common, booking, delivery

load_dotenv()
bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher()
dp.include_router(common.router)
dp.include_router(booking.router)
dp.include_router(delivery.router)
