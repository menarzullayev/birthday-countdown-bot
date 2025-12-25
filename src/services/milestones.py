import logging
from datetime import date, datetime, timedelta
import pytz
from typing import List, Dict, Optional, Tuple

class MilestoneService:
    # Rules for milestones
    MILESTONE_DAYS = [1000, 5000, 7777, 10000, 15000, 20000, 25000, 30000]
    MILESTONE_WEEKS = [1000, 2000, 3000, 4000]
    MILESTONE_SECONDS = [1_000_000_000, 1_500_000_000, 2_000_000_000, 3_000_000_000]

    def _get_aware_datetime(self, d: date, timezone_str: str) -> datetime:
        """Converts a date to an aware datetime at 00:00 in given timezone."""
        tz = pytz.timezone(timezone_str)
        # Create naive datetime at midnight
        dt_naive = datetime.combine(d, datetime.min.time())
        # Localize
        return tz.localize(dt_naive)

    def calculate_stats(self, birth_date: date, timezone_str: str = "Asia/Tashkent") -> Dict[str, int]:
        """Calculates current age in days, weeks, seconds."""
        tz = pytz.timezone(timezone_str)
        now = datetime.now(tz)
        birth_dt = self._get_aware_datetime(birth_date, timezone_str)

        delta = now - birth_dt
        days = delta.days
        seconds = int(delta.total_seconds())
        weeks = days // 7

        return {
            "days": days,
            "seconds": seconds,
            "weeks": weeks
        }

    def check_milestone_today(self, birth_date: date, timezone_str: str = "Asia/Tashkent") -> Optional[Tuple[str, int]]:
        """
        Checks if TODAY is a milestone.
        Returns tuple (type, value) e.g. ("days", 10000) or None.
        """
        stats = self.calculate_stats(birth_date, timezone_str)
        
        # Check Days
        if stats['days'] in self.MILESTONE_DAYS:
            return ("days", stats['days'])
            
        # Check Weeks -- BUT checking weeks is tricky because it lasts for a whole week?
        # No, exact 1000 weeks is exactly 7000 days. 
        # So we can just check if days % 7 == 0 and days/7 in weeks.
        if stats['days'] % 7 == 0:
            weeks = stats['days'] // 7
            if weeks in self.MILESTONE_WEEKS:
                return ("weeks", weeks)

        # Check Seconds (Approximate check: is today the day it happens?)
        # Since seconds change every second, we check if the milestone happened *within the last 24 hours*?
        # Or better: check if the milestone timestamp falls within "today".
        
        tz = pytz.timezone(timezone_str)
        today_start = datetime.now(tz).replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        
        birth_dt = self._get_aware_datetime(birth_date, timezone_str)
        
        for sec_milestone in self.MILESTONE_SECONDS:
            milestone_dt = birth_dt + timedelta(seconds=sec_milestone)
            if today_start <= milestone_dt < today_end:
                 return ("seconds", sec_milestone)
                 
        return None

    def get_next_milestones(self, birth_date: date, timezone_str: str = "Asia/Tashkent", limit: int = 3) -> List[Dict]:
        """Returns a list of upcoming milestones."""
        stats = self.calculate_stats(birth_date, timezone_str)
        current_days = stats['days']
        current_seconds = stats['seconds']
        
        upcoming = []

        # Days
        for m in self.MILESTONE_DAYS:
            if m > current_days:
                diff = m - current_days
                date_of = date.today() + timedelta(days=diff) # Approx, relying on 'diff' days from now
                upcoming.append({"type": "days", "value": m, "date": date_of, "diff_days": diff})

        # Weeks
        current_weeks = current_days / 7
        for m in self.MILESTONE_WEEKS:
            if m > current_weeks: # float comparison is fine here
                target_days = m * 7
                diff = target_days - current_days
                date_of = date.today() + timedelta(days=diff)
                upcoming.append({"type": "weeks", "value": m, "date": date_of, "diff_days": diff})
                
        # Seconds
        # 1 day = 86400 seconds
        for m in self.MILESTONE_SECONDS:
            if m > current_seconds:
                diff_seconds = m - current_seconds
                diff_days = diff_seconds / 86400
                date_of = date.today() + timedelta(days=int(diff_days))
                upcoming.append({"type": "seconds", "value": m, "date": date_of, "diff_days": int(diff_days)})

        # Sort by nearest date
        upcoming.sort(key=lambda x: x['diff_days'])
        return upcoming[:limit]

milestone_service = MilestoneService()
