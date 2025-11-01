#utils.py 
from telethon import events, Button
from database import *
from config import *
import hashlib
import uuid
from datetime import datetime
import re
from functools import wraps
from assets.mediaassets import media1, media2, media3

def messageid_gen(url):
    return int(url.split("/")[5])

def require_login(func):
    """
    Decorator to check if user is logged in before executing command.
    Usage: @require_login above any handler function
    """
    @wraps(func)
    async def wrapper(event):
        user_id = event.sender_id
        
        # Skip check for group messages
        if event.is_group:
            return await func(event)
        
        # Check if user is logged in
        session = sessions.find_one({"telegram_id": user_id})
        
        if not session:
            msg_id = messageid_gen(media1)
            msg = await bot.get_messages(space_id, ids=msg_id)
            file_path=await msg.download_media(file="media1.png")
            await app.send_file(event.chat.id, file = file_path)
            return
        
        # Attach user data to event for easy access
        event.user_data = users.find_one({"uid": session["uid"]})
        event.uid = session["uid"]
        
        return await func(event)
    
    return wrapper

def hash_passcode(passcode):
    """Hash passcode using SHA-256"""
    return hashlib.sha256(passcode.encode()).hexdigest()

def generate_uid():
    """Generate unique user ID"""
    return str(uuid.uuid4())[:8].upper()

def validate_passcode(passcode):
    """Validate passcode format"""
    if len(passcode) != 5:
        return False, "❌ 𝖯𝖺𝗌𝗌𝖼𝗈𝖽𝖾 𝗆𝗎𝗌𝗍 𝖻𝖾 𝖾𝗑𝖺𝖼𝗍𝗅𝗒 𝟧 𝖽𝗂𝗀𝗂𝗍𝗌!"
    if not passcode.isdigit():
        return False, "❌ 𝖯𝖺𝗌𝗌𝖼𝗈𝖽𝖾 𝗆𝗎𝗌𝗍 𝖼𝗈𝗇𝗍𝖺𝗂𝗇 𝗈𝗇𝗅𝗒 𝗇𝗎𝗆𝖻𝖾𝗋𝗌!"
    return True, None