
from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from database import get_overdue_tasks


router = Router()


@router.message(Command("overdue_tasks"))
async def show_overdue_tasks(message: Message):
    tasks = get_overdue_tasks(message.from_user.id)

    if not tasks:
        await message.answer("У тебя нет просроченных задач!")
        return

    text = "Список просроченных задач:\n\n"

    for task in tasks:
        task_id = task[0]
        title = task[1]
        description = task[2]

        text += (
            f"№{task_id}\n"
            f"Название: {title}\n"
            f"Описание: {description}\n\n"
        )

    await message.answer(text)
