from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import delete_admin, get_admins
from Utils.admin_utils import (
    save_admin_message,
    admin_answer,
    check_admin_rights
)


router = Router()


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
        await callback.answer(
            "У вас нет прав администратора.",
            show_alert=True
        )
        return

    await callback.message.edit_text(
        "Удаление административной учетной записи отменено."
    )

    await callback.answer()
