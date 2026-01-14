from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from keyboards import main_menu_kb

router = Router()

MENU_TEXT = "Меню учёта расходов:"


@router.message(Command("start"))
async def start_cmd(message: Message):
    await message.answer(MENU_TEXT, reply_markup=main_menu_kb())


@router.message(Command("menu"))
async def menu_cmd(message: Message):
    await message.answer("Меню:", reply_markup=main_menu_kb())


@router.callback_query(F.data == "menu:home")
async def menu_home(cb: CallbackQuery):
    await cb.message.answer("Меню:", reply_markup=main_menu_kb())
    await cb.answer()


@router.callback_query(F.data == "menu:help")
async def menu_help(cb: CallbackQuery):
    await cb.message.answer(
        "ℹ️ Помощь\n\n"
        "Этот бот помогает вести учёт расходов.\n\n"
        "Как пользоваться:\n"
        "➕ Добавить расход — введите сумму и выберите категорию.\n"
        "📜 История — последние расходы с датами.\n"
        "📊 Статистика — расходы за сегодня/месяц/всё время.\n\n"
        "Команды:\n"
        "/start — открыть меню\n"
        "/menu — меню\n"
        "/add — добавить расход текстом\n"
        "/history — история расходов\n"
        "/sum — сумма за всё время\n"
        "/day — за сегодня\n"
        "/month — за месяц\n",
        reply_markup=main_menu_kb()
    )
    await cb.answer()
