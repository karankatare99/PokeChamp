import logging
from telethon import events, Button
from database import users, sessions

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

def get_session(user_id):
    try:
        return sessions.find_one({"telegram_id": user_id})
    except Exception as e:
        logger.exception("DB error fetching session for %s: %s", user_id, e)
        return None

def get_user_from_session(session):
    if not session:
        return None
    try:
        return users.find_one({"uid": session.get("uid")})
    except Exception as e:
        logger.exception("DB error fetching user for session %s: %s", session, e)
        return None

def register_game_handlers(bot):
    # --- /menu handler ---
    @bot.on(events.NewMessage(pattern="^/menu$"))
    async def menu_handler(event):
        try:
            if event.is_group:
                return

            user_id = event.sender_id
            session = get_session(user_id)
            if not session:
                await event.respond("🔒 **LOGIN REQUIRED**\n\nYou must log in first. Use /start to login.")
                return

            user = get_user_from_session(session)
            if not user:
                await event.respond("🔒 User not found. Use /start to login.")
                return

            if user.get("in_game", False):
                await event.respond("⚠️ You have an active game session. Please finish it before accessing the menu.")
                return

            installed_game = user.get("installed_game", "None")
            game_version = user.get("game_version", None)

            buttons = []
            if installed_game and game_version:
                if game_version == "Pikachu":
                    buttons.append([Button.inline("🎮 Launch Pokémon: Let’s Go – Pikachu", b"menu:launch_game")])
                elif game_version == "Eevee":
                    buttons.append([Button.inline("🎮 Launch Pokémon: Let’s Go – Eevee", b"menu:launch_game")])
                else:
                    buttons.append([Button.inline("🎮 Launch Game", b"menu:launch_game")])
            else:
                buttons.append([Button.inline("📦 Install Game", b"installer:lets_go")])

            buttons.append([Button.inline("⚙️ Account Settings", b"menu:account_settings")])

            await event.respond(
                f"👋 **Welcome back!**\n\n📦 **Installed Game:** {installed_game}\n\n━━━━━━━━━━━━━━━━━━━━",
                buttons=buttons
            )
        except Exception as e:
            logger.exception("Error in /menu handler: %s", e)
            await event.respond("An unexpected error occurred while opening the menu.")

    # --- /installer handler ---
    @bot.on(events.NewMessage(pattern="^/installer$"))
    async def installer_handler(event):
        try:
            if event.is_group:
                return

            user_id = event.sender_id
            session = get_session(user_id)
            if not session:
                await event.respond("🔒 **LOGIN REQUIRED**\n\nYou must log in first. Use /start to login.")
                return

            user = get_user_from_session(session)
            if not user:
                await event.respond("🔒 User not found. Use /start to login.")
                return

            if user.get("in_game", False):
                await event.respond("⚠️ You have an active game session. Please finish it before installing a new game.")
                return

            await event.respond(
                "📦 **Game Installer**\n\nSelect a game to install:",
                buttons=[[Button.inline("📦 Pokémon: Let’s Go Pikachu & Eevee", b"installer:lets_go")]]
            )
        except Exception as e:
            logger.exception("Error in /installer handler: %s", e)
            await event.respond("An unexpected error occurred while opening the installer.")

# Example usage:
# client = TelegramClient('session_name', api_id, api_hash)
# register_handlers(client)
# client.start()
# client.run_until_disconnected()
