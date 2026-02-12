from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from src.database import db
from src.keyboards import get_main_keyboard
from config import MESSAGES, BOT_NAME, BOT_VERSION

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    user = message.from_user

    await db.add_user(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )

    welcome_text = (
        f"👋 <b>Привет, {user.first_name}!</b>\n\n"
        f"Я {BOT_NAME} - помогу тебе ничего не забыть!\n\n"
        f"<b>Мои возможности:</b>\n"
        f"⏰ Создавать напоминания\n"
        f"📋 Просматривать список напоминаний\n"
        f"🔄 Устанавливать повторяющиеся напоминания\n"
        f"⚙️ Настраивать время уведомлений\n\n"
        f"<b>Версия:</b> {BOT_VERSION}\n"
        f"<b>Часовой пояс:</b> {user.language_code if user.language_code else 'ru'}\n\n"
        f"Нажми /help чтобы узнать подробнее"
    )

    await message.answer(
        welcome_text,
        parse_mode='HTML',
        reply_markup=get_main_keyboard()
    )


@router.message(Command("help"))
@router.message(F.text == "❓ Помощь")
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    await message.answer(
        MESSAGES['help'],
        parse_mode='HTML',
        reply_markup=get_main_keyboard()
    )


@router.message(Command("cancel"))
@router.message(F.text == "❌ Отмена")
async def cmd_cancel(message: Message, state: FSMContext):
    """Отмена текущего действия"""
    current_state = await state.get_state()
    if current_state is None:
        await message.answer(
            "❌ Нет активного действия",
            reply_markup=get_main_keyboard()
        )
        return

    await state.clear()
    await message.answer(
        "✅ Действие отменено",
        reply_markup=get_main_keyboard()
    )


@router.callback_query(F.data == "cancel")
async def cancel_callback(callback: CallbackQuery, state: FSMContext):
    """Отмена через callback"""
    await state.clear()
    await callback.message.edit_text(
        "✅ Действие отменено"
    )
    await callback.message.answer(
        "📋 Главное меню",
        reply_markup=get_main_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "back")
async def back_callback(callback: CallbackQuery, state: FSMContext):
    """Возврат назад"""
    await state.clear()
    await callback.message.edit_text(
        "🔙 Возврат в главное меню"
    )
    await callback.message.answer(
        "📋 Главное меню",
        reply_markup=get_main_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "back_to_main")
async def back_to_main_callback(callback: CallbackQuery, state: FSMContext):
    """Возврат в главное меню"""
    await state.clear()
    await callback.message.delete()
    await callback.message.answer(
        "📋 Главное меню",
        reply_markup=get_main_keyboard()
    )
    await callback.answer()