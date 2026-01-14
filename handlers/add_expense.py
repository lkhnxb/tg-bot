from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
import aiosqlite

from keyboards import back_to_menu_kb, categories_kb
from database import DB_PATH
from utils import format_sum

router = Router()


class AddExpense(StatesGroup):
    waiting_for_amount = State()
    waiting_for_category = State()
    waiting_for_custom_category = State()


def add_again_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="➕ Добавить ещё", callback_data="menu:add")
    kb.button(text="⬅️ В меню", callback_data="menu:home")
    kb.adjust(1)
    return kb.as_markup()


@router.callback_query(F.data == "menu:add")
async def add_from_menu(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(AddExpense.waiting_for_amount)
    await cb.message.answer(
        "Введите сумму (только число).\nПример: 30000 или 30.000",
        reply_markup=back_to_menu_kb()
    )
    await cb.answer()


@router.message(AddExpense.waiting_for_amount)
async def amount_entered(message: Message, state: FSMContext):
    text = (message.text or "").strip()

    # Разрешим формат 30.000 / 30 000 / 30,000
    normalized = text.replace(" ", "").replace(".", "").replace(",", "")
    if not normalized.isdigit():
        await message.answer("Сумма должна быть числом. Пример: 30000")
        return

    amount = int(normalized)
    if amount <= 0:
        await message.answer("Сумма должна быть больше нуля.")
        return

    await state.update_data(amount=amount)
    await state.set_state(AddExpense.waiting_for_category)

    await message.answer("Выберите категорию:", reply_markup=categories_kb())


@router.callback_query(AddExpense.waiting_for_category, F.data.startswith("cat:"))
async def category_chosen(cb: CallbackQuery, state: FSMContext):
    data = cb.data  # cat:Еда или cat:other

    if data == "cat:other":
        await state.set_state(AddExpense.waiting_for_custom_category)
        await cb.message.answer(
            "Введите название категории текстом.\nПример: Кофе",
            reply_markup=back_to_menu_kb()
        )
        await cb.answer()
        return

    category = data.split(":", 1)[1].strip()

    sdata = await state.get_data()
    amount = sdata.get("amount")
    if amount is None:
        await state.clear()
        await cb.message.answer(
            "Сессия сброшена. Нажмите «Добавить расход» ещё раз.",
            reply_markup=add_again_kb()
        )
        await cb.answer()
        return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO expenses (user_id, amount, category) VALUES (?, ?, ?)",
            (cb.from_user.id, amount, category)
        )
        await db.commit()

    await state.clear()
    await cb.message.answer(
        f"Добавлено: {format_sum(amount)} — {category}",
        reply_markup=add_again_kb()
    )
    await cb.answer()


@router.message(AddExpense.waiting_for_custom_category)
async def custom_category_entered(message: Message, state: FSMContext):
    category = (message.text or "").strip()
    if not category:
        await message.answer("Категория не может быть пустой. Пример: Кофе")
        return
    if len(category) > 50:
        await message.answer("Слишком длинное название категории (до 50 символов).")
        return

    sdata = await state.get_data()
    amount = sdata.get("amount")
    if amount is None:
        await state.clear()
        await message.answer(
            "Сессия сброшена. Нажмите «Добавить расход» ещё раз.",
            reply_markup=add_again_kb()
        )
        return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO expenses (user_id, amount, category) VALUES (?, ?, ?)",
            (message.from_user.id, amount, category)
        )
        await db.commit()

    await state.clear()
    await message.answer(
        f"Добавлено: {format_sum(amount)} — {category}",
        reply_markup=add_again_kb()
    )


@router.message(Command("add"))
async def add_cmd(message: Message):
    # Формат: /add 30000 такси
    parts = (message.text or "").split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("Формат: /add сумма категория\nНапример: /add 30000 такси")
        return

    normalized = parts[1].replace(" ", "").replace(".", "").replace(",", "")
    if not normalized.isdigit():
        await message.answer("Сумма должна быть числом.")
        return

    amount = int(normalized)
    category = parts[2].strip()

    if amount <= 0:
        await message.answer("Сумма должна быть больше нуля.")
        return
    if not category:
        await message.answer("Категория не может быть пустой.")
        return
    if len(category) > 50:
        await message.answer("Слишком длинное название категории (до 50 символов).")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO expenses (user_id, amount, category) VALUES (?, ?, ?)",
            (message.from_user.id, amount, category)
        )
        await db.commit()

    await message.answer(f"Добавлено: {format_sum(amount)} — {category}")
