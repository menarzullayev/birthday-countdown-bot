from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters.callback_data import CallbackData
import calendar
from datetime import datetime

class DateCallback(CallbackData, prefix="date"):
    action: str  # 'year', 'month', 'day', 'finish', 'prev_years', 'next_years'
    year: int
    month: int
    day: int

def get_years_keyboard(offset: int = 0, i18n = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    current_year = datetime.now().year
    start_year = current_year - offset
    end_year = start_year - 25 # Show 25 years per page (5x5 grid)

    # Generate buttons for year range
    for year in range(start_year, end_year, -1):
        builder.button(
            text=str(year), 
            callback_data=DateCallback(action="month", year=year, month=0, day=0)
        )
    
    builder.adjust(5)

    # Navigation buttons
    nav_buttons = []
    # "Next" (older years) -> increase offset
    older_text = i18n("btn_older") if i18n else "Older »"
    nav_buttons.append(
        InlineKeyboardButton(
            text=older_text, 
            callback_data=DateCallback(action="next_years", year=offset + 25, month=0, day=0).pack()
        )
    )
    
    # "Prev" (newer years) -> decrease offset (only if offset > 0)
    if offset > 0:
        newer_text = i18n("btn_newer") if i18n else "« Newer"
        nav_buttons.insert(0,
            InlineKeyboardButton(
                text=newer_text, 
                callback_data=DateCallback(action="prev_years", year=max(0, offset - 25), month=0, day=0).pack()
            )
        )
        
    builder.row(*nav_buttons)
    
    # Cancel button
    cancel_text = i18n("btn_cancel") if i18n else "❌ Cancel"
    builder.row(
        InlineKeyboardButton(
            text=cancel_text,
            callback_data=DateCallback(action="cancel", year=0, month=0, day=0).pack()
        )
    )
    
    return builder.as_markup()

def get_months_keyboard(year: int, i18n = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    for month in range(1, 13):
        month_label = i18n(f"month_{month}") if i18n else calendar.month_abbr[month]
        builder.button(
            text=month_label,
            callback_data=DateCallback(action="day", year=year, month=month, day=0)
        )
        
    builder.adjust(3)
    # Navigation row: Back and Cancel
    back_text = i18n("btn_back") if i18n else "◀️ Back"
    cancel_text = i18n("btn_cancel") if i18n else "❌ Cancel"
    builder.row(
        InlineKeyboardButton(text=back_text, callback_data=DateCallback(action="year", year=year, month=0, day=0).pack()),
        InlineKeyboardButton(text=cancel_text, callback_data=DateCallback(action="cancel", year=0, month=0, day=0).pack())
    )
    return builder.as_markup()

def get_days_keyboard(year: int, month: int, i18n = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    # Get number of days in month
    num_days = calendar.monthrange(year, month)[1]
    
    for day in range(1, num_days + 1):
        builder.button(
            text=str(day),
            callback_data=DateCallback(action="finish", year=year, month=month, day=day)
        )
        
    builder.adjust(7)
    # Navigation row: Back and Cancel
    back_text = i18n("btn_back") if i18n else "◀️ Back"
    cancel_text = i18n("btn_cancel") if i18n else "❌ Cancel"
    builder.row(
        InlineKeyboardButton(text=back_text, callback_data=DateCallback(action="month", year=year, month=month, day=0).pack()),
        InlineKeyboardButton(text=cancel_text, callback_data=DateCallback(action="cancel", year=0, month=0, day=0).pack())
    )
    return builder.as_markup()
