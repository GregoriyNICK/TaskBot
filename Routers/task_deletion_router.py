from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import get_user_tasks, delete_task


router = Router()


@router.message(Command("delete_task"))
async def delete_task_command(message: Message):
    tasks = get_user_tasks(message.from_user.id)

    if not tasks:
        await message.answer("У тебя пока нет задач для удаления.")
        return

    buttons = InlineKeyboardBuilder()

    for task in tasks:
        buttons.button(
            text=task[1],
            callback_data=f"delete_task:{task[0]}"
        )

    buttons.adjust(1)

    await message.answer(
        "Выбери задачу, которую хочешь удалить:",
        reply_markup=buttons.as_markup()
    )


@router.callback_query(F.data.startswith("delete_task:"))
async def select_task_for_deletion(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[1])

    result = delete_task(task_id, callback.from_user.id)

    await callback.message.delete()
    await callback.answer()

    if result:
        await callback.message.answer(
            "Задача успешно удалена!"
        )
    else:
        await callback.message.answer(
            "Не удалось удалить задачу."
        )
