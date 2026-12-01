import os
import asyncio
import logging
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher,F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import (ReplyKeyboardBuilder,
                                    InlineKeyboardBuilder)

load_dotenv()
MY_TOKEN = os.getenv("token")
bot = Bot(token=MY_TOKEN)
dp = Dispatcher()
logging.basicConfig(logging.INFO)

@dp.Message(Command("start"))
async def initial_greeting(message: Message):
    buttons = InlineKeyboardBuilder()
    buttons.button(text="Создать первую задачу", callback_data="first task btn")
    buttons.adjust(2)
    await message.answer("Привет! Я TaskBot - твой персональный помощник для "
                         "управления задачами")
    await message.answer("Хочешь создать первую задачу?",
                         reply_markup=buttons.as_markup())

@dp.Message(Command("admin_rights"))
async def admin_rights(message: Message):
