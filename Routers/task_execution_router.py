import time

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder

from States.task_states import TaskExecution
from database import (
    get_new_tasks,
    get_task,
    start_task,
    finish_task
)
from Utils.task_timer import schedule_task


router = Router()


@router.message(Command("start_task"))
async def start_task_command(message: Message):
    tasks = get_new_tasks(message.from_user.id)

    if not tasks:
        await message.answer("У тебя пока нет новых задач.")
        return

    buttons = InlineKeyboardBuilder()

    for task in tasks:
        buttons.button(
            text=task[1],
            callback_data=f"start_task:{task[0]}"
        )

    buttons.adjust(1)

    await message.answer(
        "Выбери задачу, которую хочешь выполнить:",
        reply_markup=buttons.as_markup()
    )


@router.callback_query(F.data.startswith("start_task:"))
async def select_task(callback: CallbackQuery, state: FSMContext):
    task_id = int(callback.data.split(":")[1])

    task = get_task(task_id, callback.from_user.id)

    if task is None or task[3] != "new":
        await callback.answer(
            "Эта задача больше недоступна.",
            show_alert=True
        )
        return

    await callback.message.delete()
    await callback.answer()

    await state.update_data(selected_task_id=task_id)
    await state.set_state(TaskExecution.waiting_for_duration)

    await callback.message.answer(
        f"Задача: {task[1]}\n\n"
        f"Описание: {task[2]}\n\n"
        "Сколько минут ты хочешь уделить этой задаче?"
    )


@router.message(TaskExecution.waiting_for_duration)
async def get_task_duration(message: Message, state: FSMContext):
    try:
        minutes = int(message.text)

        if minutes <= 0:
            raise ValueError

    except (ValueError, TypeError):
        await message.answer(
            "Введи положительное количество минут числом."
        )
        return

    data = await state.get_data()

    task_id = data.get("selected_task_id")

    deadline = time.time() + minutes * 60

    result = start_task(
        task_id,
        message.from_user.id,
        deadline
    )

    if not result:
        await state.clear()
        await message.answer("Не удалось начать выполнение задачи.")
        return

    await state.clear()

    schedule_task(
        message.bot,
        task_id,
        message.chat.id,
        deadline
    )

    await message.answer(
        f"Задача начата!\n\n"
        f"Выделенное время: {minutes} мин."
    )


@router.callback_query(F.data.startswith("task_result:"))
async def task_result(callback: CallbackQuery):
    _, result, task_id = callback.data.split(":")
    task_id = int(task_id)

    if result == "done":
        completed = True
    else:
        completed = False

    updated = finish_task(
        task_id,
        callback.from_user.id,
        completed
    )

    if not updated:
        await callback.answer(
            "Не удалось изменить статус задачи.",
            show_alert=True
        )
        return

    if completed:
        text = "Отлично! Задача отмечена как выполненная."
    else:
        text = "Задача отмечена как просроченная."

    await callback.message.edit_text(text)
    await callback.answer()
