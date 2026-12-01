from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from States.admin_verification_states import (
    AdminVerification,
    AdminRegistration
)

from database import check_admin, insert_admin

router = Router()


async def save_admin_message(message: Message, state: FSMContext):
    data = await state.get_data()

    messages = data.get("admin_messages", [])
    messages.append(message.message_id)

    await state.update_data(admin_messages=messages)


async def admin_answer(message: Message, state: FSMContext, text: str):
    sent_message = await message.answer(text)

    await save_admin_message(sent_message, state)


async def check_admin_rights(message: Message, state: FSMContext):
    data = await state.get_data()

    if not data.get("is_admin"):
        await message.answer("У вас нет прав администратора.")
        return False

    return True


@router.message(Command("admin_rights"))
async def admin_rights(message: Message, state: FSMContext):
    await state.clear()
    await state.update_data(admin_messages=[])

    await save_admin_message(message, state)

    await state.set_state(AdminVerification.login)

    await admin_answer(
        message,
        state,
        "Введите логин администратора:"
    )


@router.message(Command("exit_admin"))
async def exit_admin(message: Message, state: FSMContext):
    data = await state.get_data()

    if not data.get("is_admin"):
        await message.answer(
            "Вы не находитесь в режиме администратора."
        )
        return

    await save_admin_message(message, state)

    data = await state.get_data()
    messages = data.get("admin_messages", [])

    for message_id in reversed(messages):
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=message_id
            )
        except Exception:
            pass

    await state.clear()

    await message.answer(
        "Вы вышли из режима администратора."
    )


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


@router.message(AdminVerification.login)
async def get_admin_login(message: Message, state: FSMContext):
    await save_admin_message(message, state)

    await state.update_data(login=message.text)

    await state.set_state(AdminVerification.password)

    await admin_answer(
        message,
        state,
        "Введите пароль администратора:"
    )


@router.message(AdminVerification.password)
async def get_admin_password(message: Message, state: FSMContext):
    await save_admin_message(message, state)

    data = await state.get_data()

    login = data.get("login")
    password = message.text

    if check_admin(login, password):
        await state.set_state(None)
        await state.update_data(is_admin=True)

        await admin_answer(
            message,
            state,
            "Вы успешно вошли в режим администратора!"
        )

    else:
        await admin_answer(
            message,
            state,
            "Неверный логин или пароль."
        )

        await state.clear()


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


@router.message()
async def save_other_admin_messages(message: Message, state: FSMContext):
    data = await state.get_data()

    if data.get("is_admin"):
        await save_admin_message(message, state)
