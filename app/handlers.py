from aiogram import F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime, date 

from app.database import requests as db 
import app.keyboards as kb
import app.database.requests as rq 

from app.states import TaskStates, TaskDeleteStates, NoteStates, NoteDeleteStates
from app.database.models import Task, Note
from app.database.requests import get_tasks_by_user, save_task, get_task_by_name, mark_task_as_completed, get_notes_by_user, save_note, get_note_by_name, get_tasks_for_today # <--- ИСПРАВЛЕНИЕ ЗДЕСЬ: Добавил get_tasks_for_today


router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await rq.set_user(message.from_user.id)
    await message.answer('Привет! Я твой личный планировщик. Вот что я умею: ',
                         reply_markup=kb.main)


@router.callback_query(F.data == "cancel_delete")
async def cancel_deletion(callback: CallbackQuery):
    await callback.message.edit_text("Удаление отменено.") 
    await callback.answer()


@router.callback_query(F.data == 'menu')
async def menu(callback: CallbackQuery):
    await callback.answer('Вы вернулись на главную')
    await callback.message.answer(f'Ты снова в главном меню! Каждый шаг к порядку - это шаг к успеху.Давай сделаем сегодняшний день продуктивным!\nЧто будем планировать?',
                                   reply_markup = kb.main)

# Действия с задачами

@router.callback_query(F.data == 'tasks')
async def tasks(callback: CallbackQuery):
    await callback.answer(' ')

    user_id = callback.from_user.id
    tasks_list = await db.get_tasks_by_user(user_id)

    if not tasks_list:
        await callback.message.answer("❌ У вас пока нет активных задач.", reply_markup=kb.tasks)
        return

    for i, task in enumerate(tasks_list, start=1):
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Отметить выполненной", callback_data=f"mark_completed:{task.id}")
            ]
        ])
        await callback.message.answer(
            f"<b>Задача:</b> {task.name}\n"
            f"<b>Дата:</b> {task.date.strftime('%d.%m.%Y')}\n"
            f"<b>Время:</b> {task.time_start.strftime('%H:%M')} - {task.time_over.strftime('%H:%M')}\n"
            f"<b>Описание:</b> {task.description or 'Нет'}",
            reply_markup=keyboard,
            parse_mode="HTML"
        )
    await callback.message.answer("Что ещё хотите сделать?", reply_markup=kb.tasks)


@router.callback_query(F.data == 'add_task')
async def add_task(callback: CallbackQuery, state: FSMContext):
    await callback.answer(' ')
    await callback.message.answer('Добавьте название задачи')
    await state.set_state(TaskStates.name)


@router.message(TaskStates.name)
async def set_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Введите описание задачи:")
    await state.set_state(TaskStates.description)


@router.message(TaskStates.description)
async def set_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("Введите дату задачи (в формате ДД.ММ.ГГГГ):")
    await state.set_state(TaskStates.date)


@router.message(TaskStates.date)
async def set_date(message: Message, state: FSMContext):
    try:
        datetime.strptime(message.text, '%d.%m.%Y').date()
        await state.update_data(date=message.text)
        await message.answer("Введите время начала (в формате 14:00):")
        await state.set_state(TaskStates.time_start)
    except ValueError:
        await message.answer("Неверный формат даты. Пожалуйста, введите дату в формате ДД.ММ.ГГГГ (например, 01.01.2025).")


@router.message(TaskStates.time_start)
async def set_time_start(message: Message, state: FSMContext):
    try:
        datetime.strptime(message.text, '%H:%M').time()
        await state.update_data(time_start=message.text)
        await message.answer("Введите время окончания (в формате 15:30):")
        await state.set_state(TaskStates.time_over)
    except ValueError:
        await message.answer("Неверный формат времени. Пожалуйста, введите время в формате ЧЧ:ММ (например, 14:00).")


@router.message(TaskStates.time_over)
async def set_time_over(message: Message, state: FSMContext):
    try:
        datetime.strptime(message.text, '%H:%M').time()
        await state.update_data(time_over=message.text)
        data = await state.get_data()

        await save_task(user_id=message.from_user.id,
                         name=data['name'],
                         description=data['description'],
                         date=data['date'],
                         time_start=data['time_start'],
                         time_over=data['time_over'])

        await message.answer("Задача успешно добавлена!", reply_markup = kb.main)
        await state.clear()
    except ValueError:
        await message.answer("Неверный формат времени. Пожалуйста, введите время в формате ЧЧ:ММ (например, 15:30).")


@router.callback_query(F.data == 'delete_task')
async def ask_task_name(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Введите название задачи, которую хотите удалить:")
    await state.set_state(TaskDeleteStates.name)
    await callback.answer()


@router.message(TaskDeleteStates.name)
async def confirm_task_deletion(message: Message, state: FSMContext):
    task_name = message.text
    task = await db.get_task_by_name(task_name, message.from_user.id)

    if not task:
        await message.answer("❌ Задача с таким названием не найдена среди активных задач.")
        await state.clear()
        return

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Да", callback_data=f"confirm_delete_name_{task.id}"),
         InlineKeyboardButton(text="❌ Нет", callback_data="cancel_delete")]])
    await message.answer(f"Вы действительно хотите удалить задачу: «{task.name}»?",
                         reply_markup=keyboard)
    await state.clear()


@router.callback_query(F.data.startswith("confirm_delete_name_"))
async def confirm_deletion(callback: CallbackQuery):
    task_id = int(callback.data.split("_")[-1])
    is_deleted = await db.delete_task_by_id(task_id) 

    if is_deleted:
        await callback.message.edit_text("✅ Задача успешно удалена.", reply_markup = kb.main) 
    else:
        await callback.message.edit_text("Не удалось удалить задачу.", reply_markup = kb.main)

    await callback.answer()


@router.callback_query(F.data.startswith("mark_completed:"))
async def handle_mark_task_as_completed(callback_query: CallbackQuery):
    task_id = int(callback_query.data.split(":")[1])
    user_tg_id = callback_query.from_user.id

    is_completed = await db.mark_task_as_completed(task_id, user_tg_id)

    if is_completed:
        await callback_query.message.edit_text(
            "Задача успешно отмечена как выполненная! 🎉",
            reply_markup=None 
        )
    else:
        await callback_query.message.edit_text("Не удалось отметить задачу как выполненную.")

    await callback_query.answer() 


#Действия с заметками

@router.callback_query(F.data == 'notes')
async def notes(callback: CallbackQuery):
    await callback.answer(' ')

    user_id = callback.from_user.id
    notes_list = await db.get_notes_by_user(user_id)

    if not notes_list:
        await callback.message.answer("❌ У вас пока нет заметок.", reply_markup=kb.notes)
        return

    for i, note in enumerate(notes_list, start=1):
        await callback.message.answer(
            f"<b>Задача:</b> {note.name}\n"
            f"<b>Описание:</b> {note.description or 'Нет'}",
            parse_mode="HTML"
        )
    await callback.message.answer("Что ещё хотите сделать?", reply_markup=kb.notes)


@router.callback_query(F.data == 'add_note')
async def add_notes(callback: CallbackQuery, state: FSMContext):
    await callback.answer(' ')
    await callback.message.answer('Добавьте название заметки')
    await state.set_state(NoteStates.name)


@router.message(NoteStates.name)
async def set_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Введите описание заметки:")
    await state.set_state(NoteStates.description)


@router.message(NoteStates.description)
async def set_description(message: Message, state: FSMContext):
    try:
        data = await state.get_data()
        await save_note(user_id=message.from_user.id,
                         name=data['name'],
                         description=message.text )

        await message.answer("Заметка успешно добавлена!", reply_markup = kb.main)
        await state.clear()
    except ValueError:
        await message.answer("ошибка в добавлении")


@router.callback_query(F.data == 'delete_note')
async def ask_note_name(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Введите название заметки, которую хотите удалить:")
    await state.set_state(NoteDeleteStates.name)
    await callback.answer()


@router.message(NoteDeleteStates.name)
async def confirm_note_deletion(message: Message, state: FSMContext):
    note_name = message.text
    note = await db.get_note_by_name(note_name, message.from_user.id)

    if not note:
        await message.answer("❌ Заметка с таким названием не найдена.")
        await state.clear()
        return

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Да", callback_data=f"confirm_delete_note_{note.id}"),
         InlineKeyboardButton(text="❌ Нет", callback_data="cancel_delete")]])
    await message.answer(f"Вы действительно хотите удалить заметку: «{note.name}»?",
                         reply_markup=keyboard)
    await state.clear()


@router.callback_query(F.data.startswith("confirm_delete_note_"))
async def confirm_note_deletion(callback: CallbackQuery):
    try:
        note_id = int(callback.data.split("_")[-1])
    except ValueError:
        await callback.message.edit_text("Ошибка при обработке запроса. Попробуйте снова.", reply_markup=kb.main)
        await callback.answer()
        return

    is_deleted = await db.delete_note_by_id(note_id)

    if is_deleted:
        await callback.message.edit_text("✅ Заметка успешно удалена.", reply_markup=kb.main)
    else:
        await callback.message.edit_text("Не удалось удалить заметку.", reply_markup=kb.main)

    await callback.answer()


#План на сегодня


@router.callback_query(F.data == 'today_plan')
async def today_plan(callback: CallbackQuery):
    await callback.answer(' ')

    user_id = callback.from_user.id
    today_tasks = await db.get_tasks_for_today(user_id) 

    if not today_tasks:
        await callback.message.answer("📝 На сегодня у вас нет запланированных задач. Можете добавить новую!", reply_markup=kb.tasks)
        return

    await callback.message.answer("📅 План на сегодня", parse_mode="HTML")
    for i, task in enumerate(today_tasks, start=1):
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Отметить выполненной", callback_data=f"mark_completed:{task.id}")]
        ])
        await callback.message.answer(
            f"{i}. {task.name}\n"
            f"⏰ Время: {task.time_start.strftime('%H:%M')} - {task.time_over.strftime('%H:%M')}\n"
            f"✍️ Описание: {task.description or 'Нет'}",
            reply_markup=keyboard,
            parse_mode="HTML"
        )
    await callback.message.answer("Отличный план! Что дальше?", reply_markup=kb.tasks)