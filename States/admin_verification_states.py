from aiogram.fsm.states import State, StatesGroup

class AdminVerification(StatesGroup):
    login = State()
    password = State()