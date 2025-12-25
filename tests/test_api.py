import pytest
from aiohttp import web
from src.api.routes import setup_routes
from src.api.auth import verify_telegram_init_data
from unittest.mock import patch, MagicMock

# 1. Test Auth Logic (Pure Function)
def test_verify_auth_parsing():
    # Valid hash calc is hard to replicate without exact key.
    # We mainly test parsing failure or structure
    invalid_data = "query_id=AAF&user=%7B%22id%22%3A123%7D"
    # Should fail because no hash
    assert verify_telegram_init_data(invalid_data, "token") is None

# 2. Test API Routes
@pytest.fixture
async def client(aiohttp_client):
    app = web.Application()
    setup_routes(app)
    return await aiohttp_client(app)

@pytest.mark.asyncio
async def test_health_check(client):
    resp = await client.get("/api/health")
    assert resp.status == 200
    text = await resp.json()
    assert text['status'] == 'ok'

@pytest.mark.asyncio
async def test_get_birthdays_unauth(client):
    # No header
    resp = await client.get("/api/birthdays")
    assert resp.status == 401

@pytest.mark.asyncio
async def test_get_birthdays_auth_mock(client):
    # Mock get_user_from_request in routes.py
    # Since routes.py imports verify in module scope, patching the helper `get_user_from_request` is easiest
    with patch("src.api.routes.get_user_from_request") as mock_auth:
        mock_auth.return_value = {"id": 123}
        
        with patch("src.api.routes.db.get_user_birthdays") as mock_db:
            mock_db.return_value = [{'id': 1, 'name': 'Ali', 'day': 1, 'month': 1, 'year': 2000}]
            
            resp = await client.get("/api/birthdays")
            assert resp.status == 200
            data = await resp.json()
            assert len(data['birthdays']) == 1
            assert data['birthdays'][0]['name'] == 'Ali'

@pytest.mark.asyncio
async def test_add_birthday_success(client):
    with patch("src.api.routes.get_user_from_request") as mock_auth:
        mock_auth.return_value = {"id": 123}
        
        with patch("src.api.routes.db.add_birthday") as mock_add:
            mock_add.return_value = None
            
            payload = {"name": "Vali", "day": 5, "month": 5, "year": 1995}
            resp = await client.post("/api/birthdays", json=payload)
            
            assert resp.status == 201
            mock_add.assert_called_with(123, "Vali", 5, 5, 1995)
