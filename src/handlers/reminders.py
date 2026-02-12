from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime, timedelta
import re
from src.database import db
from src.keyboards import (
    get_quick_times_keyboard, get_recurring_keyboard,
    get_reminder_actions_keyboard, get_reminder_list_keyboard,
    get_main_keyboard, get_cancel_keyboard
)
from src.utils import parse_datetime
from config import MESSAGES, TIMEZONE
import pytz

router = Router()
tz = pytz.timezone(TIMEZONE)


class ReminderStates(StatesGroup):
    """Состояния для создания напоминания"""
    waiting_for_text = State()
    waiting_for_time = State()
    waiting_for_recurring = State()
    waiting_for_custom_time = State()
    waiting_for_edit_time = State()


@router.message(Command("reminder"))
@router.message(F.text == "⏰ Создать напоминание")
async def cmd_reminder(message: Message, state: FSMContext):
    """Начало создания напоминания"""
    await state.set_state(ReminderStates.waiting_for_text)
    await message.answer(
        "📝 <b>Создание нового напоминания</b>\n\n"
        "Напишите текст напоминания:",
        parse_mode='HTML',
        reply_markup=get_cancel_keyboard()
    )


@router.message(ReminderStates.waiting_for_text)
async def process_reminder_text(message: Message, state: FSMContext):
    """Обработка текста напоминания"""
    if not message.text or len(message.text) > 200:
        await message.answer(
            "❌ Текст должен быть от 1 до 200 символов. Попробуйте еще раз:",
            reply_markup=get_cancel_keyboard()
        )
        return

    await state.update_data(text=message.text)
    await state.set_state(ReminderStates.waiting_for_time)

    await message.answer(
        "⏰ <b>Когда напомнить?</b>\n\n"
        "Выберите время или напишите свой вариант:\n\n"
        "📌 <b>Примеры:</b>\n"
        "• 15:30 - сегодня\n"
        "• 19:45 25.12 - 25 декабря\n"
        "• завтра 10:00 - завтра\n"
        "• через 2 часа - через 2 часа\n"
        "• понедельник 14:00 - следующий понедельник",
        parse_mode='HTML',
        reply_markup=get_quick_times_keyboard()
    )


@router.callback_query(F.data.startswith("quicktime_"))
async def quick_time_callback(callback: CallbackQuery, state: FSMContext):
    """Обработка быстрого выбора времени"""
    time_str = callback.data.replace("quicktime_", "")

    try:
        remind_at = datetime.strptime(time_str, "%d.%m.%Y %H:%M")
        remind_at = tz.localize(remind_at)

        await state.update_data(remind_at=remind_at)
        await state.set_state(ReminderStates.waiting_for_recurring)

        await callback.message.edit_text(
            "🔄 <b>Повторять напоминание?</b>",
            parse_mode='HTML',
            reply_markup=get_recurring_keyboard()
        )

    except Exception as e:
        await callback.message.edit_text(
            "❌ Неверный формат времени. Попробуйте еще раз:"
        )


@router.callback_query(F.data == "custom_time")
async def custom_time_callback(callback: CallbackQuery, state: FSMContext):
    """Обработка ручного ввода времени"""
    await state.set_state(ReminderStates.waiting_for_custom_time)
    await callback.message.edit_text(
        "⌨️ Введите дату и время в любом формате:\n\n"
        "Например: <b>завтра 14:30</b> или <b>25.12 19:00</b>",
        parse_mode='HTML',
        reply_markup=get_cancel_keyboard()
    )


@router.message(ReminderStates.waiting_for_custom_time)
async def process_custom_time(message: Message, state: FSMContext):
    """Обработка ручного ввода времени"""
    try:
        remind_at = parse_datetime(message.text)

        if remind_at < datetime.now(tz):
            await message.answer(
                "❌ Время не может быть в прошлом!\n"
                "Попробуйте еще раз:",
                reply_markup=get_cancel_keyboard()
            )
            return

        await state.update_data(remind_at=remind_at)
        await state.set_state(ReminderStates.waiting_for_recurring)

        await message.answer(
            "🔄 <b>Повторять напоминание?</b>",
            parse_mode='HTML',
            reply_markup=get_recurring_keyboard()
        )

    except ValueError as e:
        await message.answer(
            f"❌ {str(e)}\n"
            "Попробуйте еще раз:",
            reply_markup=get_cancel_keyboard()
        )


@router.callback_query(F.data.startswith("recurring_"))
async def recurring_callback(callback: CallbackQuery, state: FSMContext):
    """Обработка выбора периодичности"""
    recurring_type = callback.data.replace("recurring_", "")

    data = await state.get_data()
    text = data.get('text')
    remind_at = data.get('remind_at')
    user_id = callback.from_user.id

    recurring = None if recurring_type == "none" else recurring_type

    reminder_id = await db.add_reminder(
        user_id=user_id,
        text=text,
        remind_at=remind_at,
        recurring=recurring
    )

    time_str = remind_at.strftime("%d.%m.%Y в %H:%M")

    await callback.message.edit_text(
        MESSAGES['reminder_created'].format(text=text, time=time_str),
        parse_mode='HTML'
    )

    await callback.message.answer(
        "📋 Что дальше?",
        reply_markup=get_main_keyboard()
    )

    await state.clear()


@router.message(Command("myreminders"))
@router.message(F.text == "📋 Мои напоминания")
async def cmd_my_reminders(message: Message):
    """Показать список напоминаний"""
    user_id = message.from_user.id
    reminders = await db.get_user_reminders(user_id)

    if not reminders:
        await message.answer(
            MESSAGES['no_reminders'],
            reply_markup=get_main_keyboard()
        )
        return

    reminders.sort(key=lambda x: x['remind_at'])

    text = "📋 <b>Ваши активные напоминания</b>\n\n"

    for i, reminder in enumerate(reminders[:10], 1):
        remind_at = datetime.fromisoformat(reminder['remind_at'])
        time_str = remind_at.strftime("%d.%m.%Y %H:%M")

        if remind_at < datetime.now(tz) + timedelta(hours=1):
            icon = "🔔"
        else:
            icon = "⏰"

        text += f"{icon} {i}. <b>{reminder['text']}</b>\n"
        text += f"   🕐 {time_str}\n"

        if reminder['recurring']:
            text += f"   🔄 Каждый {reminder['recurring']}\n"

        text += "\n"

    if len(reminders) > 10:
        text += f"...и еще {len(reminders) - 10} напоминаний\n\n"

    text += "Нажмите на напоминание чтобы управлять им"

    await message.answer(
        text,
        parse_mode='HTML',
        reply_markup=get_reminder_list_keyboard(reminders, 0, (len(reminders) - 1) // 5 + 1)
    )


@router.callback_query(F.data.startswith("view_"))
async def view_reminder_callback(callback: CallbackQuery):
    """Просмотр конкретного напоминания"""
    reminder_id = int(callback.data.replace("view_", ""))
    reminder = await db.get_reminder(reminder_id)

    if not reminder:
        await callback.answer("❌ Напоминание не найдено!")
        return

    remind_at = datetime.fromisoformat(reminder['remind_at'])
    created_at = datetime.fromisoformat(reminder['created_at'])

    text = f"📌 <b>{reminder['text']}</b>\n\n"
    text += f"⏰ Время: {remind_at.strftime('%d.%m.%Y в %H:%M')}\n"
    text += f"📅 Создано: {created_at.strftime('%d.%m.%Y %H:%M')}\n"

    if reminder['recurring']:
        text += f"🔄 Повтор: {reminder['recurring']}\n"

    if reminder['notified']:
        text += "✅ Уже отправлено\n"

    await callback.message.edit_text(
        text,
        parse_mode='HTML',
        reply_markup=get_reminder_actions_keyboard(reminder_id)
    )


@router.callback_query(F.data.startswith("delete_"))
async def delete_reminder_callback(callback: CallbackQuery):
    """Удаление напоминания"""
    reminder_id = int(callback.data.replace("delete_", ""))

    success = await db.delete_reminder(reminder_id)

    if success:
        await callback.answer("✅ Напоминание удалено!")
        await callback.message.edit_text(
            MESSAGES['reminder_deleted'],
            reply_markup=get_main_keyboard()
        )
    else:
        await callback.answer("❌ Ошибка при удалении!")


@router.callback_query(F.data.startswith("complete_"))
async def complete_reminder_callback(callback: CallbackQuery):
    """Отметить напоминание как выполненное"""
    reminder_id = int(callback.data.replace("complete_", ""))

    await db.complete_reminder(reminder_id)

    await callback.answer("✅ Отлично!")
    await callback.message.edit_text(
        MESSAGES['reminder_completed'],
        reply_markup=get_main_keyboard()
    )


@router.callback_query(F.data.startswith("snooze_"))
async def snooze_reminder_callback(callback: CallbackQuery):
    """Отложить напоминание"""
    parts = callback.data.split('_')
    reminder_id = int(parts[1])
    minutes = int(parts[2])

    reminder = await db.get_reminder(reminder_id)

    if not reminder:
        await callback.answer("❌ Напоминание не найдено!")
        return

    current_time = datetime.fromisoformat(reminder['remind_at'])
    new_time = current_time + timedelta(minutes=minutes)

    await db.delete_reminder(reminder_id)  # Удаляем старое
    await db.add_reminder(
        user_id=reminder['user_id'],
        text=reminder['text'],
        remind_at=new_time,
        recurring=reminder['recurring']
    )

    await callback.answer(f"⏰ Напоминание отложено на {minutes} мин")
    await callback.message.edit_text(
        f"⏰ Напоминание отложено до {new_time.strftime('%H:%M %d.%m')}",
        reply_markup=get_main_keyboard()
    )


@router.callback_query(F.data.startswith("page_"))
async def page_reminders_callback(callback: CallbackQuery):
    """Пагинация списка напоминаний"""
    page = int(callback.data.replace("page_", ""))
    user_id = callback.from_user.id

    reminders = await db.get_user_reminders(user_id)
    total_pages = (len(reminders) - 1) // 5 + 1

    start_idx = page * 5
    end_idx = start_idx + 5
    page_reminders = reminders[start_idx:end_idx]

    text = "📋 <b>Ваши активные напоминания</b>\n\n"

    for i, reminder in enumerate(page_reminders, start_idx + 1):
        remind_at = datetime.fromisoformat(reminder['remind_at'])
        time_str = remind_at.strftime("%d.%m.%Y %H:%M")
        text += f"{i}. <b>{reminder['text'][:30]}</b>...\n   🕐 {time_str}\n\n"

    await callback.message.edit_text(
        text,
        parse_mode='HTML',
        reply_markup=get_reminder_list_keyboard(reminders, page, total_pages)
    )


@router.callback_query(F.data == "back_to_reminders")
async def back_to_reminders_callback(callback: CallbackQuery):
    """Возврат к списку напоминаний"""
    await cmd_my_reminders(callback.message)
    await callback.answer()