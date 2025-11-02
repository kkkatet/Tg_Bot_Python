from datetime import datetime, date # Добавил импорт date
from sqlalchemy import select, delete, update 


from .models import User, Task, Note
from .session import async_session_maker


async def set_user(tg_id: int):
    async with async_session_maker() as session: 
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if not user:
            session.add(User(tg_id=tg_id))
            await session.commit()

#задания



async def get_tasks_by_user(user_id: int):
    async with async_session_maker() as session:
        internal_user_id = await session.scalar(select(User.id).where(User.tg_id == user_id))

        if not internal_user_id:
            return []

        result = await session.execute(
            select(Task)
            .where(Task.user_id == internal_user_id, Task.completed == False) 
            .order_by(Task.date, Task.time_start) 
        )
        return result.scalars().all()


async def save_task(user_id: int, name: str, description: str, date: str, time_start: str, time_over: str):
    async with async_session_maker() as session:
        try:
            user = await session.scalar(select(User).where(User.tg_id == user_id))
            if not user:
                print(f"Пользователь с tg_id {user_id} не найден. Создаем нового.")
                user = User(tg_id=user_id)
                session.add(user)
                await session.flush() 

            try:
                date_obj = datetime.strptime(date, '%d.%m.%Y').date()
                time_start_obj = datetime.strptime(time_start, '%H:%M').time()
                time_over_obj = datetime.strptime(time_over, '%H:%M').time()
            except ValueError as e:
                print(f"Ошибка формата даты/времени: {e}. Убедитесь, что формат ДД.ММ.ГГГГ и ЧЧ:ММ.")
                return

            new_task = Task(
                user_id=user.id,
                name=name,
                description=description,
                date=date_obj,
                time_start=time_start_obj,
                time_over=time_over_obj,
                completed=False 
            )
            session.add(new_task)
            await session.commit()
            print(f"Задача '{name}' для пользователя {user_id} успешно сохранена.")

        except Exception as e:
            print(f"Произошла непредвиденная ошибка при сохранении задачи: {e}")
            await session.rollback()


async def get_task_by_name(name: str, user_id: int):
    async with async_session_maker() as session:
        result = await session.execute(
            select(Task)
            .join(User, Task.user_id == User.id)
            .where(Task.name == name, User.tg_id == user_id, Task.completed == False) 
        )
        return result.scalar_one_or_none()


async def delete_task_by_id(task_id: int) -> bool:
    async with async_session_maker() as session:
        task_to_delete = await session.scalar(select(Task).where(Task.id == task_id))

        if task_to_delete:
            await session.delete(task_to_delete)
            await session.commit()
            return True

        return False


async def mark_task_as_completed(task_id: int, user_tg_id: int) -> bool:
    async with async_session_maker() as session:
        user = await session.scalar(select(User).where(User.tg_id == user_tg_id))
        if not user:
            return False

        task = await session.scalar(
            select(Task).where(Task.id == task_id, Task.user_id == user.id)
        )

        if task:
            task.completed = True
            await session.commit()
            await session.refresh(task) 
            return True
        return False


# Заметки

async def get_notes_by_user(user_id: int):
    async with async_session_maker() as session:
        internal_user_id = await session.scalar(select(User.id).where(User.tg_id == user_id))

        if not internal_user_id:
            return []

        result = await session.execute(
            select(Note)
            .where(Note.user_id == internal_user_id) 
        )
        return result.scalars().all()


async def save_note(user_id: int, name: str, description: str):
    async with async_session_maker() as session:
        try:
            user = await session.scalar(select(User).where(User.tg_id == user_id))
            if not user:
                print(f"Пользователь с tg_id {user_id} не найден. Создаем нового.")
                user = User(tg_id=user_id)
                session.add(user)
                await session.flush() 

            new_note = Note(
                user_id=user.id,
                name=name,
                description=description,
            )
            session.add(new_note)
            await session.commit()
            print(f"Задача '{name}' для пользователя {user_id} успешно сохранена.")

        except Exception as e:
            print(f"Произошла непредвиденная ошибка при сохранении задачи: {e}")
            await session.rollback()


async def get_note_by_name(name: str, user_id: int):
    async with async_session_maker() as session:
        result = await session.execute(
            select(Note)
            .join(User, Note.user_id == User.id)
            .where(Note.name == name, User.tg_id == user_id) 
        )
        return result.scalar_one_or_none()


async def delete_note_by_id(note_id: int) -> bool:
    async with async_session_maker() as session:
        note_to_delete = await session.scalar(select(Note).where(Note.id == note_id))
        if note_to_delete:
            await session.delete(note_to_delete)
            await session.commit()
            return True

        return False



#Плана на сегодня
async def get_tasks_for_today(tg_user_id: int) -> list[Task]:
    async with async_session_maker() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_user_id))
        if not user:
            return [] 

        today = date.today() 
        tasks_result = await session.execute(
            select(Task)
            .where(
                Task.user_id == user.id,
                Task.date == today,          
                Task.completed == False      
            )
            .order_by(Task.time_start) 
        )
        return tasks_result.scalars().all()
