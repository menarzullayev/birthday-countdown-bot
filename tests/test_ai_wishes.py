import pytest
from unittest.mock import AsyncMock, patch
from src.services.ai_wishes import AIWishService
from src.config import config

@pytest.fixture
def mock_genai():
    with patch("src.services.ai_wishes.genai") as mock:
        yield mock

@pytest.mark.asyncio
async def test_ai_disabled_by_config():
    with patch.object(config, 'ENABLE_AI_WISHES', False):
        service = AIWishService()
        assert service.enabled is False
        assert await service.generate_wish("Ali") is None

@pytest.mark.asyncio
async def test_ai_enabled_success(mock_genai):
    with patch.object(config, 'ENABLE_AI_WISHES', True), \
         patch.object(config, 'GEMINI_API_KEY', "fake_key"):
        
        mock_model = AsyncMock()
        mock_response = AsyncMock()
        mock_response.text = "Happy Birthday Ali!"
        mock_model.generate_content_async.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        
        service = AIWishService()
        assert service.enabled is True
        
        wish = await service.generate_wish("Ali")
        assert wish == "Happy Birthday Ali!"
        mock_model.generate_content_async.assert_called()

@pytest.mark.asyncio
async def test_ai_api_error(mock_genai):
    with patch.object(config, 'ENABLE_AI_WISHES', True), \
         patch.object(config, 'GEMINI_API_KEY', "fake_key"):
        
        mock_model = AsyncMock()
        mock_model.generate_content_async.side_effect = Exception("API Down")
        mock_genai.GenerativeModel.return_value = mock_model
        
        service = AIWishService()
        wish = await service.generate_wish("Ali")
        assert wish is None
