from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.user import User
from bot.services import promo_service
from bot.services.errors import GameError

router = Router()


class PromoState(StatesGroup):
    waiting = State()


async def _activate(message: Message, user: User, session: AsyncSession, code: str) -> None:
    try:
        result = await promo_service.activate(session, user, code)
        await message.answer(f"🎁 Промокод активирован: <b>{result}</b>")
    except GameError as e:
        await session.rollback()   # отменяем частичные изменения
        await message.answer(f"❌ {e.message}")


@router.callback_query(F.data == "menu:promo")
async def cb_promo(call: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(PromoState.waiting)
    await call.message.answer("🎁 Отправьте промокод одним сообщением (или /cancel).")
    await call.answer()


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Отменено.")


@router.message(Command("promo"))
async def cmd_promo(message: Message, command: CommandObject, user: User, session: AsyncSession, state: FSMContext) -> None:
    if not command.args:
        await state.set_state(PromoState.waiting)
        return await message.answer("🎁 Отправьте промокод одним сообщением (или /cancel).")
    await _activate(message, user, session, command.args)


@router.message(PromoState.waiting, F.text)
async def got_code(message: Message, user: User, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    await _activate(message, user, session, message.text or "")
