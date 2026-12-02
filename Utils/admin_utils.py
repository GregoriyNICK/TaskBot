from aiogram.types import Message
from aiogram.fsm.context import FSMContext


async def save_admin_message(message: Message, state: FSMContext):
    data = await state.get_data()

    messages = data.get("admin_messages", [])
    messages.append(message.message_id)

    await state.update_data(admin_messages=messages)


async def admin_answer(message: Message, state: FSMContext, text: str):
    sent_message = await message.answer(text)

    await save_admin_message(sent_message, state)


async def check_admin_rights(message: Message, state: FSMContext):
    data = await state.get_data()

    if not data.get("is_admin"):
        await message.answer("У вас нет прав администратора.")
        return False

    return True
