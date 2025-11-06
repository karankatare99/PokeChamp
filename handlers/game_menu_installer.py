from telethon import TelegramClient, events, Button
from database import users, sessions
from utils.functions import messageid_gen

# User states for conversation flow
installer_states = {}
story_state = {}
# Id of the group where media assets are stored
space_id = -1003239018222

def register_game_handlers(bot: TelegramClient):
    @bot.on(events.NewMessage(pattern="/menu"))
    async def menu_handler(event):
        user_id = event.sender_id
        if event.is_group:
            return

        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond(
                "「 🔒 LOGIN REQUIRED 」\n\n"
                "⚠️ You need to log in first!\n\n"
                "Please use /start to login."
            )
            return

        user = users.find_one({"uid": session["uid"]})
        if user.get("in_game", False):
            await event.respond(
                "⚠️ You have an active game session. Please finish or /save it before accessing the menu."
            )
            return

        current_version = user.get("installed_game") or "None"
        buttons = [
            [Button.inline("🎮 Launch Game", b"menu:launch_game")],
            [Button.inline("⚙️ Account Settings", b"menu:account_settings")]
        ]
        await event.respond(
            f"👋 **Welcome back!**\n\n"
            f"📦 **Installed Game:** {current_version}\n\n"
            "━━━━━━━━━━━━━━━━━━━━",
            buttons=buttons
        )

    @bot.on(events.NewMessage(pattern="/installer"))
    async def installer_handler(event):
        user_id = event.sender_id
        if event.is_group:
            return

        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond(
                "「 🔒 LOGIN REQUIRED 」\n\n"
                "⚠️ You need to log in first!\n\n"
                "Please use /start to login."
            )
            return

        user = users.find_one({"uid": session["uid"]})
        if user.get("in_game", False):
            await event.respond(
                "⚠️ You have an active game session. Please finish or /save it before installing a new game."
            )
            return

        buttons = [
            [Button.inline("📦 Pokémon: Let's Go Pikachu & Eevee", b"installer:lets_go")]
        ]
        await event.respond(
            "📦 **Game Installer**\n\nSelect a game to install:",
            buttons=buttons
        )

    @bot.on(events.CallbackQuery(pattern=b"installer:lets_go"))
    async def installer_lets_go_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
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

    @bot.on(events.CallbackQuery(pattern=b"installer:pikachu"))
    async def installer_pikachu_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 Session expired.", alert=True)
            return

        user = users.find_one({"uid": session["uid"]})
        if user.get("in_game", False):
            await event.answer("⚠️ Please finish or /save your current game before reinstalling.", alert=True)
            return

        current_version = user.get("game_version")
        if current_version == "Eevee":
            await event.answer(
                "❌ You already installed Eevee version. You can’t install both versions.",
                alert=True
            )
            return
        if current_version == "Pikachu":
            await event.answer("ℹ️ Pikachu version is already installed.", alert=True)
            return

        users.update_one(
            {"uid": session["uid"]},
            {"$set": {
                "installed_game": "Pokémon: Let’s Go",
                "game_version": "Pikachu",
                "pkmnletsgo": {"pikachu": {}}
            }}
        )
        await event.edit(
            "「 ✅ INSTALLATION COMPLETE 」\n\n"
            "⚡ **Pokémon: Let’s Go Pikachu** has been successfully installed!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🎮 You can now launch the game from /menu!",
            buttons=[[Button.inline("🎮 Go to Menu", b"menu:account_settings")]]
        )

    @bot.on(events.CallbackQuery(pattern=b"installer:eevee"))
    async def installer_eevee_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 Session expired.", alert=True)
            return

        user = users.find_one({"uid": session["uid"]})
        if user.get("in_game", False):
            await event.answer("⚠️ Please finish or /save your current game before reinstalling.", alert=True)
            return

        current_version = user.get("game_version")
        if current_version == "Pikachu":
            await event.answer(
                "❌ You already installed Pikachu version. You can’t install both versions.",
                alert=True
            )
            return
        if current_version == "Eevee":
            await event.answer("ℹ️ Eevee version is already installed.", alert=True)
            return

        users.update_one(
            {"uid": session["uid"]},
            {"$set": {
                "installed_game": "Pokémon: Let’s Go",
                "game_version": "Eevee",
                "pkmnletsgo": {"eevee": {}}
            }}
        )
        await event.edit(
            "「 ✅ INSTALLATION COMPLETE 」\n\n"
            "🦊 **Pokémon: Let’s Go Eevee** has been successfully installed!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🎮 You can now launch the game from /menu!",
            buttons=[[Button.inline("🎮 Go to Menu", b"menu:account_settings")]]
        )

    @bot.on(events.CallbackQuery(pattern=b"installer:back"))
    async def installer_back_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 Session expired.", alert=True)
            return

        buttons = [
            [Button.inline("📦 Pokémon: Let’s Go Pikachu & Eevee", b"installer:lets_go")]
        ]
        await event.edit(
            "📦 **Game Installer**\n\nSelect a game to install:",
            buttons=buttons
        )

    @bot.on(events.CallbackQuery(pattern=b"menu:account_settings"))
    async def account_settings_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 Session expired.", alert=True)
            return

        user = users.find_one({"uid": session["uid"]})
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

    @bot.on(events.CallbackQuery(pattern=b"settings:logout"))
    async def settings_logout_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if session:
            user = users.find_one({"uid": session["uid"]})
            if user.get("in_game", False):
                await event.answer("⚠️ Finish or /save your current game before logging out.", alert=True)
                return

        sessions.delete_one({"telegram_id": user_id})
        await event.edit(
            "「 👋 LOGGED OUT 」\n\n"
            "✅ You have been successfully logged out.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "Use /start to login again."
        )

    @bot.on(events.CallbackQuery(pattern=b"settings:delete_save"))
    async def settings_delete_save_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if session:
            user = users.find_one({"uid": session["uid"]})
            if user.get("in_game", False):
                await event.answer("⚠️ Finish or /save your current game before deleting save data.", alert=True)
                return

        await event.edit(
            "⚠️ Are you sure you want to delete all saved game data?",
            buttons=[
                [Button.inline("⚠️ Yes, delete all data", b"settings:confirm_delete")],
                [Button.inline("❌ Cancel", b"menu:account_settings")]
            ]
        )

    @bot.on(events.CallbackQuery(pattern=b"settings:confirm_delete"))
    async def settings_confirm_delete_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 Session expired.", alert=True)
            return

        user = users.find_one({"uid": session["uid"]})
        if user.get("in_game", False):
            await event.answer("⚠️ Finish or /save your current game before deleting save data.", alert=True)
            return

        users.update_one(
            {"uid": session["uid"]},
            {"$unset": {
                "installed_game": "",
                "game_version": "",
                "pkmnletsgo": ""
            }}
        )
        await event.edit("✅ All save data has been deleted.")

    @bot.on(events.CallbackQuery(pattern=b"settings:toggle_data"))
    async def settings_toggle_data_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 Session expired.", alert=True)
            return

        user = users.find_one({"uid": session["uid"]})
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

    @bot.on(events.CallbackQuery(pattern=b"menu:launch_game"))
    async def menu_launch_game_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 Session expired. Please /start to login.", alert=True)
            return

        user = users.find_one({"uid": session["uid"]})
        if user.get("in_game", False):
            await event.answer("⚠️ You already have an active game session. Please finish or /save it.", alert=True)
            return

        # Here: your logic to launch the game
        # For example, mark in_game = True, send the first game screen etc.
        users.update_one({"uid": session["uid"]}, {"$set": {"in_game": True}})

        await event.edit(
            "🎮 Launching your game now…\n\nGood luck and have fun!",
            buttons=[[Button.inline("🔙 Back to Menu", b"menu:account_settings")]]
        )

# Example of how to set up the bot:
# client = TelegramClient('session_name', api_id, api_hash)
# register_game_handlers(client)
# client.start()
# client.run_until_disconnected()
