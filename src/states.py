from aiogram.fsm.state import State, StatesGroup

class AddBirthday(StatesGroup):
    name = State()
    date = State()
