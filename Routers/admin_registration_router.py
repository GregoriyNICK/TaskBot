from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from States.admin_verification_states import AdminRegistration
from database import insert_admin
from Utils.admin_utils import (
    save_admin_message,
    admin_answer,
    check_admin_rights
)


router = Router()


@router.message(Command("add_admin"))
async def add_admin_start(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    await state.set_state(AdminRegistration.login)

    await admin_answer(
        message,
        state,
        "Введите логин нового администратора:"
    )


@router.message(AdminRegistration.login)
async def add_admin_login(message: Message, state: FSMContext):
    await save_admin_message(message, state)

    await state.update_data(new_login=message.text)

    await state.set_state(AdminRegistration.password)

    await admin_answer(
        message,
        state,
        "Введите пароль нового администратора:"
    )


@router.message(AdminRegistration.password)
async def add_admin_password(message: Message, state: FSMContext):
    await save_admin_message(message, state)

    data = await state.get_data()

    login = data.get("new_login")
    password = message.text

    result = insert_admin(login, password)

    if result:
        await admin_answer(
            message,
            state,
            "Новый администратор успешно добавлен!"
        )
    else:
        await admin_answer(
            message,
            state,
            "Администратор с таким логином уже существует."
        )

    await state.set_state(None)