from datetime import datetime, timedelta
import re
from typing import Optional
import pytz
from config import TIMEZONE

tz = pytz.timezone(TIMEZONE)


def parse_datetime(text: str) -> Optional[datetime]:

    text = text.lower().strip()
    now = datetime.now(tz)

    match = re.match(r'^(\d{1,2}):(\d{2})$', text)
    if match:
        hour, minute = int(match.group(1)), int(match.group(2))
        result = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if result < now:
            result += timedelta(days=1)
        return result

    match = re.match(r'^(\d{1,2}):(\d{2})\s+(\d{1,2})\.(\d{1,2})$', text)
    if match:
        hour, minute, day, month = map(int, match.groups())
        year = now.year
        if month < now.month:
            year += 1
        try:
            result = datetime(year, month, day, hour, minute, tzinfo=tz)
            if result < now:
                result = result.replace(year=result.year + 1)
            return result
        except ValueError:
            pass

    match = re.match(r'^завтра\s+(\d{1,2}):(\d{2})$', text)
    if match:
        hour, minute = int(match.group(1)), int(match.group(2))
        result = now.replace(hour=hour, minute=minute, second=0, microsecond=0) + timedelta(days=1)
        return result

    match = re.match(r'^через\s+(\d+)\s*(час|мин|минут|часов|ч|м)$', text)
    if match:
        value = int(match.group(1))
        unit = match.group(2)

        if unit.startswith('ч'):
            delta = timedelta(hours=value)
        else:
            delta = timedelta(minutes=value)

        return now + delta

    days = {
        'понедельник': 0, 'вторник': 1, 'среда': 2,
        'четверг': 3, 'пятница': 4, 'суббота': 5, 'воскресенье': 6
    }

    for day_name, day_num in days.items():
        match = re.match(f'^{day_name}\\s+(\\d{{1,2}}):(\\d{{2}})$', text)
        if match:
            hour, minute = int(match.group(1)), int(match.group(2))
            days_ahead = day_num - now.weekday()
            if days_ahead <= 0:
                days_ahead += 7
            result = now.replace(hour=hour, minute=minute, second=0, microsecond=0) + timedelta(days=days_ahead)
            return result

    raise ValueError("Не удалось распознать время. Пожалуйста, используйте один из форматов:\n"
                     "• 15:30\n• 19:45 25.12\n• завтра 10:00\n• через 2 часа\n• понедельник 14:00")


def format_reminder_time(dt: datetime) -> str:
    """Форматирование времени для отображения"""
    now = datetime.now(tz)

    if dt.date() == now.date():
        return f"сегодня в {dt.strftime('%H:%M')}"
    elif dt.date() == (now + timedelta(days=1)).date():
        return f"завтра в {dt.strftime('%H:%M')}"
    else:
        return dt.strftime('%d.%m.%Y в %H:%M')


def get_time_until(dt: datetime) -> str:
    """Получение времени до напоминания"""
    delta = dt - datetime.now(tz)

    if delta.days > 0:
        return f"через {delta.days} дн. {delta.seconds // 3600} ч."
    elif delta.seconds > 3600:
        return f"через {delta.seconds // 3600} ч. {(delta.seconds % 3600) // 60} мин."
    else:
        return f"через {delta.seconds // 60} мин."