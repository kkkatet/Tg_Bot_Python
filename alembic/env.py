from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import AsyncEngine # Импортируем AsyncEngine для работы с асинхронным движком

from alembic import context

import os
import sys
import asyncio # Добавляем импорт asyncio для запуска асинхронных операций

# Добавляем корневую директорию вашего проекта в sys.path.
# Это позволит Python найти модуль app.database.models.
sys.path.append(os.getcwd()) 

# Импортируйте вашу Base из файла models.py.
# Убедитесь, что путь к вашему файлу models.py правильный!
from app.database.models import Base 


# это объект Alembic Config, который предоставляет
# доступ к значениям в используемом файле .ini.
config = context.config

# Интерпретируем файл конфигурации для логирования Python.
# Эта строка, по сути, настраивает логгеры.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Здесь добавляется объект MetaData вашей модели
# для поддержки 'autogenerate'.
target_metadata = Base.metadata # УКАЗЫВАЕМ МЕТАДАТУ ВАШЕЙ BASE ЗДЕСЬ!


# Другие значения из конфига, определяемые потребностями env.py,
# могут быть получены:
# my_important_option = config.get_main_option("my_important_option")
# ... и т.д.


def run_migrations_offline() -> None:
    """Запускает миграции в 'офлайн' режиме.

    Это настраивает контекст только с URL,
    а не с Engine, хотя Engine здесь также допустим.
    Пропуская создание Engine, нам даже не нужно, чтобы был доступен DBAPI.

    Вызовы context.execute() здесь выводят заданную строку в
    выходной скрипт.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


# Вспомогательная функция, которая будет фактически выполнять миграции.
# Она будет запускаться в синхронном контексте с помощью connection.run_sync().
def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    context.run_migrations()


async def run_migrations_online() -> None:
    """Запускает миграции в 'онлайн' режиме.

    В этом сценарии нам нужно создать Engine
    и связать соединение с контекстом.

    """
    connectable = config.attributes.get("connection")

    if connectable is None:
        # Создаем АСИНХРОННЫЙ движок, используя URL из alembic.ini.
        # future=True необходимо для SQLAlchemy 2.0.
        configuration_section = config.get_section(config.config_ini_section)
        connectable = engine_from_config(
            configuration_section,
            prefix="sqlalchemy.",
            poolclass=pool.NullPool,
            future=True # Важно для SQLAlchemy 2.0
        )

    # Используем async with для асинхронного соединения и connection.run_sync()
    # для выполнения синхронных операций Alembic в асинхронном контексте.
    async with connectable.connect() as connection:
        await connection