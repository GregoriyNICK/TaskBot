from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from States.admin_verification_states import AdminPasswordChange
from database import check_admin, update_admin_password
from Utils.admin_utils import (
    save_admin_message,
    admin_answer,
    check_admin_rights
)


router = Router()


@router.message(Command("change_admin_password"))
async def change_admin_password_start(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    await state.set_state(AdminPasswordChange.old_password)

    await admin_answer(
        message,
        state,
        "Смена пароля начата.\nВведите старый пароль:"
    )


@router.message(AdminPasswordChange.old_password)
async def get_old_admin_password(message: Message, state: FSMContext):
    await save_admin_message(message, state)

    data = await state.get_data()

    login = data.get("login")
    old_password = message.text

    if check_admin(login, old_password):
        await state.set_state(AdminPasswordChange.new_password)

        await admin_answer(
            message,
            state,
            "Введите новый пароль:"
        )

    else:
        await admin_answer(
            message,
            state,
            "Неверно указан старый пароль."
        )

        await state.set_state(None)


@router.message(AdminPasswordChange.new_password)
async def get_new_admin_password(message: Message, state: FSMContext):
    await save_admin_message(message, state)

    data = await state.get_data()

    login = data.get("login")
    new_password = message.text

    result = update_admin_password(login, new_password)

    if result:
        await admin_answer(
            message,
            state,
            "Пароль администратора успешно изменён!"
        )
    else:
        await admin_answer(
            message,
            state,
            "Не удалось изменить пароль."
        )

    await state.set_state(None)
