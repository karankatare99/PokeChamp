from telethon import events, Button
from database import *
from config import *
import hashlib
import uuid
from datetime import datetime
import re
from functools import wraps
from assets.mediaassets import media1, media2, media3
from utils.functions import *
# User states for conversation flow
user_states = {}
# Id of the group where media assets are stored
space_id = -1003239018222 


def register_user_handlers(bot):
    
    @bot.on(events.NewMessage(pattern="/start"))
    async def start_handler(event):
        user_id = event.sender_id
        first_name = event.sender.first_name
        
        # Check if command is used in group
        if event.is_group:
            button = Button.url("🎮 𝖲𝗍𝖺𝗋𝗍 𝖡𝗈𝗍 𝗂𝗇 𝖣𝖬", f"t.me/{(await bot.get_me()).username}?start=group")
            await event.respond(
                "「 🎮 𝖯𝖮𝖪É𝖬𝖮𝖭 𝖦𝖠𝖬𝖤 𝖡𝖮𝖳 」\n\n"
                "👋 𝖧𝖾𝗅𝗅𝗈 𝖳𝗋𝖺𝗂𝗇𝖾𝗋!\n\n"
                "𝖳𝗈 𝗎𝗌𝖾 𝗍𝗁𝗂𝗌 𝖻𝗈𝗍, 𝗉𝗅𝖾𝖺𝗌𝖾 𝗌𝗍𝖺𝗋𝗍 𝖺 𝖼𝗈𝗇𝗏𝖾𝗋𝗌𝖺𝗍𝗂𝗈𝗇 𝗂𝗇 𝗉𝗋𝗂𝗏𝖺𝗍𝖾.\n"
                "𝖢𝗅𝗂𝖼𝗄 𝗍𝗁𝖾 𝖻𝗎𝗍𝗍𝗈𝗇 𝖻𝖾𝗅𝗈𝗐 𝗍𝗈 𝗀𝖾𝗍 𝗌𝗍𝖺𝗋𝗍𝖾𝖽!",
                buttons=[button]
            )
            return
        
        # Check if user is logged in (has session with uid)
        session = sessions.find_one({"telegram_id": user_id})
        
        if session:
            # User is logged in, get trainer data
            user_data = users.find_one({"uid": session["uid"]})
            trainer_name = user_data.get("trainer_name", first_name)
            
            welcome_back = (
                "「 ✨ 𝖶𝖤𝖫𝖢𝖮𝖬𝖤 𝖡𝖠𝖢𝖪 」\n\n"
                f"👋 𝖳𝗋𝖺𝗂𝗇𝖾𝗋 **{trainer_name}**!\n\n"
                "✅ 𝖸𝗈𝗎𝗋 𝗉𝗋𝗈𝖿𝗂𝗅𝖾 𝗂𝗌 𝖺𝖼𝗍𝗂𝗏𝖾\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                "𝖱𝖾𝖺𝖽𝗒 𝗍𝗈 𝖼𝗈𝗇𝗍𝗂𝗇𝗎𝖾 𝗒𝗈𝗎𝗋 𝖺𝖽𝗏𝖾𝗇𝗍𝗎𝗋𝖾?\n"
                "𝖴𝗌𝖾 /help 𝗍𝗈 𝗌𝖾𝖾 𝖺𝗅𝗅 𝖼𝗈𝗆𝗆𝖺𝗇𝖽𝗌\n"
                "━━━━━━━━━━━━━━━━━━━━"
            )
            await event.respond(welcome_back)
        else:
            # User is not logged in, show login/register options
            buttons = [
                [Button.inline("🆕 𝖢𝗋𝖾𝖺𝗍𝖾 𝖭𝖾𝗐 𝖠𝖼𝖼𝗈𝗎𝗇𝗍", b"create_account")],
                [Button.inline("🔐 𝖫𝗈𝗀𝗂𝗇 𝗍𝗈 𝖤𝗑𝗂𝗌𝗍𝗂𝗇𝗀 𝖠𝖼𝖼𝗈𝗎𝗇𝗍", b"login_account")]
            ]
            
            msg_id = messageid_gen(media1)
            msg = await bot.get_messages(space_id, ids=msg_id)
            file_path=await msg.download_media(file="media1.png")
            await event.respond(file = file_path, buttons=buttons)
    
    @bot.on(events.CallbackQuery(pattern=b"create_account"))
    async def create_account_handler(event):
        user_id = event.sender_id
        
        # Check if this telegram account already created a game account
        existing_user = users.find_one({"created_by_telegram_id": user_id})
        if existing_user:
            buttons = [
                [Button.inline("🔐 𝖫𝗈𝗀𝗂𝗇 𝗍𝗈 𝖬𝗒 𝖠𝖼𝖼𝗈𝗎𝗇𝗍", b"login_my_account")],
                [Button.inline("🔙 𝖡𝖺𝖼𝗄", b"back_to_start")]
            ]
            
            await event.edit(
                "「 ⚠️ 𝖠𝖢𝖢𝖮𝖴𝖭𝖳 𝖤𝖷𝖨𝖲𝖳𝖲 」\n\n"
                "❌ 𝖸𝗈𝗎 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗁𝖺𝗏𝖾 𝖺𝗇 𝖺𝖼𝖼𝗈𝗎𝗇𝗍!\n\n"
                f"📛 𝖳𝗋𝖺𝗂𝗇𝖾𝗋: **{existing_user['trainer_name']}**\n"
                f"🆔 𝖴𝖨𝖣: `{existing_user['uid']}`\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "📌 𝖤𝖺𝖼𝗁 𝖳𝖾𝗅𝖾𝗀𝗋𝖺𝗆 𝖺𝖼𝖼𝗈𝗎𝗇𝗍 𝖼𝖺𝗇 𝗈𝗇𝗅𝗒\n"
                "   𝖼𝗋𝖾𝖺𝗍𝖾 𝖮𝖭𝖤 𝗀𝖺𝗆𝖾 𝖺𝖼𝖼𝗈𝗎𝗇𝗍.\n\n"
                "𝖸𝗈𝗎 𝖼𝖺𝗇 𝗅𝗈𝗀𝗂𝗇 𝗍𝗈 𝗒𝗈𝗎𝗋 𝖾𝗑𝗂𝗌𝗍𝗂𝗇𝗀 𝖺𝖼𝖼𝗈𝗎𝗇𝗍 𝖻𝖾𝗅𝗈𝗐:",
                buttons=buttons
            )
            return
        
        user_states[user_id] = {"action": "awaiting_trainer_name"}
        msg_id = messageid_gen(media2)
        msg = await bot.get_messages(space_id, ids=msg_id)
        file_path=await msg.download_media(file="media2.png")
        await event.edit(text = None,file = file_path)
        
    
    @bot.on(events.CallbackQuery(pattern=b"login_account"))
    async def login_account_handler(event):
        user_id = event.sender_id
        
        # Check if user already has an active session
        existing_session = sessions.find_one({"telegram_id": user_id})
        if existing_session:
            user_data = users.find_one({"uid": existing_session["uid"]})
            buttons = [[Button.inline("🔙 𝖡𝖺𝖼𝗄 𝗍𝗈 𝖬𝖾𝗇𝗎", b"back_to_start")]]
            
            await event.edit(
                "「 ⚠️ 𝖠𝖫𝖱𝖤𝖠𝖣𝖸 𝖫𝖮𝖦𝖦𝖤𝖣 𝖨𝖭 」\n\n"
                "✅ 𝖸𝗈𝗎 𝖺𝗋𝖾 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗅𝗈𝗀𝗀𝖾𝖽 𝗂𝗇!\n\n"
                f"📛 𝖳𝗋𝖺𝗂𝗇𝖾𝗋: **{user_data['trainer_name']}**\n"
                f"🆔 𝖴𝖨𝖣: `{existing_session['uid']}`\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "𝖴𝗌𝖾 /logout 𝗍𝗈 𝗅𝗈𝗀𝗈𝗎𝗍 𝖿𝗂𝗋𝗌𝗍 𝗂𝖿 𝗒𝗈𝗎 𝗐𝖺𝗇𝗍\n"
                "𝗍𝗈 𝗌𝗐𝗂𝗍𝖼𝗁 𝗍𝗈 𝖺 𝖽𝗂𝖿𝖿𝖾𝗋𝖾𝗇𝗍 𝖺𝖼𝖼𝗈𝗎𝗇𝗍.",
                buttons=buttons
            )
            return
        
        user_states[user_id] = {"action": "awaiting_login_uid"}
        
        await event.edit(
            "「 🔐 𝖫𝖮𝖦𝖨𝖭 𝖳𝖮 𝖠𝖢𝖢𝖮𝖴𝖭𝖳 」\n\n"
            "𝖯𝗅𝖾𝖺𝗌𝖾 𝖾𝗇𝗍𝖾𝗋 𝗒𝗈𝗎𝗋 **𝖠𝖼𝖼𝗈𝗎𝗇𝗍 𝖴𝖨𝖣**:\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📌 𝖸𝗈𝗎𝗋 𝖴𝖨𝖣 𝗂𝗌 𝗍𝗁𝖾 𝗎𝗇𝗂𝗊𝗎𝖾 𝗂𝖽𝖾𝗇𝗍𝗂𝖿𝗂𝖾𝗋\n"
            "   𝗀𝗂𝗏𝖾𝗇 𝗐𝗁𝖾𝗇 𝗒𝗈𝗎 𝖼𝗋𝖾𝖺𝗍𝖾𝖽 𝗒𝗈𝗎𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍.\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "𝖳𝗒𝗉𝖾 𝗒𝗈𝗎𝗋 𝖴𝖨𝖣 𝖻𝖾𝗅𝗈𝗐:"
        )
    
    @bot.on(events.NewMessage(func=lambda e: not e.is_group and e.sender_id in user_states))
    async def handle_user_input(event):
        user_id = event.sender_id
        state = user_states.get(user_id, {})
        action = state.get("action")
        
        # ===== CREATE ACCOUNT FLOW =====
        if action == "awaiting_trainer_name":
            trainer_name = event.text.strip()
            
            # Check if trainer name already exists
            existing = users.find_one({"trainer_name": {"$regex": f"^{re.escape(trainer_name)}$", "$options": "i"}})
            if existing:
                msg_id = messageid_gen(media3)
                msg = await bot.get_messages(space_id, ids=msg_id)
                file_path=await msg.download_media(file="media3.png")
                await event.respond(file = file_path)
                
                return
            
            # Store trainer name and ask for passcode
            user_states[user_id] = {
                "action": "awaiting_passcode",
                "trainer_name": trainer_name
            }
            
            await event.respond(
                "「 ✅ 𝖦𝖱𝖤𝖠𝖳 𝖢𝖧𝖮𝖨𝖢𝖤 」\n\n"
                f"📛 𝖳𝗋𝖺𝗂𝗇𝖾𝗋 𝖭𝖺𝗆𝖾: **{trainer_name}**\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "🔐 **𝖢𝗋𝖾𝖺𝗍𝖾 𝖺 𝟧-𝖽𝗂𝗀𝗂𝗍 𝖯𝖺𝗌𝗌𝖼𝗈𝖽𝖾**\n\n"
                "⚠️ 𝖱𝖾𝗊𝗎𝗂𝗋𝖾𝗆𝖾𝗇𝗍𝗌:\n"
                "  • 𝖬𝗎𝗌𝗍 𝖻𝖾 𝖾𝗑𝖺𝖼𝗍𝗅𝗒 𝟧 𝖽𝗂𝗀𝗂𝗍𝗌\n"
                "  • 𝖮𝗇𝗅𝗒 𝗇𝗎𝗆𝖻𝖾𝗋𝗌 (𝟢-𝟫)\n"
                "  • 𝖭𝗈 𝗌𝗉𝖾𝖼𝗂𝖺𝗅 𝖼𝗁𝖺𝗋𝖺𝖼𝗍𝖾𝗋𝗌\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "𝖤𝗇𝗍𝖾𝗋 𝗒𝗈𝗎𝗋 𝗉𝖺𝗌𝗌𝖼𝗈𝖽𝖾:"
            )
        
        elif action == "awaiting_passcode":
            passcode = event.text.strip()
            is_valid, error_msg = validate_passcode(passcode)
            
            if not is_valid:
                await event.respond(
                    f"{error_msg}\n\n"
                    "𝖯𝗅𝖾𝖺𝗌𝖾 𝗍𝗋𝗒 𝖺𝗀𝖺𝗂𝗇:"
                )
                return
            
            # Store passcode and ask for confirmation
            user_states[user_id]["passcode"] = passcode
            user_states[user_id]["action"] = "confirming_passcode"
            
            buttons = [
                [Button.inline("✅ 𝖢𝗈𝗇𝖿𝗂𝗋𝗆", b"confirm_passcode")],
                [Button.inline("❌ 𝖢𝖺𝗇𝖼𝖾𝗅 & 𝖱𝖾-𝖾𝗇𝗍𝖾𝗋", b"cancel_passcode")]
            ]
            
            await event.respond(
                "「 🔐 𝖯𝖠𝖲𝖲𝖢𝖮𝖣𝖤 𝖢𝖱𝖤𝖠𝖳𝖤𝖣 」\n\n"
                f"🔑 𝖸𝗈𝗎𝗋 𝗉𝖺𝗌𝗌𝖼𝗈𝖽𝖾: **{passcode}**\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "⚠️ **𝖨𝗆𝗉𝗈𝗋𝗍𝖺𝗇𝗍:** 𝖱𝖾𝗆𝖾𝗆𝖻𝖾𝗋 𝗍𝗁𝗂𝗌 𝗉𝖺𝗌𝗌𝖼𝗈𝖽𝖾!\n"
                "𝖸𝗈𝗎'𝗅𝗅 𝗇𝖾𝖾𝖽 𝗂𝗍 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝖿𝗋𝗈𝗆 𝗈𝗍𝗁𝖾𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍𝗌.\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "𝖯𝗅𝖾𝖺𝗌𝖾 𝖼𝗈𝗇𝖿𝗂𝗋𝗆 𝗍𝗈 𝗉𝗋𝗈𝖼𝖾𝖾𝖽:",
                buttons=buttons
            )
        
        # ===== LOGIN FLOW =====
        elif action == "awaiting_login_uid":
            uid = event.text.strip().upper()
            
            # Check if UID exists
            user_data = users.find_one({"uid": uid})
            if not user_data:
                await event.respond(
                    "「 ❌ 𝖠𝖢𝖢𝖮𝖴𝖭𝖳 𝖭𝖮𝖳 𝖥𝖮𝖴𝖭𝖣 」\n\n"
                    "𝖳𝗁𝖾 𝖴𝖨𝖣 𝗒𝗈𝗎 𝖾𝗇𝗍𝖾𝗋𝖾𝖽 𝖽𝗈𝖾𝗌𝗇'𝗍 𝖾𝗑𝗂𝗌𝗍.\n\n"
                    "𝖯𝗅𝖾𝖺𝗌𝖾 𝖼𝗁𝖾𝖼𝗄 𝖺𝗇𝖽 𝗍𝗋𝗒 𝖺𝗀𝖺𝗂𝗇, 𝗈𝗋 𝖼𝗋𝖾𝖺𝗍𝖾 𝖺 𝗇𝖾𝗐 𝖺𝖼𝖼𝗈𝗎𝗇𝗍."
                )
                del user_states[user_id]
                return
            
            # Ask for passcode
            user_states[user_id] = {
                "action": "awaiting_login_passcode",
                "uid": uid
            }
            
            await event.respond(
                "「 ✅ 𝖠𝖢𝖢𝖮𝖴𝖭𝖳 𝖥𝖮𝖴𝖭𝖣 」\n\n"
                f"📛 𝖳𝗋𝖺𝗂𝗇𝖾𝗋: **{user_data['trainer_name']}**\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "🔐 𝖯𝗅𝖾𝖺𝗌𝖾 𝖾𝗇𝗍𝖾𝗋 𝗒𝗈𝗎𝗋 𝟧-𝖽𝗂𝗀𝗂𝗍 𝗉𝖺𝗌𝗌𝖼𝗈𝖽𝖾:"
            )
        
        elif action == "awaiting_login_passcode":
            passcode = event.text.strip()
            uid = state["uid"]
            
            # Validate passcode format
            is_valid, error_msg = validate_passcode(passcode)
            if not is_valid:
                await event.respond(f"{error_msg}\n\n𝖯𝗅𝖾𝖺𝗌𝖾 𝗍𝗋𝗒 𝖺𝗀𝖺𝗂𝗇:")
                return
            
            # Check passcode
            user_data = users.find_one({"uid": uid})
            hashed = hash_passcode(passcode)
            
            if user_data["passcode_hash"] != hashed:
                await event.respond(
                    "「 ❌ 𝖨𝖭𝖢𝖮𝖱𝖱𝖤𝖢𝖳 𝖯𝖠𝖲𝖲𝖢𝖮𝖣𝖤 」\n\n"
                    "𝖯𝗅𝖾𝖺𝗌𝖾 𝗍𝗋𝗒 𝖺𝗀𝖺𝗂𝗇:"
                )
                return
            
            # Check if account is already logged in from another telegram account
            existing_session = sessions.find_one({"uid": uid})
            if existing_session and existing_session["telegram_id"] != user_id:
                buttons = [
                    [Button.inline("✅ 𝖸𝖾𝗌, 𝖫𝗈𝗀𝗈𝗎𝗍 𝖮𝗍𝗁𝖾𝗋 𝖣𝖾𝗏𝗂𝖼𝖾", b"force_login")],
                    [Button.inline("❌ 𝖢𝖺𝗇𝖼𝖾𝗅 𝖫𝗈𝗀𝗂𝗇", b"cancel_login")]
                ]
                
                # Store the uid temporarily for force login
                user_states[user_id]["confirmed_uid"] = uid
                user_states[user_id]["action"] = "force_login_confirm"
                
                await event.respond(
                    "「 ⚠️ 𝖠𝖢𝖢𝖮𝖴𝖭𝖳 𝖨𝖭 𝖴𝖲𝖤 」\n\n"
                    "⚠️ 𝖳𝗁𝗂𝗌 𝖺𝖼𝖼𝗈𝗎𝗇𝗍 𝗂𝗌 𝖼𝗎𝗋𝗋𝖾𝗇𝗍𝗅𝗒 𝗅𝗈𝗀𝗀𝖾𝖽 𝗂𝗇\n"
                    "𝖿𝗋𝗈𝗆 𝖺𝗇𝗈𝗍𝗁𝖾𝗋 𝖳𝖾𝗅𝖾𝗀𝗋𝖺𝗆 𝖺𝖼𝖼𝗈𝗎𝗇𝗍!\n\n"
                    f"📛 𝖳𝗋𝖺𝗂𝗇𝖾𝗋: **{user_data['trainer_name']}**\n\n"
                    "━━━━━━━━━━━━━━━━━━━━\n\n"
                    "𝖨𝖿 𝗒𝗈𝗎 𝗉𝗋𝗈𝖼𝖾𝖾𝖽, 𝗍𝗁𝖾 𝗈𝗍𝗁𝖾𝗋 𝖽𝖾𝗏𝗂𝖼𝖾 𝗐𝗂𝗅𝗅 𝖻𝖾\n"
                    "𝖺𝗎𝗍𝗈𝗆𝖺𝗍𝗂𝖼𝖺𝗅𝗅𝗒 𝗅𝗈𝗀𝗀𝖾𝖽 𝗈𝗎𝗍.\n\n"
                    "𝖣𝗈 𝗒𝗈𝗎 𝗐𝖺𝗇𝗍 𝗍𝗈 𝖼𝗈𝗇𝗍𝗂𝗇𝗎𝖾?",
                    buttons=buttons
                )
                return
            
            # Login successful - create/update session
            sessions.update_one(
                {"telegram_id": user_id},
                {"$set": {"uid": uid}},
                upsert=True
            )
            
            del user_states[user_id]
            
            await event.respond(
                "「 ✅ 𝖫𝖮𝖦𝖨𝖭 𝖲𝖴𝖢𝖢𝖤𝖲𝖲𝖥𝖴𝖫 」\n\n"
                f"🎉 𝖶𝖾𝗅𝖼𝗈𝗆𝖾 𝖻𝖺𝖼𝗄, 𝖳𝗋𝖺𝗂𝗇𝖾𝗋 **{user_data['trainer_name']}**!\n\n"
                f"🆔 𝖴𝖨𝖣: `{uid}`\n"
                f"📱 𝖫𝗈𝗀𝗀𝖾𝖽 𝗂𝗇 𝖺𝗌: {event.sender.first_name}\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "✨ 𝖸𝗈𝗎𝗋 𝖯𝗈𝗄é𝗆𝗈𝗇 𝖽𝖺𝗍𝖺 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇 𝗅𝗈𝖺𝖽𝖾𝖽!\n\n"
                "𝖱𝖾𝖺𝖽𝗒 𝗍𝗈 𝖼𝗈𝗇𝗍𝗂𝗇𝗎𝖾 𝗒𝗈𝗎𝗋 𝖺𝖽𝗏𝖾𝗇𝗍𝗎𝗋𝖾?\n"
                "𝖴𝗌𝖾 /help 𝗍𝗈 𝗌𝖾𝖾 𝖺𝗅𝗅 𝖼𝗈𝗆𝗆𝖺𝗇𝖽𝗌\n\n"
                "━━━━━━━━━━━━━━━━━━━━"
            )
    
    @bot.on(events.CallbackQuery(pattern=b"confirm_passcode"))
    async def confirm_passcode_handler(event):
        user_id = event.sender_id
        state = user_states.get(user_id, {})
        
        trainer_name = state.get("trainer_name")
        passcode = state.get("passcode")
        
        if not trainer_name or not passcode:
            await event.answer("❌ 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽. 𝖯𝗅𝖾𝖺𝗌𝖾 𝗌𝗍𝖺𝗋𝗍 𝖺𝗀𝖺𝗂𝗇.", alert=True)
            del user_states[user_id]
            return
        
        # Generate UID and hash passcode
        uid = generate_uid()
        passcode_hash = hash_passcode(passcode)
        
        # Create user account
        users.insert_one({
            "uid": uid,
            "trainer_name": trainer_name,
            "passcode_hash": passcode_hash,
            "created_by_telegram_id": user_id,
            "pokemon": [],
            "team": [],
            "created_at": datetime.now()
        })
        
        # Create session
        sessions.insert_one({
            "telegram_id": user_id,
            "uid": uid
        })
        
        del user_states[user_id]
        
        await event.edit(
            "「 ✅ 𝖠𝖢𝖢𝖮𝖴𝖭𝖳 𝖢𝖱𝖤𝖠𝖳𝖤𝖣 」\n\n"
            f"🎉 𝖶𝖾𝗅𝖼𝗈𝗆𝖾, 𝖳𝗋𝖺𝗂𝗇𝖾𝗋 **{trainer_name}**!\n\n"
            f"🆔 𝖸𝗈𝗎𝗋 𝖴𝖨𝖣: `{uid}`\n"
            "🔐 𝖯𝖺𝗌𝗌𝖼𝗈𝖽𝖾: 𝖲𝖾𝖼𝗎𝗋𝖾𝗅𝗒 𝗌𝖺𝗏𝖾𝖽\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⚠️ **𝖨𝖬𝖯𝖮𝖱𝖳𝖠𝖭𝖳 - 𝖲𝖺𝗏𝖾 𝗒𝗈𝗎𝗋 𝖴𝖨𝖣!**\n"
            "𝖸𝗈𝗎'𝗅𝗅 𝗇𝖾𝖾𝖽 𝗍𝗁𝗂𝗌 𝖴𝖨𝖣 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝖿𝗋𝗈𝗆\n"
            "𝗈𝗍𝗁𝖾𝗋 𝖳𝖾𝗅𝖾𝗀𝗋𝖺𝗆 𝖺𝖼𝖼𝗈𝗎𝗇𝗍𝗌.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "✨ 𝖸𝗈𝗎𝗋 𝗍𝗋𝖺𝗂𝗇𝖾𝗋 𝗉𝗋𝗈𝖿𝗂𝗅𝖾 𝗂𝗌 𝗋𝖾𝖺𝖽𝗒!\n\n"
            "📋 **𝖦𝖾𝗍𝗍𝗂𝗇𝗀 𝖲𝗍𝖺𝗋𝗍𝖾𝖽:**\n"
            "  • 𝖴𝗌𝖾 /help 𝗍𝗈 𝗌𝖾𝖾 𝖺𝗅𝗅 𝖼𝗈𝗆𝗆𝖺𝗇𝖽𝗌\n"
            "  • 𝖲𝗍𝖺𝗋𝗍 𝖼𝖺𝗍𝖼𝗁𝗂𝗇𝗀 𝖯𝗈𝗄é𝗆𝗈𝗇\n"
            "  • 𝖡𝗎𝗂𝗅𝖽 𝗒𝗈𝗎𝗋 𝖽𝗋𝖾𝖺𝗆 𝗍𝖾𝖺𝗆\n"
            "  • 𝖡𝖺𝗍𝗍𝗅𝖾 𝗈𝗍𝗁𝖾𝗋 𝗍𝗋𝖺𝗂𝗇𝖾𝗋𝗌\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🌟 𝖦𝗈𝗈𝖽 𝗅𝗎𝖼𝗄 𝗈𝗇 𝗒𝗈𝗎𝗋 𝗃𝗈𝗎𝗋𝗇𝖾𝗒!"
        )
    
    @bot.on(events.CallbackQuery(pattern=b"cancel_passcode"))
    async def cancel_passcode_handler(event):
        user_id = event.sender_id
        
        if user_id in user_states:
            user_states[user_id]["action"] = "awaiting_passcode"
        
        await event.edit(
            "「 🔐 𝖢𝖱𝖤𝖠𝖳𝖤 𝖯𝖠𝖲𝖲𝖢𝖮𝖣𝖤 」\n\n"
            "⚠️ 𝖱𝖾𝗊𝗎𝗂𝗋𝖾𝗆𝖾𝗇𝗍𝗌:\n"
            "  • 𝖬𝗎𝗌𝗍 𝖻𝖾 𝖾𝗑𝖺𝖼𝗍𝗅𝗒 𝟧 𝖽𝗂𝗀𝗂𝗍𝗌\n"
            "  • 𝖮𝗇𝗅𝗒 𝗇𝗎𝗆𝖻𝖾𝗋𝗌 (𝟢-𝟫)\n"
            "  • 𝖭𝗈 𝗌𝗉𝖾𝖼𝗂𝖺𝗅 𝖼𝗁𝖺𝗋𝖺𝖼𝗍𝖾𝗋𝗌\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "𝖤𝗇𝗍𝖾𝗋 𝗒𝗈𝗎𝗋 𝗉𝖺𝗌𝗌𝖼𝗈𝖽𝖾:"
        )
    
    @bot.on(events.CallbackQuery(pattern=b"force_login"))
    async def force_login_handler(event):
        user_id = event.sender_id
        state = user_states.get(user_id, {})
        uid = state.get("confirmed_uid")
        
        if not uid:
            await event.answer("❌ 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽. 𝖯𝗅𝖾𝖺𝗌𝖾 𝗍𝗋𝗒 𝖺𝗀𝖺𝗂𝗇.", alert=True)
            del user_states[user_id]
            return
        
        # Get user data
        user_data = users.find_one({"uid": uid})
        
        # Delete old session and create new one
        sessions.delete_one({"uid": uid})
        sessions.insert_one({
            "telegram_id": user_id,
            "uid": uid
        })
        
        del user_states[user_id]
        
        await event.edit(
            "「 ✅ 𝖫𝖮𝖦𝖨𝖭 𝖲𝖴𝖢𝖢𝖤𝖲𝖲𝖥𝖴𝖫 」\n\n"
            f"🎉 𝖶𝖾𝗅𝖼𝗈𝗆𝖾 𝖻𝖺𝖼𝗄, 𝖳𝗋𝖺𝗂𝗇𝖾𝗋 **{user_data['trainer_name']}**!\n\n"
            f"🆔 𝖴𝖨𝖣: `{uid}`\n"
            f"📱 𝖫𝗈𝗀𝗀𝖾𝖽 𝗂𝗇 𝖺𝗌: {event.sender.first_name}\n\n"
            "⚠️ 𝖳𝗁𝖾 𝗈𝗍𝗁𝖾𝗋 𝖽𝖾𝗏𝗂𝖼𝖾 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇 𝗅𝗈𝗀𝗀𝖾𝖽 𝗈𝗎𝗍.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "✨ 𝖸𝗈𝗎𝗋 𝖯𝗈𝗄é𝗆𝗈𝗇 𝖽𝖺𝗍𝖺 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇 𝗅𝗈𝖺𝖽𝖾𝖽!\n\n"
            "𝖱𝖾𝖺𝖽𝗒 𝗍𝗈 𝖼𝗈𝗇𝗍𝗂𝗇𝗎𝖾 𝗒𝗈𝗎𝗋 𝖺𝖽𝗏𝖾𝗇𝗍𝗎𝗋𝖾?\n"
            "𝖴𝗌𝖾 /help 𝗍𝗈 𝗌𝖾𝖾 𝖺𝗅𝗅 𝖼𝗈𝗆𝗆𝖺𝗇𝖽𝗌\n\n"
            "━━━━━━━━━━━━━━━━━━━━"
        )
    
    @bot.on(events.CallbackQuery(pattern=b"cancel_login"))
    async def cancel_login_handler(event):
        user_id = event.sender_id
        
        if user_id in user_states:
            del user_states[user_id]
        
        await event.edit(
            "「 ❌ 𝖫𝖮𝖦𝖨𝖭 𝖢𝖠𝖭𝖢𝖤𝖫𝖫𝖤𝖣 」\n\n"
            "𝖫𝗈𝗀𝗂𝗇 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇 𝖼𝖺𝗇𝖼𝖾𝗅𝗅𝖾𝖽.\n\n"
            "𝖴𝗌𝖾 /start 𝗍𝗈 𝗍𝗋𝗒 𝖺𝗀𝖺𝗂𝗇."
        )
    
    @bot.on(events.CallbackQuery(pattern=b"login_my_account"))
    async def login_my_account_handler(event):
        user_id = event.sender_id
        
        # Get the user's account
        user_data = users.find_one({"created_by_telegram_id": user_id})
        if not user_data:
            await event.answer("❌ 𝖠𝖼𝖼𝗈𝗎𝗇𝗍 𝗇𝗈𝗍 𝖿𝗈𝗎𝗇𝖽.", alert=True)
            return
        
        uid = user_data["uid"]
        
        # Check if already logged in
        existing_session = sessions.find_one({"telegram_id": user_id})
        if existing_session and existing_session["uid"] == uid:
            await event.edit(
                "「 ✅ 𝖠𝖫𝖱𝖤𝖠𝖣𝖸 𝖫𝖮𝖦𝖦𝖤𝖣 𝖨𝖭 」\n\n"
                f"𝖸𝗈𝗎 𝖺𝗋𝖾 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗅𝗈𝗀𝗀𝖾𝖽 𝗂𝗇𝗍𝗈 𝗍𝗁𝗂𝗌 𝖺𝖼𝖼𝗈𝗎𝗇𝗍!\n\n"
                f"📛 𝖳𝗋𝖺𝗂𝗇𝖾𝗋: **{user_data['trainer_name']}**\n"
                f"🆔 𝖴𝖨𝖣: `{uid}`\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "𝖴𝗌𝖾 /𝗁𝖾𝗅𝗉 𝗍𝗈 𝗌𝖾𝖾 𝖺𝗏𝖺𝗂𝗅𝖺𝖻𝗅𝖾 𝖼𝗈𝗆𝗆𝖺𝗇𝖽𝗌."
            )
            return

        # Check if account is logged in elsewhere
        other_session = sessions.find_one({"uid": uid})
        if other_session:
            # Force logout other device and login here
            sessions.delete_one({"uid": uid})

        # Create session
        sessions.insert_one({
            "telegram_id": user_id,
            "uid": uid
        })

        await event.edit(
            "╔═══════════════════════╗\n"
            "     ✅ 𝖫𝖮𝖦𝖨𝖭 𝖲𝖴𝖢𝖢𝖤𝖲𝖲𝖥𝖴𝖫     \n"
            "╚═══════════════════════╝\n\n"
            f"🎉 𝖶𝖾𝗅𝖼𝗈𝗆𝖾 𝖻𝖺𝖼𝗄, 𝖳𝗋𝖺𝗂𝗇𝖾𝗋 {user_data['trainer_name']}!\n\n"
            f"📋 𝖠𝖼𝖼𝗈𝗎𝗇𝗍 𝖴𝖨𝖣: {uid}\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "𝖸𝗈𝗎𝗋 𝖯𝗈𝗄𝖾𝗆𝗈𝗇 𝖽𝖺𝗍𝖺 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇 𝗅𝗈𝖺𝖽𝖾𝖽!\n\n"
            "𝖱𝖾𝖺𝖽𝗒 𝗍𝗈 𝖼𝗈𝗇𝗍𝗂𝗇𝗎𝖾 𝗒𝗈𝗎𝗋 𝖺𝖽𝗏𝖾𝗇𝗍𝗎𝗋𝖾?\n"
            "𝖴𝗌𝖾 /𝗁𝖾𝗅𝗉 𝗍𝗈 𝗌𝖾𝖾 𝖺𝗏𝖺𝗂𝗅𝖺𝖻𝗅𝖾 𝖼𝗈𝗆𝗆𝖺𝗇𝖽𝗌\n"
            "━━━━━━━━━━━━━━━━━━━━━━"
        )

    @bot.on(events.CallbackQuery(pattern=b"back_to_start"))
    async def back_to_start_handler(event):
        user_id = event.sender_id

        # Clean up any pending states
        if user_id in user_states:
            del user_states[user_id]

        buttons = [
            [Button.inline("🆕 Create New Account", b"create_account")],
            [Button.inline("🔐 Login to Existing Account", b"login_account")]
        ]

        await event.edit(
            "╔══════════════════════╗\n"
            "     🎮 𝖯𝖮𝖪𝖤𝖬𝖮𝖭 𝖦𝖠𝖬𝖤 𝖡𝖮𝖳 🎮     \n"
            "╚══════════════════════╝\n\n"
            "👋 𝖶𝖾𝗅𝖼𝗈𝗆𝖾, 𝖳𝗋𝖺𝗂𝗇𝖾𝗋!\n\n"
            "𝖳𝗈 𝗀𝖾𝗍 𝗌𝗍𝖺𝗋𝗍𝖾𝖽, 𝗉𝗅𝖾𝖺𝗌𝖾 𝖼𝗁𝗈𝗈𝗌𝖾 𝖺𝗇 𝗈𝗉𝗍𝗂𝗈𝗇:\n\n"
            "🆕 𝖢𝗋𝖾𝖺𝗍𝖾 𝖭𝖾𝗐 𝖠𝖼𝖼𝗈𝗎𝗇𝗍 - 𝖲𝗍𝖺𝗋𝗍 𝗒𝗈𝗎𝗋 𝖯𝗈𝗄𝖾𝗆𝗈𝗇 𝗃𝗈𝗎𝗋𝗇𝖾𝗒\n"
            "🔐 𝖫𝗈𝗀𝗂𝗇 - 𝖠𝖼𝖼𝖾𝗌𝗌 𝗒𝗈𝗎𝗋 𝖾𝗑𝗂𝗌𝗍𝗂𝗇𝗀 𝖺𝖼𝖼𝗈𝗎𝗇𝗍\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━",
            buttons=buttons
        )

    @bot.on(events.NewMessage(pattern="/logout"))
    async def logout_handler(event):
        user_id = event.sender_id

        if event.is_group:
            return

        # Remove session
        result = sessions.delete_one({"telegram_id": user_id})

        if result.deleted_count > 0:
            await event.respond(
                "╔═════════════════════╗\n"
                "     👋 𝖫𝖮𝖦𝖦𝖤𝖣 𝖮𝖴𝖳     \n"
                "╚═════════════════════╝\n\n"
                "✅ 𝖸𝗈𝗎 𝗁𝖺𝗏𝖾 𝖻𝖾𝖾𝗇 𝗌𝗎𝖼𝖼𝖾𝗌𝗌𝖿𝗎𝗅𝗅𝗒 𝗅𝗈𝗀𝗀𝖾𝖽 𝗈𝗎𝗍.\n\n"
                "𝖴𝗌𝖾 /𝗌𝗍𝖺𝗋𝗍 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝖺𝗀𝖺𝗂𝗇 𝗈𝗋 𝖼𝗋𝖾𝖺𝗍𝖾 𝖺 𝗇𝖾𝗐 𝖺𝖼𝖼𝗈𝗎𝗇𝗍."
            )
        else:
            await event.respond(
                "❌ 𝖸𝗈𝗎 𝖺𝗋𝖾 𝗇𝗈𝗍 𝖼𝗎𝗋𝗋𝖾𝗇𝗍𝗅𝗒 𝗅𝗈𝗀𝗀𝖾𝖽 𝗂𝗇.\n\n"
                "𝖴𝗌𝖾 /𝗌𝗍𝖺𝗋𝗍 𝗍𝗈 𝖻𝖾𝗀𝗂𝗇."
            )
@bot.on(events.CallbackQuery(pattern=b"game:launch"))
    async def game_launch_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 Session expired. Please /start again.", alert=True)
            return

        user = users.find_one({"uid": session["uid"]})
        saved_step = user.get("saved_step")
        
        if saved_step:
            # Resume saved game
            next_step = saved_step + 1  # assume saved_step was last shown
            story_state[user_id] = next_step
            # Send the next post without prompting character again
            msg_id = messageid_gen(media_list[next_step])  # e.g. media_list holds identifiers for posts 35-46
            msg = await bot.get_messages(story_channel_id, ids=msg_id)
            file_path = await msg.download_media(file=f"story_{next_step}.png")
            # If not last step, include "Next" button
            buttons = [[Button.inline("Next", b"game:next")]] if next_step < 46 else []
            await event.edit(  # Edit the launch message into first story post
                f"「 🗺️ Story Continues 」\n\n",
                buttons=buttons
            )
            await event.respond(file=file_path, buttons=buttons)
        else:
            # No saved game: prompt character selection
            buttons = [
                [Button.inline("Chase", b"game:choose:Chase"), 
                 Button.inline("Elaine", b"game:choose:Elaine")]
            ]
            await event.edit(
                "「 🎭 Character Selection 」\n\n"
                "Choose your character to begin the adventure:\n",
                buttons=buttons
            )

    @bot.on(events.CallbackQuery(pattern=b"game:choose:Chase"))
    async def choose_chase_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session: 
            await event.answer("🔒 Session expired.", alert=True)
            return
        # Store character in DB and start story at step 35
        users.update_one(
            {"uid": session["uid"]},
            {"$set": {"character": "Chase"}}
        )
        step = 35
        story_state[user_id] = step
        # Fetch and send first story post
        msg_id = messageid_gen(media_list[step])
        msg = await bot.get_messages(story_channel_id, ids=msg_id)
        file_path = await msg.download_media(file="story_35.png")
        buttons = [[Button.inline("Next", b"game:next")]]
        await event.edit("「 📖 Prologue 」\n\n")  # Replace menu message
        await event.respond(file=file_path, buttons=buttons)

    @bot.on(events.CallbackQuery(pattern=b"game:choose:Elaine"))
    async def choose_elaine_handler(event):
        # Same as above, but character = Elaine
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session: 
            await event.answer("🔒 Session expired.", alert=True)
            return
        users.update_one(
            {"uid": session["uid"]},
            {"$set": {"character": "Elaine"}}
        )
        step = 35
        story_state[user_id] = step
        msg_id = messageid_gen(media_list[step])
        msg = await bot.get_messages(story_channel_id, ids=msg_id)
        file_path = await msg.download_media(file="story_35.png")
        buttons = [[Button.inline("Next", b"game:next")]]
        await event.edit("「 📖 Prologue 」\n\n")
        await event.respond(file=file_path, buttons=buttons)

    @bot.on(events.CallbackQuery(pattern=b"game:next"))
    async def next_story_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 Session expired.", alert=True)
            return

        step = story_state.get(user_id, 35)
        step += 1
        # If beyond last post, do nothing
        if step > 46:
            await event.answer("🚫 End of story reached.", alert=True)
            return
        story_state[user_id] = step

        # Fetch and send the next story post
        msg_id = messageid_gen(media_list[step])
        msg = await bot.get_messages(story_channel_id, ids=msg_id)
        file_path = await msg.download_media(file=f"story_{step}.png")
        # Add "Next" button if not last post
        buttons = [[Button.inline("Next", b"game:next")]] if step < 46 else []
        await event.respond(file=file_path, buttons=buttons)

    @bot.on(events.NewMessage(pattern="/save"))
    async def save_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond("🔒 You must /start first.")
            return
        user = users.find_one({"uid": session["uid"]})
        # Save the current story step to DB
        current = story_state.get(user_id)
        if current:
            users.update_one(
                {"uid": session["uid"]},
                {"$set": {"saved_step": current}}
            )
            await event.respond(f"💾 Game progress saved at step {current}.")
        else:
            await event.respond("ℹ️ No game in progress to save.")
