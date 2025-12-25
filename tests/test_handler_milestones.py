import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from src.handlers.milestones import cmd_milestones, milestone_selected, MilestoneSelectCallback
from datetime import date, datetime

# Reuse mock fixtures you might need or redefine a minimal set here
@pytest.fixture
def mock_message():
    msg = AsyncMock()
    msg.chat.id = 123
    msg.answer = AsyncMock()
    msg.edit_text = AsyncMock()
    return msg

@pytest.fixture
def mock_callback():
    cb = AsyncMock()
    cb.message.chat.id = 123
    cb.message.edit_text = AsyncMock()
    cb.answer = AsyncMock()
    return cb

@pytest.fixture
def i18n_func():
    def _t(key, **kwargs):
        return f"[{key}]"
    return _t

@pytest.mark.asyncio
async def test_cmd_milestones_empty(mock_message, i18n_func):
    with patch("src.handlers.milestones.db.get_user_birthdays", return_value=[]):
        await cmd_milestones(mock_message, i18n_func)
        mock_message.answer.assert_called_with("[list_empty]")

@pytest.mark.asyncio
async def test_cmd_milestones_list(mock_message, i18n_func):
    birthdays = [{'id': 1, 'name': 'Ali', 'year': 1990}]
    with patch("src.handlers.milestones.db.get_user_birthdays", return_value=birthdays):
        await cmd_milestones(mock_message, i18n_func)
        
        # Verify call arguments
        args = mock_message.answer.call_args
        assert args[0][0] == "[milestone_select]"
        assert args[1]['reply_markup'] is not None

@pytest.mark.asyncio
async def test_milestone_selected(mock_callback, i18n_func):
    birthdays = [{'id': 1, 'name': 'Ali', 'day': 1, 'month': 1, 'year': 2000}]
    
    with patch("src.handlers.milestones.db.get_user_birthdays", return_value=birthdays), \
         patch("src.handlers.milestones.db.get_timezone", return_value="Asia/Tashkent"), \
         patch("src.handlers.milestones.milestone_service.get_next_milestones") as mock_calc:
             
        mock_calc.return_value = [{'type': 'days', 'value': 10000, 'date': date(2025,1,1), 'diff_days': 10}]
        
        cb_data = MilestoneSelectCallback(user_id=123, b_id=1)
        
        await milestone_selected(mock_callback, cb_data, i18n_func)
        
        mock_callback.message.edit_text.assert_called()
        text = mock_callback.message.edit_text.call_args[0][0]
        assert "[milestone_header]" in text
        assert "[milestone_row]" in text
