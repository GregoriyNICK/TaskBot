from aiogram.fsm.state import State, StatesGroup


class TaskCreation(StatesGroup):
    title = State()
    description = State()


class TaskExecution(StatesGroup):
    waiting_for_duration = State()


class AdminTaskCreation(StatesGroup):
    user_id = State()
    title = State()
    description = State()


class AdminTaskDeletion(StatesGroup):
    task_id = State()
