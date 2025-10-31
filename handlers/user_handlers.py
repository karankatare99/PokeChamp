from telethon import events, Button
from database import *
from config import *
import hashlib
import uuid
from datetime import datetime
import re
from functools import wraps



"""
╔═══════════════════════╗
       ㅤㅤ
╚═══════════════════════╝
"""
# User states for conversation flow
user_states = {}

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
            await event.respond(
                "╔═══════════════════════╗\n"
                "     🔒 LOGIN REQUIRED     \n"
                "╚═══════════════════════╝\n\n"
                "⚠️ You need to login first!\n\n"
                "Please use /start to login or create an account."
            )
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
        return False, "❌ Passcode must be exactly 5 digits!"
    if not passcode.isdigit():
        return False, "❌ Passcode must contain only numbers (no special characters)!"
    return True, None

def register_user_handlers(bot):
    
    @bot.on(events.NewMessage(pattern="/start"))
    async def start_handler(event):
        user_id = event.sender_id
        first_name = event.sender.first_name
        
        # Check if command is used in group
        if event.is_group:
            button = Button.url("🎮 Start Bot in DM", f"t.me/{(await bot.get_me()).username}?start=group")
            await event.respond(
                "╔═══════════════════════╗\n"
                "     🎮 POKÉMON GAME BOT 🎮     \n"
                "╚═══════════════════════╝\n\n"
                "👋 **Hello Trainer!**\n\n"
                "To use this bot, please start a conversation with me in private.\n"
                "Click the button below to get started!",
                buttons=[button]
            )
            return
        
        # Check authorization
        authorised = auth.find_one({"user_id": user_id})
        if not authorised and user_id != OWNER_ID:
            await event.respond(
                "╔═══════════════════════╗\n"
                "     🚫 ACCESS DENIED 🚫     \n"
                "╚═══════════════════════╝\n\n"
                "⚠️ **Authorization Required**\n\n"
                "You are not authorized to use this bot.\n"
                "Please contact the bot owner for access."
            )
            return
        
        # Check if user is logged in (has session with uid)
        session = sessions.find_one({"telegram_id": user_id})
        
        if session:
            # User is logged in, get trainer data
            user_data = users.find_one({"uid": session["uid"]})
            trainer_name = user_data.get("trainer_name", first_name)
            
            welcome_back = (
                "╔═══════════════════════╗\n"
                "     🎮 POKÉMON GAME BOT 🎮     \n"
                "╚═══════════════════════╝\n\n"
                f"👋 **Welcome back, Trainer {trainer_name}!**\n\n"
                "✅ Your trainer profile is active\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━\n"
                "Ready to continue your adventure?\n"
                "Use /help to see available commands\n"
                "━━━━━━━━━━━━━━━━━━━━━━"
            )
            await event.respond(welcome_back)
        else:
            # User is not logged in, show login/register options
            buttons = [
                [Button.inline("🆕 Create New Account", b"create_account")],
                [Button.inline("🔐 Login to Existing Account", b"login_account")]
            ]
            
            await event.respond(
                "╔═══════════════════════╗\n"
                "     🎮 POKÉMON GAME BOT 🎮     \n"
                "╚═══════════════════════╝\n\n"
                "👋 **Welcome, Trainer!**\n\n"
                "To get started, please choose an option:\n\n"
                "🆕 **Create New Account** - Start your Pokémon journey\n"
                "🔐 **Login** - Access your existing account\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━",
                buttons=buttons
            )
    
    @bot.on(events.CallbackQuery(pattern=b"create_account"))
    async def create_account_handler(event):
        user_id = event.sender_id
        
        # Check if this telegram account already created a game account
        existing_user = users.find_one({"created_by_telegram_id": user_id})
        if existing_user:
            buttons = [
                [Button.inline("🔐 Login to My Account", b"login_my_account")],
                [Button.inline("🔙 Back", b"back_to_start")]
            ]
            
            await event.edit(
                "╔═══════════════════════╗\n"
                "     ⚠️ ACCOUNT EXISTS     \n"
                "╚═══════════════════════╝\n\n"
                "❌ **You already have an account!**\n\n"
                f"Trainer Name: **{existing_user['trainer_name']}**\n"
                f"Account UID: `{existing_user['uid']}`\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━\n\n"
                "📌 **Note:** Each Telegram account can only\n"
                "create ONE game account.\n\n"
                "You can login to your existing account below:",
                buttons=buttons
            )
            return
        
        user_states[user_id] = {"action": "awaiting_trainer_name"}
        
        await event.edit(
            "╔═══════════════════════╗\n"
            "     🆕 CREATE ACCOUNT     \n"
            "╚═══════════════════════╝\n\n"
            "✨ **Let's create your trainer profile!**\n\n"
            "Please enter your desired **Trainer Name**:\n\n"
            "📝 Tips:\n"
            "• Choose a unique name\n"
            "• Make it memorable\n"
            "• Use letters, numbers, or spaces\n\n"
            "Type your trainer name below:"
        )
    
    @bot.on(events.CallbackQuery(pattern=b"login_account"))
    async def login_account_handler(event):
        user_id = event.sender_id
        
        # Check if user already has an active session
        existing_session = sessions.find_one({"telegram_id": user_id})
        if existing_session:
            user_data = users.find_one({"uid": existing_session["uid"]})
            buttons = [[Button.inline("🔙 Back to Menu", b"back_to_start")]]
            
            await event.edit(
                "╔═══════════════════════╗\n"
                "     ⚠️ ALREADY LOGGED IN     \n"
                "╚═══════════════════════╝\n\n"
                "✅ You are already logged in!\n\n"
                f"Trainer: **{user_data['trainer_name']}**\n"
                f"Account UID: `{existing_session['uid']}`\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━\n\n"
                "Use /logout to logout first if you want\n"
                "to switch to a different account.",
                buttons=buttons
            )
            return
        
        user_states[user_id] = {"action": "awaiting_login_uid"}
        
        await event.edit(
            "╔═══════════════════════╗\n"
            "     🔐 LOGIN TO ACCOUNT     \n"
            "╚═══════════════════════╝\n\n"
            "Please enter your **Account UID**:\n\n"
            "📌 Your UID is the unique identifier\n"
            "   given when you created your account.\n\n"
            "Type your UID below:"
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
                await event.respond(
                    "❌ **Trainer name already exists!**\n\n"
                    f"The name **'{trainer_name}'** is already taken.\n"
                    "Please choose a different name:"
                )
                return
            
            # Store trainer name and ask for passcode
            user_states[user_id] = {
                "action": "awaiting_passcode",
                "trainer_name": trainer_name
            }
            
            await event.respond(
                "✅ **Great choice!**\n\n"
                f"Trainer Name: **{trainer_name}**\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━\n\n"
                "🔐 **Create a 5-digit Passcode**\n\n"
                "⚠️ Requirements:\n"
                "• Must be exactly 5 digits\n"
                "• Only numbers (0-9)\n"
                "• No special characters\n\n"
                "Enter your passcode:"
            )
        
        elif action == "awaiting_passcode":
            passcode = event.text.strip()
            is_valid, error_msg = validate_passcode(passcode)
            
            if not is_valid:
                await event.respond(
                    f"{error_msg}\n\n"
                    "Please try again:"
                )
                return
            
            # Store passcode and ask for confirmation
            user_states[user_id]["passcode"] = passcode
            user_states[user_id]["action"] = "confirming_passcode"
            
            buttons = [
                [Button.inline("✅ Confirm", b"confirm_passcode")],
                [Button.inline("❌ Cancel & Re-enter", b"cancel_passcode")]
            ]
            
            await event.respond(
                "🔐 **Passcode Created!**\n\n"
                f"Your passcode: **{passcode}**\n\n"
                "⚠️ **Important:** Remember this passcode!\n"
                "You'll need it to login from other accounts.\n\n"
                "Please confirm to proceed:",
                buttons=buttons
            )
        
        # ===== LOGIN FLOW =====
        elif action == "awaiting_login_uid":
            uid = event.text.strip().upper()
            
            # Check if UID exists
            user_data = users.find_one({"uid": uid})
            if not user_data:
                await event.respond(
                    "❌ **Account not found!**\n\n"
                    "The UID you entered doesn't exist.\n\n"
                    "Please check and try again, or create a new account."
                )
                del user_states[user_id]
                return
            
            # Ask for passcode
            user_states[user_id] = {
                "action": "awaiting_login_passcode",
                "uid": uid
            }
            
            await event.respond(
                "✅ **Account found!**\n\n"
                f"Trainer: **{user_data['trainer_name']}**\n\n"
                "🔐 Please enter your 5-digit passcode:"
            )
        
        elif action == "awaiting_login_passcode":
            passcode = event.text.strip()
            uid = state["uid"]
            
            # Validate passcode format
            is_valid, error_msg = validate_passcode(passcode)
            if not is_valid:
                await event.respond(f"{error_msg}\n\nPlease try again:")
                return
            
            # Check passcode
            user_data = users.find_one({"uid": uid})
            hashed = hash_passcode(passcode)
            
            if user_data["passcode_hash"] != hashed:
                await event.respond(
                    "❌ **Incorrect passcode!**\n\n"
                    "Please try again:"
                )
                return
            
            # Check if account is already logged in from another telegram account
            existing_session = sessions.find_one({"uid": uid})
            if existing_session and existing_session["telegram_id"] != user_id:
                buttons = [
                    [Button.inline("✅ Yes, Logout Other Device", b"force_login")],
                    [Button.inline("❌ Cancel Login", b"cancel_login")]
                ]
                
                # Store the uid temporarily for force login
                user_states[user_id]["confirmed_uid"] = uid
                user_states[user_id]["action"] = "force_login_confirm"
                
                await event.respond(
                    "╔═══════════════════════╗\n"
                    "     ⚠️ ACCOUNT IN USE     \n"
                    "╚═══════════════════════╝\n\n"
                    "⚠️ **This account is currently logged in**\n"
                    "**from another Telegram account!**\n\n"
                    f"Trainer: **{user_data['trainer_name']}**\n\n"
                    "━━━━━━━━━━━━━━━━━━━━━━\n\n"
                    "If you proceed, the other device will be\n"
                    "automatically logged out.\n\n"
                    "Do you want to continue?",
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
                "╔═══════════════════════╗\n"
                "     ✅ LOGIN SUCCESSFUL     \n"
                "╚═══════════════════════╝\n\n"
                f"🎉 **Welcome back, Trainer {user_data['trainer_name']}!**\n\n"
                f"📋 Account UID: `{uid}`\n"
                f"🆔 Logged in as: {event.sender.first_name}\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━\n"
                "Your Pokémon data has been loaded!\n\n"
                "Ready to continue your adventure?\n"
                "Use /help to see available commands\n"
                "━━━━━━━━━━━━━━━━━━━━━━"
            )
    
    @bot.on(events.CallbackQuery(pattern=b"confirm_passcode"))
    async def confirm_passcode_handler(event):
        user_id = event.sender_id
        state = user_states.get(user_id, {})
        
        trainer_name = state.get("trainer_name")
        passcode = state.get("passcode")
        
        if not trainer_name or not passcode:
            await event.answer("❌ Session expired. Please start again.", alert=True)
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
            "created_by_telegram_id": user_id,  # Track which telegram account created this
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
            "╔═══════════════════════╗\n"
            "     ✅ ACCOUNT CREATED     \n"
            "╚═══════════════════════╝\n\n"
            f"🎉 **Welcome, Trainer {trainer_name}!**\n\n"
            f"📋 Your Account UID: `{uid}`\n"
            "🔐 Passcode: Securely saved\n\n"
            "⚠️ **IMPORTANT - Save your UID!**\n"
            "You'll need this UID to login from other Telegram accounts.\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "✨ Your trainer profile has been created!\n\n"
            "📋 **Getting Started:**\n"
            "• Use /help to see all commands\n"
            "• Start catching Pokémon\n"
            "• Build your dream team\n"
            "• Battle other trainers\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "🌟 Good luck on your journey!"
        )
    
    @bot.on(events.CallbackQuery(pattern=b"cancel_passcode"))
    async def cancel_passcode_handler(event):
        user_id = event.sender_id
        
        if user_id in user_states:
            user_states[user_id]["action"] = "awaiting_passcode"
        
        await event.edit(
            "🔐 **Create a 5-digit Passcode**\n\n"
            "⚠️ Requirements:\n"
            "• Must be exactly 5 digits\n"
            "• Only numbers (0-9)\n"
            "• No special characters\n\n"
            "Enter your passcode:"
        )
    
    @bot.on(events.CallbackQuery(pattern=b"force_login"))
    async def force_login_handler(event):
        user_id = event.sender_id
        state = user_states.get(user_id, {})
        uid = state.get("confirmed_uid")
        
        if not uid:
            await event.answer("❌ Session expired. Please try again.", alert=True)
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
            "╔═══════════════════════╗\n"
            "     ✅ LOGIN SUCCESSFUL     \n"
            "╚═══════════════════════╝\n\n"
            f"🎉 **Welcome back, Trainer {user_data['trainer_name']}!**\n\n"
            f"📋 Account UID: `{uid}`\n"
            f"🆔 Logged in as: {event.sender.first_name}\n\n"
            "⚠️ The other device has been logged out.\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "Your Pokémon data has been loaded!\n\n"
            "Ready to continue your adventure?\n"
            "Use /help to see available commands\n"
            "━━━━━━━━━━━━━━━━━━━━━━"
        )
    
    @bot.on(events.CallbackQuery(pattern=b"cancel_login"))
    async def cancel_login_handler(event):
        user_id = event.sender_id
        
        if user_id in user_states:
            del user_states[user_id]
        
        await event.edit(
            "╔═══════════════════════╗\n"
            "     ❌ LOGIN CANCELLED     \n"
            "╚═══════════════════════╝\n\n"
            "Login has been cancelled.\n\n"
            "Use /start to try again."
        )
    
    @bot.on(events.CallbackQuery(pattern=b"login_my_account"))
    async def login_my_account_handler(event):
        user_id = event.sender_id
        
        # Get the user's account
        user_data = users.find_one({"created_by_telegram_id": user_id})
        if not user_data:
            await event.answer("❌ Account not found.", alert=True)
            return
        
        uid = user_data["uid"]
        
        # Check if already logged in
        existing_session = sessions.find_one({"telegram_id": user_id})
        if existing_session and existing_session["uid"] == uid:
            await event.edit(
                "╔═══════════════════════╗\n"
                "     ✅ ALREADY LOGGED IN     \n"
                "╚═══════════════════════╝\n\n"
                f"You are already logged into this account!\n\n"
                f"Trainer: **{user_data['trainer_name']}**\n"
                f"Account UID: `{uid}`\n\n"
                "Use /help to see available commands."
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
            "     ✅ LOGIN SUCCESSFUL     \n"
            "╚═══════════════════════╝\n\n"
            f"🎉 **Welcome back, Trainer {user_data['trainer_name']}!**\n\n"
            f"📋 Account UID: `{uid}`\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "Your Pokémon data has been loaded!\n\n"
            "Ready to continue your adventure?\n"
            "Use /help to see available commands\n"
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
            "╔═══════════════════════╗\n"
            "     🎮 POKÉMON GAME BOT 🎮     \n"
            "╚═══════════════════════╝\n\n"
            "👋 **Welcome, Trainer!**\n\n"
            "To get started, please choose an option:\n\n"
            "🆕 **Create New Account** - Start your Pokémon journey\n"
            "🔐 **Login** - Access your existing account\n\n"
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
                "╔═══════════════════════╗\n"
                "     👋 LOGGED OUT     \n"
                "╚═══════════════════════╝\n\n"
                "✅ You have been successfully logged out.\n\n"
                "Use /start to login again or create a new account."
            )
        else:
            await event.respond(
                "❌ You are not currently logged in.\n\n"
                "Use /start to begin."
            )
