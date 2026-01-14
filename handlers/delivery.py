from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import json
import re
from utils.db import save_order

router = Router()

with open("data/menu.json", "r", encoding="utf-8") as f:
    menu_data = json.load(f)

class DeliveryStates(StatesGroup):
    choosing_category = State()
    choosing_item = State()
    confirming_order = State()
    name = State()
    phone = State()
    address = State()

def get_cart_text(cart):
    if not cart:
        return "Ваша корзина пуста."
    text = "🛒 Ваш заказ:\n"
    total = 0
    for item in cart:
        text += f"- {item['name']} x{item['qty']} — {item['price'] * item['qty']} ₽\n"
        total += item['price'] * item['qty']
    text += f"\nИтого: {total} ₽"
    return text, total

@router.message(F.text == "Заказать доставку")
async def delivery_start(message: Message, state: FSMContext):
    await state.set_state(DeliveryStates.choosing_category)
    buttons = [[InlineKeyboardButton(text=cat["name"], callback_data=f"cat_{i}")] for i, cat in enumerate(menu_data["categories"])]
    buttons.append([InlineKeyboardButton(text="➡️ Перейти к оформлению", callback_data="checkout")])
    await message.answer("Выберите категорию:", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))

# ... (обработка выбора категории, блюд, корзины — упрощённо)

# Для MVP можно сделать проще: пользователь пишет "хочу маргариту", а ты вручную обрабатываешь.
# Но если хочешь полноценную корзину — дай знать, добавлю.

# Временно: сразу перейдём к оформлению
@router.callback_query(F.data == "checkout")
async def checkout_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(DeliveryStates.name)
    await callback.message.answer("👤 Как вас зовут?")
    await callback.answer()

@router.message(DeliveryStates.name)
async def order_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(DeliveryStates.phone)
    await message.answer("📱 Ваш номер телефона?")

@router.message(DeliveryStates.phone)
async def order_phone(message: Message, state: FSMContext):
    if re.search(r"[78]\d{10}", re.sub(r"\D", "", message.text)):
        await state.update_data(phone=message.text)
        await state.set_state(DeliveryStates.address)
        await message.answer("🏠 Адрес доставки?")
    else:
        await message.answer("❌ Неверный номер.")

@router.message(DeliveryStates.address)
async def order_address(message: Message, state: FSMContext):
    data = await state.get_data()
    data["address"] = message.text
    data["user_id"] = message.from_user.id
    data["items"] = [{"name": "Заказ через бота", "qty": 1, "price": 0}]  # упрощение
    data["total"] = 0  # в MVP клиент уточняет сумму по телефону

    save_order(data)

    from dotenv import load_dotenv
    import os
    load_dotenv()
    await message.bot.send_message(
        int(os.getenv("ADMIN_ID")),
        f"🚚 Новый заказ на доставку!\n\n"
        f"Имя: {data['name']}\n"
        f"Телефон: {data['phone']}\n"
        f"Адрес: {data['address']}\n"
        f"Уточните детали по телефону!"
    )

    await message.answer("✅ Заказ принят! С вами свяжутся для подтверждения и уточнения суммы.")
    await state.clear()