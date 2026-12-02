from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import get_user_tasks, delete_all_tasks


router = Router()


@router.message(Command("delete_all_tasks"))
async def delete_all_tasks_command(message: Message):
    tasks = get_user_tasks(message.from_user.id)

    if not tasks:
        await message.answer("У тебя пока нет задач.")
        return

    buttons = InlineKeyboardBuilder()

    buttons.button(
        text="Да, удалить",
        callback_data="delete_all_tasks:yes"
    )

    buttons.button(
        text="Нет, отменить",
        callback_data="delete_all_tasks:no"
    )

    buttons.adjust(2)

    await message.answer(
        f"Ты действительно хочешь удалить все свои задачи?\n"
        f"Количество задач: {len(tasks)}",
        reply_markup=buttons.as_markup()
    )


@router.callback_query(F.data == "delete_all_tasks:yes")
async def confirm_delete_all_tasks(callback: CallbackQuery):
    result = delete_all_tasks(callback.from_user.id)

    await callback.message.edit_text(
        f"Удалено задач: {result}"
    )

    await callback.answer()


@router.callback_query(F.data == "delete_all_tasks:no")
async def cancel_delete_all_tasks(callback: CallbackQuery):
    await callback.message.edit_text(
        "Удаление всех задач отменено."
    )

    await callback.answer()
