from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def main_reply() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="⛏ Майнинг"), KeyboardButton(text="🏦 Банк")],
                  [KeyboardButton(text="🤝 P2P"), KeyboardButton(text="👤 Профиль")]],
        resize_keyboard=True,
    )
