from aiogram.fsm.state import State, StatesGroup


class TaskCreation(StatesGroup):
    title = State()
    description = State()


class TaskExecution(StatesGroup):
    waiting_for_duration = State()
