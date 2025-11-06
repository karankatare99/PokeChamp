import logging
from datetime import datetime
from telethon import events, Button
from database import users, sessions
from utils.functions import messageid_gen  # keep if you use

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# User states for conversation flow (if needed later)
installer_states = {}
story_state = {}
# Id of the group where media assets are stored
space_id = -1003239018222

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
    # --- /menu command ---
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

            current_installed = user.get("installed_game", "None")
            buttons = [
                [Button.inline("🎮 Launch Game", b"menu:launch_game")],
                [Button.inline("⚙️ Account Settings", b"menu:account_settings")]
            ]
            await event.respond(
                f"👋 **Welcome back!**\n\n📦 **Installed Game:** {current_installed}\n\n━━━━━━━━━━━━━━━━━━━━",
                buttons=buttons
            )
        except Exception as e:
            logger.exception("Error in /menu handler: %s", e)
            await event.respond("An unexpected error occurred while opening the menu.")

    # --- Callback: Launch Game pressed ---
    @bot.on(events.CallbackQuery(pattern=b"menu:launch_game"))
    async def menu_launch_game_handler(event):
        try:
            session = get_session(event.sender_id)
            if not session:
                await event.answer("🔒 Session expired. Please /start to login.", alert=True)
                return

            user = get_user_from_session(session)
            if not user:
                await event.answer("🔒 User not found.", alert=True)
                return

            if user.get("in_game", False):
                await event.answer("⚠️ You already have an active game session.", alert=True)
                return

            # Provide version selection
            await event.edit(
                "💾 Select your game version to launch:",
                buttons=[
                    [Button.inline("⚡ Pokémon: Let’s Go Pikachu", b"launch:pikachu")],
                    [Button.inline("🦊 Pokémon: Let’s Go Eevee", b"launch:eevee")],
                    [Button.inline("🔙 Cancel", b"menu:account_settings")]
                ]
            )
        except Exception as e:
            logger.exception("menu:launch_game handler error: %s", e)
            try:
                await event.answer("An error occurred.", alert=True)
            except Exception:
                pass

    # --- Callback: version selected (pikachu or eevee) ---
    @bot.on(events.CallbackQuery(pattern=b"launch:(pikachu|eevee)"))
    async def launch_version_handler(event):
        try:
            session = get_session(event.sender_id)
            if not session:
                await event.answer("🔒 Session expired. Please /start to login.", alert=True)
                return

            user = get_user_from_session(session)
            if not user:
                await event.answer("🔒 User not found.", alert=True)
                return

            if user.get("in_game", False):
                await event.answer("⚠️ You already have an active game session.", alert=True)
                return

            # Determine version
            data = event.data  # bytes, e.g. b"launch:pikachu"
            # decode to string
            version_choice = data.decode().split(":",1)[1]  # "pikachu" or "eevee"
            version_choice = version_choice.title()  # "Pikachu" or "Eevee"

            # Update user in-game state
            users.update_one(
                {"uid": session["uid"]},
                {"$set": {"in_game": True,
                          "game_version": version_choice,
                          "last_launched": datetime.utcnow()}}
            )

            await event.edit(
                f"🎮 **Game Started: Pokémon: Let’s Go – {version_choice}**\n\n"
                "‼️ The game is now online and active. Use /game to view status.",
                buttons=[[Button.inline("🔙 Back to Menu", b"menu:account_settings")]]
            )
        except Exception as e:
            logger.exception("launch_version_handler error: %s", e)
            try:
                await event.answer("An error occurred while launching your game.", alert=True)
            except Exception:
                pass

    # --- Account Settings callback ---
    @bot.on(events.CallbackQuery(pattern=b"menu:account_settings"))
    async def account_settings_handler(event):
        try:
            session = get_session(event.sender_id)
            if not session:
                await event.answer("🔒 Session expired.", alert=True)
                return

            user = get_user_from_session(session)
            if not user:
                await event.answer("🔒 User not found.", alert=True)
                return

            if user.get("in_game", False):
                await event.answer("⚠️ Finish your current game session before accessing account settings.", alert=True)
                return

            opt = "On" if user.get("optional_data", False) else "Off"
            await event.edit(
                "⚙️ **Account Settings**\n\nManage your account preferences.",
                buttons=[
                    [Button.inline("🚪 Log Out", b"settings:logout")],
                    [Button.inline("🗑️ Delete Save Data", b"settings:delete_save")],
                    [Button.inline(f"📸 Optional Data: {opt}", b"settings:toggle_data")]
                ]
            )
        except Exception as e:
            logger.exception("menu:account_settings error: %s", e)
            try:
                await event.answer("An error occurred.", alert=True)
            except Exception:
                pass

    @bot.on(events.CallbackQuery(pattern=b"settings:logout"))
    async def settings_logout_handler(event):
        try:
            session = get_session(event.sender_id)
            if session:
                user = get_user_from_session(session)
                if user and user.get("in_game", False):
                    await event.answer("⚠️ Finish your current game session before logging out.", alert=True)
                    return

            sessions.delete_one({"telegram_id": event.sender_id})
            await event.edit(
                "👋 **Logged Out**\n\n✅ You have been successfully logged out.\n\nUse /start to login again."
            )
        except Exception as e:
            logger.exception("settings:logout error: %s", e)
            try:
                await event.answer("An error occurred during logout.", alert=True)
            except Exception:
                pass

    @bot.on(events.CallbackQuery(pattern=b"settings:delete_save"))
    async def settings_delete_save_handler(event):
        try:
            session = get_session(event.sender_id)
            if session:
                user = get_user_from_session(session)
                if user and user.get("in_game", False):
                    await event.answer("⚠️ Finish your current game session before deleting save data.", alert=True)
                    return

            await event.edit(
                "⚠️ Are you sure you want to delete all saved game data?",
                buttons=[
                    [Button.inline("⚠️ Yes, delete all data", b"settings:confirm_delete")],
                    [Button.inline("❌ Cancel", b"menu:account_settings")]
                ]
            )
        except Exception as e:
            logger.exception("settings:delete_save error: %s", e)
            try:
                await event.answer("An error occurred.", alert=True)
            except Exception:
                pass

    @bot.on(events.CallbackQuery(pattern=b"settings:confirm_delete"))
    async def settings_confirm_delete_handler(event):
        try:
            session = get_session(event.sender_id)
            if not session:
                await event.answer("🔒 Session expired.", alert=True)
                return

            user = get_user_from_session(session)
            if not user:
                await event.answer("🔒 User not found.", alert=True)
                return

            if user.get("in_game", False):
                await event.answer("⚠️ Finish your current game session before deleting save data.", alert=True)
                return

            users.update_one(
                {"uid": session["uid"]},
                {"$unset": {"installed_game": 1, "game_version": 1, "pkmnletsgo": 1,
                            "last_launched": 1}}
            )
            await event.edit("✅ All save data has been deleted.")
        except Exception as e:
            logger.exception("settings:confirm_delete error: %s", e)
            try:
                await event.answer("An error occurred while deleting save data.", alert=True)
            except Exception:
                pass

    @bot.on(events.CallbackQuery(pattern=b"settings:toggle_data"))
    async def settings_toggle_data_handler(event):
        try:
            session = get_session(event.sender_id)
            if not session:
                await event.answer("🔒 Session expired.", alert=True)
                return

            user = get_user_from_session(session)
            if not user:
                await event.answer("🔒 User not found.", alert=True)
                return

            if user.get("in_game", False):
                await event.answer("⚠️ Finish your current game session before toggling optional data.", alert=True)
                return

            new_opt = not user.get("optional_data", False)
            users.update_one({"uid": session["uid"]}, {"$set": {"optional_data": new_opt}})
            status = "On" if new_opt else "Off"
            await event.edit(
                f"📸 **Optional Data**: {status}",
                buttons=[
                    [Button.inline("🚪 Log Out", b"settings:logout")],
                    [Button.inline("🗑️ Delete Save Data", b"settings:delete_save")],
                    [Button.inline(f"📸 Optional Data: {status}", b"settings:toggle_data")]
                ]
            )
        except Exception as e:
            logger.exception("settings:toggle_data error: %s", e)
            try:
                await event.answer("An error occurred.", alert=True)
            except Exception:
                pass

    # --- /game command: shows status of online game or no session ---
    @bot.on(events.NewMessage(pattern="^/game$"))
    async def game_handler(event):
        try:
            if event.is_group:
                return

            user_id = event.sender_id
            session = get_session(user_id)
            if not session:
                await event.respond("🔒 Session expired. Please /start to login.")
                return

            user = get_user_from_session(session)
            if not user:
                await event.respond("🔒 User not found.")
                return

            if user.get("in_game", False):
                version = user.get("game_version", "Unknown")
                await event.respond(
                    f"🎮 You currently have an active game session: Version {version}.\n"
                    "✅ The game is online and active. Use /menu to go back to menu."
                )
                return

            # If not in_game
            installed = user.get("installed_game")
            if not installed:
                await event.respond("ℹ️ You don't have a game installed. Use /installer to install a game.")
                return

            await event.respond(
                f"ℹ️ You have **{installed}** installed, but no active session.\n"
                "Use /menu to launch your game."
            )
        except Exception as e:
            logger.exception("/game handler error: %s", e)
            await event.respond("An error occurred while checking your game status.")
