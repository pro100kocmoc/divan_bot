from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from utils.db import save_booking
import re

router = Router()

class BookingStates(StatesGroup):
    date = State()
    time = State()
    guests = State()
    name = State()
    phone = State()
    notes = State()

@router.message(F.text == "Забронировать стол")
async def book_start(message: Message, state: FSMContext):
    await state.set_state(BookingStates.date)
    await message.answer("📅 На какую дату? (укажите в формате ДД.ММ.ГГГГ, например: 20.01.2026)")

@router.message(BookingStates.date)
async def book_date(message: Message, state: FSMContext):
    if re.match(r"\d{2}\.\d{2}\.\d{4}", message.text):
        await state.update_data(date=message.text)
        await state.set_state(BookingStates.time)
        await message.answer("🕗 Во сколько? (формат ЧЧ:ММ, например: 19:00)")
    else:
        await message.answer("❌ Неверный формат. Попробуйте: 20.01.2026")

@router.message(BookingStates.time)
async def book_time(message: Message, state: FSMContext):
    if re.match(r"\d{1,2}:\d{2}", message.text):
        await state.update_data(time=message.text)
        await state.set_state(BookingStates.guests)
        await message.answer("👥 Сколько гостей?")
    else:
        await message.answer("❌ Неверный формат. Попробуйте: 19:00")

@router.message(BookingStates.guests)
async def book_guests(message: Message, state: FSMContext):
    if message.text.isdigit() and 1 <= int(message.text) <= 20:
        await state.update_data(guests=int(message.text))
        await state.set_state(BookingStates.name)
        await message.answer("👤 Как вас зовут?")
    else:
        await message.answer("❌ Укажите число от 1 до 20.")

@router.message(BookingStates.name)
async def book_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(BookingStates.phone)
    await message.answer("📱 Ваш номер телефона?")

@router.message(BookingStates.phone)
async def book_phone(message: Message, state: FSMContext):
    # Простая валидация
    if re.search(r"[78]\d{10}", re.sub(r"\D", "", message.text)):
        await state.update_data(phone=message.text)
        await state.set_state(BookingStates.notes)
        await message.answer("📝 Пожелания (терраса, детский стул, аллергии и т.д.)? Или напишите «нет».")
    else:
        await message.answer("❌ Пожалуйста, введите корректный номер.")

@router.message(BookingStates.notes)
async def book_notes(message: Message, state: FSMContext):
    await state.update_data(notes=message.text)
    data = await state.get_data()
    data["user_id"] = message.from_user.id

    # Сохраняем
    save_booking(data)

    # Уведомление админу
    from dotenv import load_dotenv
    import os
    load_dotenv()
    await message.bot.send_message(
        int(os.getenv("ADMIN_ID")),
        f"🆕 Новая бронь!\n\n"
        f"Дата: {data['date']} в {data['time']}\n"
        f"Гостей: {data['guests']}\n"
        f"Имя: {data['name']}\n"
        f"Телефон: {data['phone']}\n"
        f"Пожелания: {data['notes']}"
    )

    await message.answer("✅ Отлично! Ваш стол забронирован. До встречи в «Диване»!")
    await state.clear()