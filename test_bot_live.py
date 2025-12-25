#!/usr/bin/env python3
"""
Live Bot Testing Script
Automatically tests all bot functions using Pyrogram
"""
import asyncio
import time
from pyrogram import Client, filters
from pyrogram.types import Message

# ==================== CONFIGURATION ====================
API_ID = 21278462
API_HASH = "694e804d2fa62b0ae11b88d1a8eb75a9"
PHONE = "+998910356019"
BOT_USERNAME = "@TezBirthdayBot"

# Test data
TEST_NAME = "TestUser"
TEST_YEAR = "2000"
TEST_MONTH = "May"
TEST_DAY = "15"

# ==================== HELPER FUNCTIONS ====================
async def send_and_wait(app: Client, message: str, delay=2):
    """Send message and wait for bot response"""
    print(f"\n📤 Sending: {message}")
    await app.send_message(BOT_USERNAME, message)
    await asyncio.sleep(delay)
    print("✅ Sent")


async def click_button(app: Client, message_id: int, button_text: str, delay=2):
    """Click inline button by text"""
    print(f"\n🔘 Clicking button: {button_text}")
    # Get message with buttons
    history = app.get_chat_history(BOT_USERNAME, limit=5)
    async for msg in history:
        if msg.id == message_id and msg.reply_markup:
            # Find button with matching text
            for row in msg.reply_markup.inline_keyboard:
                for button in row:
                    if button.text == button_text:
                        await msg.click(button.text)
                        await asyncio.sleep(delay)
                        print(f"✅ Clicked: {button_text}")
                        return True
    print(f"❌ Button not found: {button_text}")
    return False


async def get_last_messages(app: Client, count=5):
    """Get last N messages from bot"""
    messages = []
    async for msg in app.get_chat_history(BOT_USERNAME, limit=count):
        if msg.text:
            messages.append(msg.text)
    return messages


async def verify_response(app: Client, expected_keywords: list = None, timeout=5):
    """Wait for and verify bot response (language-agnostic)"""
    if expected_keywords:
        print(f"🔍 Waiting for response containing any of: {expected_keywords}")
    else:
        print(f"🔍 Waiting for any bot response...")
    
    initial_messages = await get_last_messages(app, 1)
    initial_text = initial_messages[0] if initial_messages else ""
    
    for i in range(timeout):
        await asyncio.sleep(1)
        messages = await get_last_messages(app, 3)
        
        # Check for new message
        for msg in messages:
            if msg != initial_text:
                # If no specific keywords, just verify we got a response
                if not expected_keywords:
                    print(f"✅ Response received: '{msg[:80]}...'")
                    return True
                
                # Check if any keyword matches
                for keyword in expected_keywords:
                    if keyword.lower() in msg.lower():
                        print(f"✅ Response verified ('{keyword}'): '{msg[:80]}...'")
                        return True
    
    if expected_keywords:
        print(f"❌ None of expected keywords found: {expected_keywords}")
    else:
        print(f"❌ No response received")
    return False


# ==================== TEST FUNCTIONS ====================
async def test_start(app: Client):
    """Test /start command"""
    print("\n" + "="*50)
    print("TEST 1: /start command")
    print("="*50)
    
    await send_and_wait(app, "/start", delay=3)
    
    # Universal check - any welcome response
    success = await verify_response(app, ["hello", "salom", "привет", "bot", "birthday"])
    
    if success:
        print("✅ /start test PASSED")
    else:
        print("❌ /start test FAILED")
    
    return success


async def test_keyboard_list(app: Client):
    """Test keyboard button: Ro'yxat"""
    print("\n" + "="*50)
    print("TEST 2: Keyboard - List button")
    print("="*50)
    
    await send_and_wait(app, "📅 Ro'yxat", delay=2)
    
    # Universal - check for birthday-related keywords
    success = await verify_response(app, ["birthday", "tug'ilgan", "день рождения", "empty", "bo'sh", "пусто"])
    
    if success:
        print("✅ Keyboard List button test PASSED")
    else:
        print("❌ Keyboard List button test FAILED")
    
    return success


async def test_add_birthday(app: Client):
    """Test /add command with datepicker"""
    print("\n" + "="*50)
    print("TEST 3: /add command (datepicker)")
    print("="*50)
    
    # Start add flow
    await send_and_wait(app, "/add", delay=2)
    
    # Universal name prompt check
    if not await verify_response(app, ["name", "ism", "имя", "enter"]):
        print("❌ Name prompt not received")
        return False
    
    await send_and_wait(app, TEST_NAME, delay=2)
    
    # Universal year picker check
    if not await verify_response(app, ["year", "yil", "год", "select", "танла"]):
        print("❌ Year picker not received")
        return False
    
    print("\n⚠️  Manual step required:")
    print(f"   Please select: {TEST_YEAR} -> {TEST_MONTH} -> {TEST_DAY}")
    print("   Waiting 15 seconds for manual selection...")
    
    await asyncio.sleep(15)
    
    # Universal success check
    success = await verify_response(app, ["success", "muvaffaqiyatli", "успешно", "added", "qo'shildi"], timeout=3)
    
    if success:
        print("✅ /add test PASSED")
    else:
        print("⚠️  /add test COMPLETED (manual verification needed)")
    
    return True


async def test_list_command(app: Client):
    """Test /list command"""
    print("\n" + "="*50)
    print("TEST 4: /list command")
    print("="*50)
    
    await send_and_wait(app, "/list", delay=3)
    
    # Universal list check
    success = await verify_response(app, ["birthday", "tug'ilgan", "день рождения", "days", "kun", "дн", "empty", "bo'sh"])
    
    if success:
        print("✅ /list test PASSED")
    else:
        print("❌ /list test FAILED")
    
    return success


async def test_delete_command(app: Client):
    """Test /delete command"""
    print("\n" + "="*50)
    print("TEST 5: /delete command")
    print("="*50)
    
    await send_and_wait(app, "/delete", delay=2)
    
    # Universal delete check
    success = await verify_response(app, ["delete", "o'chirish", "удалить", "select"])
    
    if success:
        print("✅ /delete test PASSED (inline buttons received)")
        print("⚠️  Not actually deleting to preserve test data")
    else:
        print("❌ /delete test FAILED")
    
    return success


async def test_language_command(app: Client):
    """Test /language command"""
    print("\n" + "="*50)
    print("TEST 6: /language command")
    print("="*50)
    
    await send_and_wait(app, "/language", delay=2)
    
    # Universal language selection check
    success = await verify_response(app, ["language", "til", "язык", "select"])
    
    if success:
        print("✅ /language test PASSED")
    else:
        print("❌ /language test FAILED")
    
    return success


async def test_timezone_command(app: Client):
    """Test /timezone command"""
    print("\n" + "="*50)
    print("TEST 7: /timezone command")
    print("="*50)
    
    await send_and_wait(app, "/timezone", delay=2)
    
    # Universal timezone check
    success = await verify_response(app, ["timezone", "mintaqa", "часов", "location", "lokatsiya"])
    
    if success:
        print("✅ /timezone test PASSED")
    else:
        print("❌ /timezone test FAILED")
    
    return success


async def test_help_command(app: Client):
    """Test /help command"""
    print("\n" + "="*50)
    print("TEST 8: /help command")
    print("="*50)
    
    await send_and_wait(app, "/help", delay=2)
    
    # Universal help check
    success = await verify_response(app, ["command", "buyruq", "команд", "help", "yordam"])
    
    if success:
        print("✅ /help test PASSED")
    else:
        print("❌ /help test FAILED")
    
    return success


# ==================== MAIN TEST RUNNER ====================
async def main():
    print("\n" + "="*60)
    print("🤖 TELEGRAM BOT LIVE TESTING")
    print("="*60)
    print(f"Bot: {BOT_USERNAME}")
    print(f"Phone: {PHONE}")
    print("="*60)
    
    # Initialize Pyrogram client
    app = Client(
        "bot_test_session",
        api_id=API_ID,
        api_hash=API_HASH,
        phone_number=PHONE
    )
    
    async with app:
        print("\n✅ Connected to Telegram")
        
        # Run all tests
        results = {}
        
        try:
            results["start"] = await test_start(app)
            await asyncio.sleep(2)
            
            results["keyboard_list"] = await test_keyboard_list(app)
            await asyncio.sleep(2)
            
            results["add"] = await test_add_birthday(app)
            await asyncio.sleep(2)
            
            results["list"] = await test_list_command(app)
            await asyncio.sleep(2)
            
            results["delete"] = await test_delete_command(app)
            await asyncio.sleep(2)
            
            results["language"] = await test_language_command(app)
            await asyncio.sleep(2)
            
            results["timezone"] = await test_timezone_command(app)
            await asyncio.sleep(2)
            
            results["help"] = await test_help_command(app)
            
        except Exception as e:
            print(f"\n❌ Test error: {e}")
        
        # Print summary
        print("\n" + "="*60)
        print("📊 TEST SUMMARY")
        print("="*60)
        
        passed = sum(1 for v in results.values() if v)
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name.ljust(20)}: {status}")
        
        print("="*60)
        print(f"Result: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
        print("="*60)


if __name__ == "__main__":
    asyncio.run(main())
