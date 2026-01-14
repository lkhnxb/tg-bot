from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
import aiosqlite
from datetime import date

from database import DB_PATH
from utils import format_sum

router = Router()


def stats_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="📅 Сегодня", callback_data="stats:day")
    kb.button(text="🗓️ Месяц", callback_data="stats:month")
    kb.button(text="🧾 Всё время", callback_data="stats:sum")
    kb.button(text="⬅️ В меню", callback_data="menu:home")
    kb.adjust(2, 1, 1)
    return kb.as_markup()


async def _sum_all(user_id: int) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = ?", (user_id,))
        return int((await cursor.fetchone())[0] or 0)


async def _sum_today(user_id: int) -> int:
    today = date.today().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
            WHERE user_id = ?
              AND DATE(created_at) = ?
            """,
            (user_id, today)
        )
        return int((await cursor.fetchone())[0] or 0)


async def _sum_month(user_id: int) -> int:
    year_month = date.today().strftime("%Y-%m")
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
            WHERE user_id = ?
              AND strftime('%Y-%m', created_at) = ?
            """,
            (user_id, year_month)
        )
        return int((await cursor.fetchone())[0] or 0)


@router.message(Command("stats"))
async def stats_cmd(message: Message):
    await message.answer("Выберите период:", reply_markup=stats_kb())


@router.message(Command("sum"))
async def total_sum(message: Message):
    total = await _sum_all(message.from_user.id)
    await message.answer(f"Общая сумма расходов: {format_sum(total)}")


@router.message(Command("day"))
async def today_sum(message: Message):
    total = await _sum_today(message.from_user.id)
    await message.answer(f"Расходы за сегодня: {format_sum(total)}")


@router.message(Command("month"))
async def month_sum(message: Message):
    total = await _sum_month(message.from_user.id)
    await message.answer(f"Расходы за месяц: {format_sum(total)}")


@router.callback_query(F.data == "menu:stats")
async def stats_from_menu(cb: CallbackQuery):
    await cb.message.answer("Выберите период:", reply_markup=stats_kb())
    await cb.answer()


@router.callback_query(F.data == "stats:sum")
async def cb_sum(cb: CallbackQuery):
    total = await _sum_all(cb.from_user.id)
    await cb.message.answer(f"Общая сумма расходов: {format_sum(total)}", reply_markup=stats_kb())
    await cb.answer()


@router.callback_query(F.data == "stats:day")
async def cb_day(cb: CallbackQuery):
    total = await _sum_today(cb.from_user.id)
    await cb.message.answer(f"Расходы за сегодня: {format_sum(total)}", reply_markup=stats_kb())
    await cb.answer()


@router.callback_query(F.data == "stats:month")
async def cb_month(cb: CallbackQuery):
    total = await _sum_month(cb.from_user.id)
    await cb.message.answer(f"Расходы за месяц: {format_sum(total)}", reply_markup=stats_kb())
    await cb.answer()
