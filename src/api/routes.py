from aiohttp import web
import json
from src.services.database import db
from src.services.milestones import milestone_service
from src.api.auth import verify_telegram_init_data

from datetime import date
import logging
from typing import Optional

logger = logging.getLogger(__name__)

def get_user_from_request(request: web.Request) -> Optional[dict]:
    """Helper to extract and verify user from initData header"""
    init_data = request.headers.get("X-Telegram-Init-Data", "")
    # Pass to verify function to handle DEV_MODE bypass or validation
    return verify_telegram_init_data(init_data)

async def health_check(request):
    return web.json_response({"status": "ok", "service": "birthday-bot-api"})

async def get_birthdays(request):
    user = get_user_from_request(request)
    if not user:
        return web.json_response({"error": "Unauthorized"}, status=401)
        
    user_id = user['id']
    birthdays = await db.get_user_birthdays(user_id)
    
    # Format for frontend
    data = []
    for b in birthdays:
        data.append({
            "id": b['id'],
            "name": b['name'],
            "day": b['day'],
            "month": b['month'],
            "year": b['year']
        })
        
    return web.json_response({"birthdays": data})

async def add_birthday(request):
    user = get_user_from_request(request)

    if not user:
        return web.json_response({"error": "Unauthorized"}, status=401)
        
    try:
        payload = await request.json()
        name = payload.get("name")
        day = int(payload.get("day"))
        month = int(payload.get("month"))
        year = payload.get("year")
        
        if year: 
            year = int(year)
            
        # Basic validation
        if not name or not day or not month:
            return web.json_response({"error": "Missing fields"}, status=400)
            
        await db.add_birthday(user['id'], name, day, month, year)
        return web.json_response({"status": "created"}, status=201)
        
    except Exception as e:
        logger.error(f"API Error add_birthday: {e}")
        return web.json_response({"error": str(e)}, status=500)

async def get_milestones_api(request):
    user = get_user_from_request(request)
    if not user:
        return web.json_response({"error": "Unauthorized"}, status=401)
        
    # Get ID of person to calculate for
    # URL param ?person_id=123
    person_id = request.query.get("person_id")
    if not person_id:
        return web.json_response({"error": "Missing person_id"}, status=400)

    # In real app we should check if person_id belongs to user
    # simplified for MVP
    birthdays = await db.get_user_birthdays(user['id'])
    target = next((b for b in birthdays if str(b['id']) == str(person_id)), None)
    
    if not target or not target['year']:
        return web.json_response({"error": "Person not found or no year"}, status=404)
        
    # Calculate
    birth_date = date(target['year'], target['month'], target['day'])
    timezone = await db.get_timezone(user['id'])
    
    milestones = milestone_service.get_next_milestones(birth_date, timezone, limit=10)
    
    # Serialize dates
    results = []
    for m in milestones:
        results.append({
            "type": m['type'],
            "value": m['value'],
            "date": m['date'].isoformat(),
            "diff_days": m['diff_days']
        })
        
    return web.json_response({"milestones": results})

def setup_routes(app: web.Application):
    app.router.add_get("/api/health", health_check)
    app.router.add_get("/api/birthdays", get_birthdays)
    app.router.add_post("/api/birthdays", add_birthday)
    app.router.add_delete("/api/birthdays/{id}", delete_birthday)
    app.router.add_put("/api/birthdays/{id}", update_birthday)
    app.router.add_get("/api/milestones", get_milestones_api)

async def update_birthday(request: web.Request):
    header_val = request.headers.get("X-Telegram-Init-Data", "")
    user = verify_telegram_init_data(header_val)
    
    if not user:
        return web.json_response({"error": "Unauthorized"}, status=401)
    
    try:
        birthday_id = int(request.match_info['id'])
        data = await request.json()
        await db.update_birthday(
            birthday_id, 
            user['id'],
            name=data.get('name'),
            day=data.get('day'),
            month=data.get('month'),
            year=data.get('year')
        )
        return web.json_response({"status": "updated"})
    except Exception as e:
        logger.error(f"Error updating birthday: {e}")
        return web.json_response({"error": str(e)}, status=500)

async def delete_birthday(request: web.Request):
    user = verify_telegram_init_data(request.headers.get("X-Telegram-Init-Data", ""))
    if not user:
        return web.json_response({"error": "Unauthorized"}, status=401)
    
    try:
        birthday_id = int(request.match_info['id'])
        # Verify ownership (simplified: assume ID implies ownership or DB checks it)
        # In a real app we must check if birthday_id belongs to user['id']
        await db.delete_birthday(birthday_id, user['id'])
        return web.json_response({"status": "deleted"})
    except Exception as e:
        logger.error(f"Error deleting birthday: {e}")
        return web.json_response({"error": str(e)}, status=500)
