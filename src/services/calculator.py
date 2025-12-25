from datetime import date, datetime
from typing import Optional
import pytz

def get_days_until_birthday(day: int, month: int, timezone_str: str = "Asia/Tashkent", _today_override: Optional[date] = None) -> int:
    """
    Calculates number of days remaining until the birthday.
    """
    try:
        if _today_override:
            today = _today_override
        else:
            tz = pytz.timezone(timezone_str)
            today = datetime.now(tz).date()
        
        # Determine next birthday year
        try:
            next_birthday = date(today.year, month, day)
        except ValueError:
             # Handle leap year (Feb 29) on non-leap year
             if month == 2 and day == 29:
                 # Check if next year is leap is handled by logic below?
                 # Actually simpler: if fails, check if we are already past Feb 28?
                 # If today < Feb 28, then Feb 28 is the target? Or Mar 1? 
                 # Standard is usually Mar 1 or Feb 28. Let's stick to Feb 28 for now to avoid complexity,
                 # or Mar 1.
                 # Python date() fails for Feb 29 on non-leap year.
                 next_birthday = date(today.year, 3, 1) # Use Mar 1 as fallback for non-leap current year
             else:
                 raise

        if next_birthday < today:
            # Check next year
            try:
                next_birthday = date(today.year + 1, month, day)
            except ValueError:
                if month == 2 and day == 29:
                    next_birthday = date(today.year + 1, 3, 1)

        return (next_birthday - today).days
    except Exception as e:
        # Fallback 0
        return 0

def format_birthday_row(name: str, day: int, month: int, days_left: int) -> str:
    month_names = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    
    if days_left == 0:
        return f"🎉 **{name}** — Today! 🎂"
    elif days_left == 1:
        return f"⏳ **{name}** — Tomorrow!"
    else:
        return f"🗓 **{name}** — {day} {month_names[month]} (in {days_left} days)"
