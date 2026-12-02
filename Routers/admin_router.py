from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from States.admin_verification_states import AdminVerification
from database import check_admin
from Utils.admin_utils import save_admin_message, admin_answer


router = Router()


@router.message(Command("admin_rights"))
async def admin_rights(message: Message, state: FSMContext):
    data = await state.get_data()

    if data.get("is_admin"):
        await message.answer(
            "Вы уже находитесь в режиме администратора."
        )
        return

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

        await admin_answer(
            message,
            state,
            "Доступные команды:\n\n"
            "/add_admin — добавить нового администратора\n"
            "/list_admins — показать список администраторов\n"
            "/my_admin_login — показать свой логин администратора\n"
            "/change_admin_password — сменить пароль администратора\n"
            "/remove_my_admin — удалить свою административную учетную запись\n"
            "/admin_tasks — посмотреть все задачи\n"
            "/admin_add_task — создать задачу пользователю\n"
            "/admin_delete_task — удалить любую задачу\n"
            "/exit_admin — выйти из режима администратора"
        )

    else:
        await admin_answer(
            message,
            state,
            "Неверный логин или пароль."
        )

        await state.clear()
