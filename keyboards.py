from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

CATEGORIES = [
    ("🚕 Такси", "cat:Такси"),
    ("🍽️ Еда", "cat:Еда"),
    ("🛒 Магазин", "cat:Магазин"),
    ("🎬 Развлечения", "cat:Развлечения"),
    ("💡 Коммуналка", "cat:Коммуналка"),
    ("📱 Связь", "cat:Связь"),
    ("🏥 Здоровье", "cat:Здоровье"),
    ("📚 Учёба", "cat:Учёба"),
]


def categories_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for text, data in CATEGORIES:
        kb.button(text=text, callback_data=data)
    kb.button(text="✍️ Другое", callback_data="cat:other")
    kb.button(text="⬅️ В меню", callback_data="menu:home")
    kb.adjust(2, 2, 2, 2, 1, 1)
    return kb.as_markup()


def main_menu_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="➕ Добавить расход", callback_data="menu:add")
    kb.button(text="📜 История", callback_data="menu:history")
    kb.button(text="📊 Статистика", callback_data="menu:stats")
    kb.button(text="ℹ️ Помощь", callback_data="menu:help")
    kb.adjust(1)
    return kb.as_markup()


def back_to_menu_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="⬅️ В меню", callback_data="menu:home")
    return kb.as_markup()
