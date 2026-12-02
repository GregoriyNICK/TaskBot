
from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder

from States.admin_verification_states import (
    AdminVerification,
    AdminRegistration,
    AdminPasswordChange
)

from database import (
    check_admin,
    insert_admin,
    delete_admin,
    get_admins,
    update_admin_password
)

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


@router.message(Command("remove_my_admin"))
async def remove_my_admin_start(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    buttons = InlineKeyboardBuilder()

    buttons.button(
        text="Да",
        callback_data="remove_admin_yes"
    )

    buttons.button(
        text="Нет",
        callback_data="remove_admin_no"
    )

    buttons.adjust(2)

    sent_message = await message.answer(
        "Вы точно хотите удалить административную учетную запись?",
        reply_markup=buttons.as_markup()
    )

    await save_admin_message(sent_message, state)



@router.callback_query(lambda callback: callback.data == "remove_admin_yes")
async def remove_admin_yes(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    if not data.get("is_admin"):
        await callback.answer(
            "У вас нет прав администратора.",
            show_alert=True
        )
        return

    login = data.get("login")
    messages = data.get("admin_messages", [])

    result = delete_admin(login)

    if result:
        for message_id in reversed(messages):
            try:
                await callback.bot.delete_message(
                    chat_id=callback.message.chat.id,
                    message_id=message_id
                )
            except Exception:
                pass

        await state.clear()

        await callback.answer()
        await callback.message.answer(
            "Ваша административная учетная запись удалена."
        )

    else:
        await callback.answer(
            "Не удалось удалить административную учетную запись.",
            show_alert=True
        )



@router.callback_query(lambda callback: callback.data == "remove_admin_no")
async def remove_admin_no(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    if not data.get("is_admin"):
        await callback.answer("У вас нет прав администратора.", show_alert=True)
        return

    await callback.message.edit_text(
        "Удаление административной учетной записи отменено."
    )

    await callback.answer()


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
            "/exit_admin — выйти из режима администратора\n"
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

@router.message(Command("list_admins"))
async def list_admins(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    admins = get_admins()

    if admins:
        text = "Список администраторов:\n\n"

        for admin in admins:
            text += f"• {admin[0]}\n"

    else:
        text = "Список администраторов пуст."

    await admin_answer(message, state, text)

@router.message(Command("my_admin_login"))
async def my_admin_login(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    data = await state.get_data()
    login = data.get("login")

    await admin_answer(
        message,
        state,
        f"Ваш логин администратора: {login}"
    )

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

@router.message()
async def save_other_admin_messages(message: Message, state: FSMContext):
    data = await state.get_data()

    if data.get("is_admin"):
        await save_admin_message(message, state)

