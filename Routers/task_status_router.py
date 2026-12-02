
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import get_user_tasks, update_task_status
from Utils.task_timer import cancel_task_timer


router = Router()


@router.message(Command("change_task_status"))
async def change_task_status_command(message: Message):
    tasks = get_user_tasks(message.from_user.id)

    if not tasks:
        await message.answer("У тебя пока нет задач.")
        return

    buttons = InlineKeyboardBuilder()

    for task in tasks:
        buttons.button(
            text=task[1],
            callback_data=f"change_status:{task[0]}"
        )

    buttons.adjust(1)

    await message.answer(
        "Выбери задачу, статус которой хочешь изменить:",
        reply_markup=buttons.as_markup()
    )


@router.callback_query(F.data.startswith("change_status:"))
async def select_task_status(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[1])

    buttons = InlineKeyboardBuilder()

    buttons.button(
        text="Выполнена",
        callback_data=f"set_status:completed:{task_id}"
    )

    buttons.button(
        text="Просрочена",
        callback_data=f"set_status:overdue:{task_id}"
    )

    buttons.adjust(2)

    await callback.message.edit_text(
        "Выбери новый статус задачи:",
        reply_markup=buttons.as_markup()
    )

    await callback.answer()


@router.callback_query(F.data.startswith("set_status:"))
async def set_task_status(callback: CallbackQuery):
    _, status, task_id = callback.data.split(":")
    task_id = int(task_id)

    if status not in ["completed", "overdue"]:
        await callback.answer(
            "Неизвестный статус.",
            show_alert=True
        )
        return

    result = update_task_status(
        task_id,
        callback.from_user.id,
        status
    )

    if not result:
        await callback.answer(
            "Не удалось изменить статус.",
            show_alert=True
        )
        return

    cancel_task_timer(task_id)

    if status == "completed":
        text = "Задача отмечена как выполненная!"
    else:
        text = "Задача отмечена как просроченная!"

    await callback.message.edit_text(text)
    await callback.answer()
