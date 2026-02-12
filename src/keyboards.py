from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime, timedelta


def get_main_keyboard():
    """Основная клавиатура"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⏰ Создать напоминание")],
            [KeyboardButton(text="📋 Мои напоминания")],
            [KeyboardButton(text="⚙️ Настройки"), KeyboardButton(text="❓ Помощь")]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_reminder_actions_keyboard(reminder_id: int):
    """Клавиатура для действий с напоминанием"""
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(text="✅ Выполнено", callback_data=f"complete_{reminder_id}"),
        InlineKeyboardButton(text="🗑 Удалить", callback_data=f"delete_{reminder_id}")
    )

    builder.row(
        InlineKeyboardButton(text="⏰ Отложить на 5 мин", callback_data=f"snooze_{reminder_id}_5"),
        InlineKeyboardButton(text="⏰ Отложить на 15 мин", callback_data=f"snooze_{reminder_id}_15")
    )

    builder.row(
        InlineKeyboardButton(text="↩️ Назад", callback_data="back_to_reminders")
    )

    return builder.as_markup()


def get_quick_times_keyboard():
    """Клавиатура для быстрого выбора времени"""
    builder = InlineKeyboardBuilder()

    now = datetime.now()

    times = [
        ("через 5 мин", now + timedelta(minutes=5)),
        ("через 15 мин", now + timedelta(minutes=15)),
        ("через 30 мин", now + timedelta(minutes=30)),
        ("через 1 час", now + timedelta(hours=1)),
        ("через 2 часа", now + timedelta(hours=2)),
        ("завтра 9:00", now.replace(hour=9, minute=0) + timedelta(days=1)),
        ("завтра 14:00", now.replace(hour=14, minute=0) + timedelta(days=1)),
        ("понедельник 9:00", now + timedelta(days=(7 - now.weekday()) % 7))
    ]

    for text, time in times:
        time_str = time.strftime("%d.%m.%Y %H:%M")
        builder.row(
            InlineKeyboardButton(text=text, callback_data=f"quicktime_{time_str}")
        )

    builder.row(
        InlineKeyboardButton(text="✏️ Свое время", callback_data="custom_time")
    )

    return builder.as_markup()


def get_recurring_keyboard():
    """Клавиатура для периодичности"""
    builder = InlineKeyboardBuilder()

    periods = [
        ("🔄 Каждый день", "daily"),
        ("📅 Каждую неделю", "weekly"),
        ("📆 Каждый месяц", "monthly"),
        ("🎯 Без повторения", "none")
    ]

    for text, value in periods:
        builder.row(
            InlineKeyboardButton(text=text, callback_data=f"recurring_{value}")
        )

    return builder.as_markup()


def get_settings_keyboard():
    """Клавиатура настроек"""
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(text="⏰ Время по умолчанию", callback_data="set_default_time"),
        InlineKeyboardButton(text="🔔 Напоминать за", callback_data="set_remind_before")
    )

    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_main")
    )

    return builder.as_markup()


def get_reminder_list_keyboard(reminders: list, page: int = 0, total_pages: int = 1):
    """Клавиатура для списка напоминаний"""
    builder = InlineKeyboardBuilder()

    for reminder in reminders[:5]:  # Показываем по 5 напоминаний
        remind_at = datetime.fromisoformat(reminder['remind_at'])
        time_str = remind_at.strftime("%d.%m %H:%M")

        text = f"{time_str} - {reminder['text'][:20]}..."
        builder.row(
            InlineKeyboardButton(text=text, callback_data=f"view_{reminder['id']}")
        )

    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton(text="◀️", callback_data=f"page_{page - 1}"))
    if page < total_pages - 1:
        nav_buttons.append(InlineKeyboardButton(text="▶️", callback_data=f"page_{page + 1}"))

    if nav_buttons:
        builder.row(*nav_buttons)

    builder.row(
        InlineKeyboardButton(text="🔙 Главное меню", callback_data="back_to_main")
    )

    return builder.as_markup()


def get_cancel_keyboard():
    """Клавиатура отмены"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")
    )
    return builder.as_markup()


def get_back_keyboard():
    """Клавиатура возврата"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data="back")
    )
    return builder.as_markup()