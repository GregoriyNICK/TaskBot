import os
import asyncio
import logging

from dotenv import load_dotenv

from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import Command

from database import (
    create_admins_table,
    create_tasks_table,
    get_active_tasks
)

from Routers.admin_router import router as admin_router
from Routers.admin_registration_router import router as admin_registration_router
from Routers.admin_management_router import router as admin_management_router
from Routers.admin_password_router import router as admin_password_router

from Routers.task_creation_router import router as task_creation_router
from Routers.task_execution_router import router as task_execution_router

from Routers.task_list_router import router as task_list_router
from Routers.task_deletion_router import router as task_deletion_router
from Routers.task_delete_all_router import router as task_delete_all_router
from Routers.task_status_router import router as task_status_router
from Routers.task_overdue_router import router as task_overdue_router
from Routers.admin_tasks_router import router as admin_tasks_router

from Utils.task_timer import schedule_task

load_dotenv()

MY_TOKEN = os.getenv("token")

bot = Bot(token=MY_TOKEN)
dp = Dispatcher()

logging.basicConfig(level=logging.INFO)

dp.include_router(admin_router)
dp.include_router(admin_registration_router)
dp.include_router(admin_management_router)
dp.include_router(admin_password_router)
dp.include_router(admin_tasks_router)

dp.include_router(task_creation_router)
dp.include_router(task_execution_router)

dp.include_router(task_list_router)
dp.include_router(task_deletion_router)
dp.include_router(task_delete_all_router)
dp.include_router(task_status_router)
dp.include_router(task_overdue_router)

@dp.message(Command("start"))
async def initial_greeting(message: Message):
    await message.answer(
        "Привет! Я TaskBot — твой персональный помощник "
        "для управления задачами.\n\n"
        "Я помогу тебе создавать задачи, планировать время "
        "и следить за их выполнением."
    )

    await message.answer(
        "Доступные команды:\n\n"
        "/new_task — создать новую задачу\n"
        "/tasks — показать список задач\n"
        "/delete_task — удалить задачу\n"
        "/delete_all_tasks — удалить все задачи\n"
        "/change_task_status — изменить статус задачи\n"
        "/overdue_tasks — показать просроченные задачи\n"
        "/start_task — начать выполнение задачи"
    )


async def main():
    create_admins_table()
    create_tasks_table()

    active_tasks = get_active_tasks()

    for task_id, chat_id, deadline in active_tasks:
        schedule_task(bot, task_id, chat_id, deadline)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
