import aiosqlite
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime

from keyboards import back_to_menu_kb
from database import DB_PATH
from utils import format_sum

router = Router()

PAGE_SIZE = 10


def history_kb(offset: int, has_more: bool) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    if has_more:
        kb.button(text="Показать ещё", callback_data=f"history:more:{offset}")
    kb.button(text="🗑 Очистить историю", callback_data="history:clear")
    kb.button(text="⬅️ В меню", callback_data="menu:home")
    kb.adjust(1)
    return kb.as_markup()


async def fetch_history(user_id: int, offset: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT amount, category, created_at
            FROM expenses
            WHERE user_id = ?
            ORDER BY datetime(created_at) DESC
            LIMIT ? OFFSET ?
            """,
            (user_id, PAGE_SIZE + 1, offset)  # +1 чтобы понять, есть ли ещё записи
        )
        rows = await cursor.fetchall()

    has_more = len(rows) > PAGE_SIZE
    rows = rows[:PAGE_SIZE]
    return rows, has_more


def _parse_dt(value) -> datetime:
    s = str(value)
    # SQLite CURRENT_TIMESTAMP обычно: "YYYY-MM-DD HH:MM:SS"
    # datetime.fromisoformat понимает и пробел тоже
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        # запасной вариант
        return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def format_history(rows, offset: int) -> str:
    if not rows:
        return "История пуста. Добавьте первый расход через меню или /add."

    lines = []
    for i, (amount, category, created_at) in enumerate(rows, start=offset + 1):
        dt_obj = _parse_dt(created_at)
        dt = dt_obj.strftime("%d.%m.%y")  # 13.01.26
        lines.append(f"{i}) {dt} — {format_sum(int(amount))} — {category}")

    return "Последние расходы:\n" + "\n".join(lines)


@router.message(Command("history"))
async def history_cmd(message: Message):
    offset = 0
    rows, has_more = await fetch_history(message.from_user.id, offset)
    text = format_history(rows, offset)
    await message.answer(text, reply_markup=history_kb(offset + PAGE_SIZE, has_more))


@router.callback_query(F.data == "menu:history")
async def history_from_menu(cb: CallbackQuery):
    offset = 0
    rows, has_more = await fetch_history(cb.from_user.id, offset)
    text = format_history(rows, offset)
    await cb.message.answer(text, reply_markup=history_kb(offset + PAGE_SIZE, has_more))
    await cb.answer()


@router.callback_query(F.data.startswith("history:more:"))
async def history_more(cb: CallbackQuery):
    try:
        offset = int(cb.data.split(":")[-1])
    except ValueError:
        await cb.message.answer("Ошибка пагинации. Откройте историю заново.", reply_markup=back_to_menu_kb())
        await cb.answer()
        return

    rows, has_more = await fetch_history(cb.from_user.id, offset)
    text = format_history(rows, offset)
    await cb.message.answer(text, reply_markup=history_kb(offset + PAGE_SIZE, has_more))
    await cb.answer()


@router.callback_query(F.data == "history:clear")
async def history_clear_confirm(cb: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Да, очистить", callback_data="history:clear_yes")
    kb.button(text="❌ Отмена", callback_data="history:clear_no")
    kb.button(text="⬅️ В меню", callback_data="menu:home")
    kb.adjust(1)

    await cb.message.answer(
        "Вы уверены, что хотите полностью удалить историю расходов?",
        reply_markup=kb.as_markup()
    )
    await cb.answer()


@router.callback_query(F.data == "history:clear_yes")
async def history_clear_yes(cb: CallbackQuery):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM expenses WHERE user_id = ?", (cb.from_user.id,))
        await db.commit()

    await cb.message.answer("История расходов полностью очищена.", reply_markup=back_to_menu_kb())
    await cb.answer()


@router.callback_query(F.data == "history:clear_no")
async def history_clear_no(cb: CallbackQuery):
    await cb.message.answer("Очистка истории отменена.", reply_markup=back_to_menu_kb())
    await cb.answer()
