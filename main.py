import os
import asyncio
import logging

from dotenv import load_dotenv

from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import create_admins_table
from Routers.admin_router import router as admin_router
from Routers.admin_registration_router import router as admin_registration_router
from Routers.admin_management_router import router as admin_management_router
from Routers.admin_password_router import router as admin_password_router

load_dotenv()

MY_TOKEN = os.getenv("token")

bot = Bot(token=MY_TOKEN)
dp = Dispatcher()

logging.basicConfig(level=logging.INFO)

dp.include_router(admin_router)
dp.include_router(admin_registration_router)
dp.include_router(admin_management_router)
dp.include_router(admin_password_router)

@dp.message(Command("start"))
async def initial_greeting(message: Message):
    buttons = InlineKeyboardBuilder()

    buttons.button(
        text="Создать первую задачу",
        callback_data="first task btn"
    )

    buttons.adjust(2)

    await message.answer(
        "Привет! Я TaskBot — твой персональный помощник "
        "для управления задачами"
    )

    await message.answer(
        "Хочешь создать первую задачу?",
        reply_markup=buttons.as_markup()
    )

async def main():
    create_admins_table()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
