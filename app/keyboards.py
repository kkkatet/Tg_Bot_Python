from aiogram.types import (ReplyKeyboardMarkup, KeyboardButton, 
                           InlineKeyboardMarkup, InlineKeyboardButton)
from aiogram.utils.keyboard import InlineKeyboardBuilder


main = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Мои задачи", callback_data="tasks"),
                                             InlineKeyboardButton(text="Мои заметки", callback_data="notes")],
                                             [InlineKeyboardButton(text="План на сегодня", callback_data="today_plan")]],
                            resize_keyboard = True)    


tasks = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Добавить задачу", callback_data="add_task"),
                                             InlineKeyboardButton(text="Удалить задачу", callback_data="delete_task")],
                                             [InlineKeyboardButton(text="На главную", callback_data="menu")]],
                            resize_keyboard = True)    


notes = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Добавить заметку", callback_data="add_note"),
                                             InlineKeyboardButton(text="Удалить заметку", callback_data="delete_note")],
                                             [InlineKeyboardButton(text="На главную", callback_data="menu")]],
                            resize_keyboard = True)


plan = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Сегодняшние задачи", callback_data="today_tasks")], 
                                             [InlineKeyboardButton(text="Мои заметки", callback_data="notes")],
                                             [InlineKeyboardButton(text="На главную", callback_data="menu")]])  