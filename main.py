import asyncio
from aiogram import Bot, Dispatcher
from app.database.models import Base, engine 

from app.handlers import router


async def main():
    bot = Bot(token='7698573298:AAGMoUZBJMhjwpbsHMAgYQpVXqNyYDrdjA8')
    dp = Dispatcher()
    dp.include_routers(router)
    await dp.start_polling(bot)




async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)



if __name__ == '__main__':
    try:
        asyncio.run(init_db())
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Бот выключен')