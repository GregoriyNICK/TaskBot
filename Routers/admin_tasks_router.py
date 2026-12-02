
from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from States.task_states import AdminTaskCreation, AdminTaskDeletion
from database import (
    get_all_tasks,
    insert_task,
    delete_task_by_id
)
from Utils.admin_utils import (
    check_admin_rights,
    save_admin_message,
    admin_answer
)
from Utils.task_timer import cancel_task_timer


router = Router()


@router.message(Command("admin_tasks"))
async def admin_tasks(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    tasks = get_all_tasks()

    if not tasks:
        await admin_answer(
            message,
            state,
            "В базе данных пока нет задач."
        )
        return

    statuses = {
        "new": "Новая",
        "in_progress": "Выполняется",
        "awaiting_result": "Ожидает результата",
        "completed": "Выполнена",
        "overdue": "Просрочена"
    }

    text = "Все задачи пользователей:\n\n"

    for task in tasks:
        task_id = task[0]
        user_id = task[1]
        title = task[2]
        description = task[3]
        status = statuses.get(task[4], "Неизвестный статус")

        task_text = (
            f"ID задачи: {task_id}\n"
            f"ID пользователя: {user_id}\n"
            f"Название: {title}\n"
            f"Описание: {description}\n"
            f"Статус: {status}\n\n"
        )

        if len(text) + len(task_text) > 3500:
            await admin_answer(message, state, text)
            text = ""

        text += task_text

    if text:
        await admin_answer(message, state, text)


@router.message(Command("admin_add_task"))
async def admin_add_task(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    await state.set_state(AdminTaskCreation.user_id)

    await admin_answer(
        message,
        state,
        "Введи Telegram ID пользователя, для которого создаётся задача:"
    )


@router.message(AdminTaskCreation.user_id)
async def get_target_user_id(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    try:
        user_id = int(message.text)

        if user_id <= 0:
            raise ValueError

    except (ValueError, TypeError):
        await admin_answer(
            message,
            state,
            "Введи корректный Telegram ID числом."
        )
        return

    await state.update_data(target_user_id=user_id)

    await state.set_state(AdminTaskCreation.title)

    await admin_answer(
        message,
        state,
        "Введи название задачи:"
    )


@router.message(AdminTaskCreation.title)
async def get_admin_task_title(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    await state.update_data(title=message.text)

    await state.set_state(AdminTaskCreation.description)

    await admin_answer(
        message,
        state,
        "Введи описание задачи:"
    )


@router.message(AdminTaskCreation.description)
async def get_admin_task_description(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    data = await state.get_data()

    user_id = data.get("target_user_id")
    title = data.get("title")
    description = message.text

    insert_task(
        user_id,
        user_id,
        title,
        description
    )

    await state.set_state(None)

    await admin_answer(
        message,
        state,
        f"Задача успешно создана!\n\n"
        f"Пользователь: {user_id}\n"
        f"Название: {title}"
    )


@router.message(Command("admin_delete_task"))
async def admin_delete_task(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    await state.set_state(AdminTaskDeletion.task_id)

    await admin_answer(
        message,
        state,
        "Введи ID задачи, которую нужно удалить:"
    )


@router.message(AdminTaskDeletion.task_id)
async def get_admin_task_id(message: Message, state: FSMContext):
    if not await check_admin_rights(message, state):
        return

    await save_admin_message(message, state)

    try:
        task_id = int(message.text)

        if task_id <= 0:
            raise ValueError

    except (ValueError, TypeError):
        await admin_answer(
            message,
            state,
            "Введи корректный ID задачи числом."
        )
        return

    result = delete_task_by_id(task_id)

    if result:
        cancel_task_timer(task_id)

        await admin_answer(
            message,
            state,
            f"Задача №{task_id} успешно удалена."
        )
    else:
        await admin_answer(
            message,
            state,
            f"Задача №{task_id} не найдена."
        )

    await state.set_state(None)
