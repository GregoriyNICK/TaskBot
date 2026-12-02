from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from States.task_states import TaskCreation
from database import insert_task


router = Router()


@router.message(Command("new_task"))
async def new_task(message: Message, state: FSMContext):
    await state.set_state(TaskCreation.title)

    await message.answer("Введите название задачи:")


@router.message(TaskCreation.title)
async def get_task_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)

    await state.set_state(TaskCreation.description)

    await message.answer("Введите описание задачи:")


@router.message(TaskCreation.description)
async def get_task_description(message: Message, state: FSMContext):
    data = await state.get_data()

    title = data.get("title")
    description = message.text

    insert_task(
        message.from_user.id,
        message.chat.id,
        title,
        description
    )

    await state.clear()

    await message.answer(
        f"Задача «{title}» успешно создана!"
    )
