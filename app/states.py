from aiogram.fsm.state import State, StatesGroup


class TaskStates(StatesGroup):
    name = State()
    description = State()
    date = State()
    time_start = State()
    time_over = State()

class TaskDeleteStates(StatesGroup):
    name = State()

class NoteStates(StatesGroup):
    name = State()
    description = State()

class NoteDeleteStates(StatesGroup):
    name = State()
