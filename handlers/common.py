from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
import json
import os
from dotenv import load_dotenv

load_dotenv()
ADMIN_ID = int(os.getenv("ADMIN_ID"))

router = Router()

# Загрузка меню
with open("data/menu.json", "r", encoding="utf-8") as f:
    menu_data = json.load(f)

@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "☕ Добро пожаловать в «Диван»!\n\n"
        "📍 Керчь, пл. Ленина, 10\n"
        "🕒 Пн–Чт: 10:00–24:00, Пт–Вс: 10:00–02:00\n\n"
        "Что хотите сделать?",
        reply_markup=get_main_menu()
    )

def get_main_menu():
    from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Забронировать стол"), KeyboardButton(text="Заказать доставку")],
            [KeyboardButton(text="О ресторане"), KeyboardButton(text="Позвать администратора")]
        ],
        resize_keyboard=True
    )

@router.message(F.text == "О ресторане")
async def about(message: Message):
    await message.answer(
        "🌿 «Диван» — уютное место в центре Керчи с авторской кухней и живой музыкой по выходным.\n\n"
        "📱 Телефон: +7 (978) 523-55-55\n"
        "📍 Адрес: пл. Ленина, 10\n"
        "🕒 Режим работы:\n   Пн–Чт: 10:00–24:00\n   Пт–Вс: 10:00–02:00"
    )

@router.message(F.text == "Позвать администратора")
async def call_operator(message: Message):
    await message.bot.send_message(
        ADMIN_ID,
        f"🔔 Новый запрос от @{message.from_user.username} ({message.from_user.id}):\n\n{message.text}"
    )
    await message.answer("💬 Администратор скоро ответит!")