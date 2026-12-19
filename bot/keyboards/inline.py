from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.keyboards.webapp import webapp_button


def main_menu() -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    wb = webapp_button()
    if wb:
        rows.append([wb])
    rows += [
        [InlineKeyboardButton(text="👤 Профиль", callback_data="menu:profile"),
         InlineKeyboardButton(text="🏆 Топ", callback_data="menu:top")],
        [InlineKeyboardButton(text="👥 Рефералы", callback_data="menu:refs"),
         InlineKeyboardButton(text="🎁 Промокод", callback_data="menu:promo")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def top_tabs() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Баланс", callback_data="top:balance"),
        InlineKeyboardButton(text="Намайнено", callback_data="top:mined"),
        InlineKeyboardButton(text="Рефералы", callback_data="top:referrals"),
    ]])


def mining_menu(state: str) -> InlineKeyboardMarkup:
    label = {"idle": "⛏ Запустить майнинг", "running": "🔄 Обновить", "ready": "💰 Забрать награду"}[state]
    rows = [[InlineKeyboardButton(text=label, callback_data="mining:action")]]
    wb = webapp_button()
    if wb:
        rows.append([wb])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика", callback_data="adm:stats")],
        [InlineKeyboardButton(text="💰 Выдать баланс", callback_data="adm:give"),
         InlineKeyboardButton(text="🎟 Создать промокод", callback_data="adm:promo")],
        [InlineKeyboardButton(text="🚫 Бан / разбан", callback_data="adm:ban"),
         InlineKeyboardButton(text="📣 Рассылка", callback_data="adm:cast")],
    ])
