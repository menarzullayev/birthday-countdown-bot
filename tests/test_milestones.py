import pytest
from datetime import date, datetime, timedelta
import pytz
from src.services.milestones import milestone_service

@pytest.fixture
def mock_today_override():
    """Helper to mock 'today' by patching datetime.now if needed, 
    but for now we can just rely on relative calculations in tests."""
    pass

def test_calculate_stats():
    # Born 10 days ago
    tz = pytz.timezone("Asia/Tashkent")
    today = datetime.now(tz).date()
    birth = today - timedelta(days=10)
    
    stats = milestone_service.calculate_stats(birth, "Asia/Tashkent")
    assert stats['days'] == 10
    assert stats['weeks'] == 1
    # 10 days * 86400 = 864000 seconds (approx, depending on execution time it might be slightly more)
    assert stats['seconds'] >= 864000

def test_check_milestone_today_days():
    # Simulate a user who is exactly 10,000 days old today
    tz = pytz.timezone("Asia/Tashkent")
    today = datetime.now(tz).date()
    birth = today - timedelta(days=10000)
    
    # We purposefully set birth date to match 10000 days ago
    result = milestone_service.check_milestone_today(birth, "Asia/Tashkent")
    
    assert result is not None
    assert result[0] == "days"
    assert result[1] == 10000

def test_check_milestone_today_seconds():
    # 1 Billion Seconds ~ 11574 days
    # Let's find birth date for 1B seconds ago
    tz = pytz.timezone("Asia/Tashkent")
    now = datetime.now(tz)
    
    # Target: 1_000_000_000 seconds ago
    birth_dt = now - timedelta(seconds=1_000_000_000)
    birth_date = birth_dt.date()
    
    # Since seconds match roughly today (within 24 hours), it should trigger.
    # Note: calculate_stats creates birth_dt at 00:00 midnight. 
    # So if 1B seconds ago falls into "Today", it returns true.
    
    # To be precise: The service logic checks if (Birth + 1B) falls between Today 00:00 and Tomorrow 00:00.
    
    # Case 1: Milestone is exactly 'now' (so it is today)
    result = milestone_service.check_milestone_today(birth_date, "Asia/Tashkent")
    assert result is not None
    assert result[0] == "seconds"
    assert result[1] == 1_000_000_000

def test_check_milestone_today_none():
    # Random date: 100 days old (not a milestone)
    tz = pytz.timezone("Asia/Tashkent")
    today = datetime.now(tz).date()
    birth = today - timedelta(days=100)
    
    result = milestone_service.check_milestone_today(birth, "Asia/Tashkent")
    assert result is None

def test_get_next_milestones():
    # Born 0 days ago (Today)
    tz = pytz.timezone("Asia/Tashkent")
    today = datetime.now(tz).date()
    # Next milestone: 1000 days
    milestones = milestone_service.get_next_milestones(today, "Asia/Tashkent")
    
    assert len(milestones) > 0
    first = milestones[0]
    assert first['type'] == 'days'
    assert first['value'] == 1000
    assert first['diff_days'] == 1000
