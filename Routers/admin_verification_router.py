import sqlite3

from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from aiogram.fsm.context import FSMContext
from States.admin_verification_states import AdminVerification
from main import get_admin_data

router = Router()

@dp.message(Command("admin_rights"))
async def admin_rights(message: Message, state: FSMContext):
    admin_data = []
    await message.answer("Введите логин админа")
    if not any(i == )
    await state.set_state(AdminVerification.login)
    await