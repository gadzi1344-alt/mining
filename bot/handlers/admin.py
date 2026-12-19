"""Админ-панель (inline): статистика, выдача баланса, промокоды, бан, рассылка."""
import asyncio
from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.handlers.common import fmt
from bot.keyboards.inline import admin_menu
from bot.services import admin_service, promo_service
from bot.services.errors import GameError

router = Router()
router.message.filter(lambda m: m.from_user and m.from_user.id in settings.admin_id_list)
router.callback_query.filter(lambda c: c.from_user and c.from_user.id in settings.admin_id_list)


class AdminState(StatesGroup):
    waiting = State()


HINTS = {
    "give": "💰 Отправьте: <code>telegram_id сумма</code>\nПример: <code>123456789 500</code> (минус — списать)",
    "promo": "🎟 Отправьте: <code>КОД тип значение лимит [доп]</code>\nТипы: coins, gems, boost, device\n"
             "• <code>NY2027 coins 500 100</code>\n• <code>GEMS gems 20 50</code>\n"
             "• <code>BOOST boost 50 10 3</code> (+50% на 3 ч)\n• <code>PHONE device 0 5 phone</code>",
    "ban": "🚫 Отправьте: <code>telegram_id</code> или <code>telegram_id unban</code>",
    "cast": "📣 Отправьте текст рассылки (HTML разрешён).",
}


@router.message(Command("admin"))
async def admin(message: Message) -> None:
    await message.answer("🛠 <b>Админ-панель</b>", reply_markup=admin_menu())


@router.callback_query(F.data == "adm:stats")
async def stats(call: CallbackQuery, session: AsyncSession) -> None:
    st = await admin_service.stats(session)
    await call.message.answer(
        f"📊 <b>Статистика</b>\nПользователей: <b>{st['users']}</b>\nЗабанено: <b>{st['banned']}</b>\n"
        f"Майнят сейчас: <b>{st['running']}</b>\nМонет в экономике: <b>{fmt(st['coins'])}</b>\nВсего намайнено: <b>{fmt(st['mined'])}</b>")
    await call.answer()


@router.callback_query(F.data.in_({"adm:give", "adm:promo", "adm:ban", "adm:cast"}))
async def ask(call: CallbackQuery, state: FSMContext) -> None:
    action = call.data.split(":")[1]
    await state.set_state(AdminState.waiting)
    await state.update_data(action=action)
    await call.message.answer(HINTS[action] + "\n\n/cancel — отмена")
    await call.answer()


@router.message(AdminState.waiting, F.text)
async def handle(message: Message, state: FSMContext, session: AsyncSession, bot: Bot) -> None:
    action = (await state.get_data()).get("action")
    parts = (message.text or "").split()
    await state.clear()
    try:
        if action == "give":
            who = await admin_service.give(session, int(parts[0]), int(parts[1]))
            await message.answer(f"✅ Готово: {escape(who)}, {parts[1]} монет")
        elif action == "promo":
            p = await promo_service.create(session, parts[0], parts[1].lower(), int(parts[2]), int(parts[3]), parts[4] if len(parts) > 4 else None)
            await message.answer(f"✅ Промокод <code>{p.code}</code> создан ({p.kind}, лимит {p.max_uses})")
        elif action == "ban":
            unban = len(parts) > 1 and parts[1].lower() == "unban"
            await admin_service.set_ban(session, int(parts[0]), not unban)
            await message.answer("✅ Пользователь разбанен" if unban else "✅ Пользователь забанен")
        elif action == "cast":
            ids = await admin_service.all_telegram_ids(session)
            ok = 0
            for tg_id in ids:
                try:
                    await bot.send_message(tg_id, message.text or "")
                    ok += 1
                except Exception:
                    pass
                await asyncio.sleep(0.05)   # не упираемся в лимиты Telegram
            await message.answer(f"📣 Доставлено: {ok} из {len(ids)}")
    except GameError as e:
        await session.rollback()
        await message.answer(f"❌ {e.message}")
    except (IndexError, ValueError):
        await session.rollback()
        await message.answer("❌ Неверный формат. Нажмите кнопку в /admin и посмотрите пример.")
