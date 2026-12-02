from aiogram.fsm.state import State, StatesGroup

class AdminVerification(StatesGroup):
    login = State()
    password = State()

class AdminRegistration(StatesGroup):
    login = State()
    password = State()

class AdminPasswordChange(StatesGroup):
    old_password = State()
    new_password = State()
