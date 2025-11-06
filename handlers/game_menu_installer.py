import logging
from datetime import datetime
from telethon import events, Button
from database import users, sessions
from utils.functions import messageid_gen  # if you use this elsewhere

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# User states for conversation flow (kept for future use)
installer_states = {}
story_state = {}
# Id of the group where media assets are stored
space_id = -1003239018222

# Helper: safe DB lookups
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

def format_installed_game(user):
    if not user:
        return "None"
    return user.get("installed_game", "None")

# Standardized game version values to avoid mismatches:
PIKACHU = "Pikachu"
EEVEE = "Eevee"

def register_game_handlers(bot):
    # ----- /menu -----
    @bot.on(events.NewMessage(pattern="^/menu$"))
    async def menu_handler(event):
        try:
            if event.is_group:
                return

            user_id = event.sender_id
            session = get_session(user_id)
            if not session:
                await event.respond(
                    "🔒 **LOGIN REQUIRED**\n\nYou must log in first. Use /start to login."
                )
                return

            user = get_user_from_session(session)
            if not user:
                await event.respond("🔒 Session user not found. Use /start to login.")
                return

            if user.get("in_game", False):
                await event.respond("⚠️ You have an active game session. Please finish or /save it before accessing the menu.")
                return

            current_version = format_installed_game(user)
            buttons = [
                [Button.inline("🎮 Launch Game", b"menu:launch_game")],
                [Button.inline("⚙️ Account Settings", b"menu:account_settings")]
            ]
            await event.respond(
                f"👋 **Welcome back!**\n\n📦 **Installed Game:** {current_version}\n\n━━━━━━━━━━━━━━━━━━━━",
                buttons=buttons
            )
        except Exception as e:
            logger.exception("Error in /menu handler: %s", e)
            await event.respond("An unexpected error occurred while opening the menu.")

    # ----- /installer -----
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
                await event.respond("🔒 Session user not found. Use /start to login.")
                return

            if user.get("in_game", False):
                await event.respond("⚠️ You have an active game session. Please finish or /save it before installing a new game.")
                return

            await event.respond(
                "📦 **Game Installer**\n\nSelect a game to install:",
                buttons=[[Button.inline("📦 Pokémon: Let's Go Pikachu & Eevee", b"installer:lets_go")]]
            )
        except Exception as e:
            logger.exception("Error in /installer handler: %s", e)
            await event.respond("An unexpected error occurred while opening the installer.")

    # ----- installer callbacks -----
    @bot.on(events.CallbackQuery(pattern=b"installer:lets_go"))
    async def installer_lets_go_handler(event):
        try:
            session = get_session(event.sender_id)
            if not session:
                await event.answer("🔒 Session expired.", alert=True)
                return

            await event.edit(
                "💾 **Install Pokémon: Let's Go**\n\nChoose your version:",
                buttons=[
                    [Button.inline("⚡ Pikachu Version", b"installer:pikachu")],
                    [Button.inline("🦊 Eevee Version", b"installer:eevee")],
                    [Button.inline("🔙 Back", b"installer:back")]
                ]
            )
        except Exception as e:
            logger.exception("installer:lets_go error: %s", e)
            # If edit fails, try answering to clear spinner
            try:
                await event.answer("An error occurred.", alert=True)
            except Exception:
                pass

    @bot.on(events.CallbackQuery(pattern=b"installer:pikachu"))
    async def installer_pikachu_handler(event):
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
                await event.answer("⚠️ Please finish or /save your current game before reinstalling.", alert=True)
                return

            current_version = user.get("game_version")
            if current_version == EEVEE:
                await event.answer("❌ You already installed Eevee version. You can't install both versions.", alert=True)
                return
            if current_version == PIKACHU:
                await event.answer("ℹ️ Pikachu version is already installed.", alert=True)
                return

            users.update_one(
                {"uid": session["uid"]},
                {"$set": {
                    "installed_game": "Pokémon: Let's Go",
                    "game_version": PIKACHU,
                    "pkmnletsgo": {"pikachu": {}}
                }}
            )
            await event.edit(
                "✅ **INSTALLATION COMPLETE**\n\n⚡ Pokémon: Let's Go — Pikachu has been installed!\n\n🎮 You can now launch the game from /menu!",
                buttons=[[Button.inline("🎮 Go to Menu", b"menu:account_settings")]]
            )
        except Exception as e:
            logger.exception("installer:pikachu error: %s", e)
            try:
                await event.answer("An error occurred while installing.", alert=True)
            except Exception:
                pass

    @bot.on(events.CallbackQuery(pattern=b"installer:eevee"))
    async def installer_eevee_handler(event):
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
                await event.answer("⚠️ Please finish or /save your current game before reinstalling.", alert=True)
                return

            current_version = user.get("game_version")
            if current_version == PIKACHU:
                await event.answer("❌ You already installed Pikachu version. You can't install both versions.", alert=True)
                return
            if current_version == EEVEE:
                await event.answer("ℹ️ Eevee version is already installed.", alert=True)
                return

            users.update_one(
                {"uid": session["uid"]},
                {"$set": {
                    "installed_game": "Pokémon: Let's Go",
                    "game_version": EEVEE,
                    "pkmnletsgo": {"eevee": {}}
                }}
            )
            await event.edit(
                "✅ **INSTALLATION COMPLETE**\n\n🦊 Pokémon: Let's Go — Eevee has been installed!\n\n🎮 You can now launch the game from /menu!",
                buttons=[[Button.inline("🎮 Go to Menu", b"menu:account_settings")]]
            )
        except Exception as e:
            logger.exception("installer:eevee error: %s", e)
            try:
                await event.answer("An error occurred while installing.", alert=True)
            except Exception:
                pass

    @bot.on(events.CallbackQuery(pattern=b"installer:back"))
    async def installer_back_handler(event):
        try:
            session = get_session(event.sender_id)
            if not session:
                await event.answer("🔒 Session expired.", alert=True)
                return

            await event.edit(
                "📦 **Game Installer**\n\nSelect a game to install:",
                buttons=[[Button.inline("📦 Pokémon: Let's Go Pikachu & Eevee", b"installer:lets_go")]]
            )
        except Exception as e:
            logger.exception("installer:back error: %s", e)
            try:
                await event.answer("An error occurred.", alert=True)
            except Exception:
                pass

    # ----- account settings -----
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
                await event.answer("⚠️ Finish or /save your current game before accessing account settings.", alert=True)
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
            # guard against logout during in-game
            session = get_session(event.sender_id)
            if session:
                user = get_user_from_session(session)
                if user and user.get("in_game", False):
                    await event.answer("⚠️ Finish or /save your current game before logging out.", alert=True)
                    return

            sessions.delete_one({"telegram_id": event.sender_id})
            await event.edit(
                "👋 **LOGGED OUT**\n\n✅ You have been successfully logged out.\n\nUse /start to login again."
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
                    await event.answer("⚠️ Finish or /save your current game before deleting save data.", alert=True)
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
                await event.answer("⚠️ Finish or /save your current game before deleting save data.", alert=True)
                return

            # Unset saved game fields
            users.update_one(
                {"uid": session["uid"]},
                {"$unset": {"installed_game": 1, "game_version": 1, "pkmnletsgo": 1, "last_save": 1, "save_data": 1}}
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
                await event.answer("⚠️ Finish or /save your current game before toggling optional data.", alert=True)
                return

            optional_data = not user.get("optional_data", False)
            users.update_one({"uid": session["uid"]}, {"$set": {"optional_data": optional_data}})
            status = "On" if optional_data else "Off"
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

    # ----- menu:launch_game (was missing) -----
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
                await event.answer("⚠️ You already have an active game session. Please finish or /save it.", alert=True)
                return

            # Start / launch the game — minimal example toggles in_game = True and sends first screen
            users.update_one({"uid": session["uid"]}, {"$set": {"in_game": True, "last_launched": datetime.utcnow()}})

            # Example first screen: customize with your actual game-start flow
            await event.edit(
                "🎮 **Game Started**\n\nWelcome to your game! Use /game to view status or /save to save and exit.",
                buttons=[[Button.inline("🔙 Back to Menu", b"menu:account_settings")]]
            )
        except Exception as e:
            logger.exception("menu:launch_game error: %s", e)
            try:
                await event.answer("An error occurred while launching the game.", alert=True)
            except Exception:
                pass

    # ----- /save command: save current game and exit -----
    @bot.on(events.NewMessage(pattern="^/save$"))
    async def save_handler(event):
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

            if not user.get("in_game", False):
                await event.respond("ℹ️ You do not have an active game session to save.")
                return

            # Example: create a save snapshot. Extend as needed with real game state.
            save_data = {
                "saved_at": datetime.utcnow(),
                "game_version": user.get("game_version"),
                "pkmnletsgo": user.get("pkmnletsgo", {}),
                # add more fields you want to persist as part of the save
            }
            users.update_one(
                {"uid": session["uid"]},
                {"$set": {"in_game": False, "last_save": datetime.utcnow(), "save_data": save_data}}
            )

            await event.respond("✅ Game saved successfully. You have exited the active session. Use /menu to continue.")
        except Exception as e:
            logger.exception("/save handler error: %s", e)
            await event.respond("An error occurred while saving your game.")

    # ----- /game command: resume or show status -----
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
                # Show in-game summary (or resume UI)
                await event.respond("🎮 You currently have an active game session. Use /save to save & exit, or continue playing.")
                return

            # If not in_game, but a save exists, show save summary and offer to resume / launch
            save_data = user.get("save_data")
            if save_data:
                saved_at = user.get("last_save")
                saved_str = saved_at.strftime("%Y-%m-%d %H:%M UTC") if saved_at else "Unknown"
                await event.respond(
                    f"💾 Last save: {saved_str}\n"
                    f"Version: {save_data.get('game_version', 'Unknown')}\n"
                    "Use /menu to launch the game again."
                )
                return

            # Nothing installed/saved
            installed = user.get("installed_game")
            if not installed:
                await event.respond("ℹ️ You don't have a game installed. Use /installer to install a game.")
                return

            await event.respond("ℹ️ No active session found. Use /menu to launch your installed game.")
        except Exception as e:
            logger.exception("/game handler error: %s", e)
            await event.respond("An error occurred while checking your game status.")
