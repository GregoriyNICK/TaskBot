import os
import asyncio
import logging
import sqlite3
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher,F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import (ReplyKeyboardBuilder,
                                    InlineKeyboardBuilder)
from aiogram.fsm.context import FSMContext

load_dotenv()
MY_TOKEN = os.getenv("token")
bot = Bot(token=MY_TOKEN)
dp = Dispatcher()
logging.basicConfig(logging.INFO)

def connect():
    conn = sqlite3.connect("DataBase.db")
    return conn

def create_admins_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

def get_admin_data():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""SELECT login FROM admins""")

    admins = cursor.fetchall()
    return admins

def insert_admin(admin_data):
    conn = connect()
    cursor = conn.cursor()

    if not any(i == admin_data[0] for i in get_admin_data()):
        cursor.execute("""INSERT INTO admins(login, password) VALUES (?, ?)""",
                       admin_data)
        conn.commit()
        conn.close()
        return "Новый админ успешно добавлен"
    else:
        conn.commit()
        conn.close()
        return "Админ с таким именем уже существует. Попробуйте ввести другое имя"


@dp.Message(Command("start"))
async def initial_greeting(message: Message):
    buttons = InlineKeyboardBuilder()
    buttons.button(text="Создать первую задачу", callback_data="first task btn")
    buttons.adjust(2)
    await message.answer("Привет! Я TaskBot - твой персональный помощник для "
                         "управления задачами")
    await message.answer("Хочешь создать первую задачу?",
                         reply_markup=buttons.as_markup())

