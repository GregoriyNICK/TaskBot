
from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from database import get_user_tasks


router = Router()


@router.message(Command("tasks"))
async def show_tasks(message: Message):
    tasks = get_user_tasks(message.from_user.id)

    if not tasks:
        await message.answer("У тебя пока нет задач.")
        return

    text = "Список твоих задач:\n\n"

    statuses = {
        "new": "Новая",
        "in_progress": "Выполняется",
        "awaiting_result": "Ожидает результата",
        "completed": "Выполнена",
        "overdue": "Просрочена"
    }

    for task in tasks:
        task_id = task[0]
        title = task[1]
        description = task[2]
        status = statuses.get(task[3], "Неизвестный статус")

        text += (
            f"№{task_id}\n"
            f"Название: {title}\n"
            f"Описание: {description}\n"
            f"Статус: {status}\n\n"
        )

    await message.answer(text)
