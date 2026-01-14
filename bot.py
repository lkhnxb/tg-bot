import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from config import TOKEN
from database import init_db
from handlers import start, add_expense, stats, history


async def main():
    await init_db()

    bot = Bot(token=TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    dp.include_router(start.router)
    dp.include_router(add_expense.router)
    dp.include_router(stats.router)
    dp.include_router(history.router)

    await bot.set_my_commands([
        BotCommand(command="start", description="Запуск бота"),
        BotCommand(command="menu", description="Открыть меню"),
        BotCommand(command="add", description="Добавить расход (командой)"),
        BotCommand(command="sum", description="Общая сумма расходов"),
        BotCommand(command="day", description="Расходы за сегодня"),
        BotCommand(command="month", description="Расходы за месяц"),
        BotCommand(command="stats", description="Статистика (кнопки)"),
        BotCommand(command="history", description="Последние расходы"),
    ])

    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен.")
