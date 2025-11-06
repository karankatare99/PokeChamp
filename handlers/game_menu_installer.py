from telethon import events, Button
from database import users, sessions
from utils.functions import messageid_gen

# User states for conversation flow
installer_states = {}
story_state = {}
# Id of the group where media assets are stored
space_id = -1003239018222 

def register_game_handlers(bot):
    
    @bot.on(events.NewMessage(pattern="/menu"))
    async def menu_handler(event):
        user_id = event.sender_id
        
        if event.is_group:
            return
        
        # Check if user is logged in
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond(
                "「 🔒 𝖫𝖮𝖦𝖨𝖭 𝖱𝖤𝖰𝖴𝖨𝖱𝖤𝖣 」\n\n"
                "⚠️ 𝖸𝗈𝗎 𝗇𝖾𝖾𝖽 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝖿𝗂𝗋𝗌𝗍!\n\n"
                "𝖯𝗅𝖾𝖺𝗌𝖾 𝗎𝗌𝖾 /start 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇."
            )
            return

        user = users.find_one({"uid": session["uid"]})
        # Guard: prevent menu during active game
        if user.get("in_game", False):
            await event.respond("⚠️ You have an active game session. Please finish or /save it before accessing the menu.")
            return

        current_version = user.get("installed_game")
        buttons = [
            [Button.inline("🎮 𝖫𝖺𝗎𝗇𝖼𝗁 𝖦𝖺𝗆𝖾", b"menu:launch_game")],
            [Button.inline("⚙️ 𝖠𝖼𝖼𝗈𝗎𝗇𝗍 𝖲𝖾𝗍𝗍𝗂𝗇𝗀𝗌", b"menu:account_settings")]
        ]
        await event.respond(
            f"👋 **Welcome back!**\n\n"
            f"📦 **Installed Game:** {current_version or 'None'}\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n",
            buttons=buttons
        )

    @bot.on(events.NewMessage(pattern="/installer"))
    async def installer_handler(event):
        user_id = event.sender_id
        
        if event.is_group:
            return
        
        # Check if user is logged in
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond(
                "「 🔒 𝖫𝖮𝖦𝖨𝖭 𝖱𝖤𝖰𝖴𝖨𝖱𝖤𝖣 」\n\n"
                "⚠️ 𝖸𝗈𝗎 𝗇𝖾𝖾𝖽 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝖿𝗂𝗋𝗌𝗍!\n\n"
                "𝖯𝗅𝖾𝖺𝗌𝖾 𝗎𝗌𝖾 /start 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇."
            )
            return

        user = users.find_one({"uid": session["uid"]})
        # Guard: prevent installer during active game
        if user.get("in_game", False):
            await event.respond("⚠️ You have an active game session. Please finish or /save it before installing a new game.")
            return

        buttons = [
            [Button.inline("📦 𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 & 𝖤𝖾𝗏𝖾𝖾", b"installer:lets_go")]
        ]
        await event.respond(
            "📦 **Game Installer**\n\n"
            "Select a game to install:",
            buttons=buttons
        )

    @bot.on(events.CallbackQuery(pattern=b"installer:lets_go"))
    async def installer_lets_go_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        await event.edit(
            "💾 **Install Pokémon: Let's Go**\n\n"
            "Choose your version:",
            buttons=[
                [Button.inline("⚡ 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇", b"installer:pikachu")],
                [Button.inline("🦊 𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇", b"installer:eevee")],
                [Button.inline("🔙 𝖡𝖺𝖼𝗄", b"installer:back")]
            ]
        )

    @bot.on(events.CallbackQuery(pattern=b"installer:pikachu"))
    async def installer_pikachu_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        current_version = user.get("game_version")
        
        # Guard: prevent changing game mid-session
        if user.get("in_game", False):
            await event.answer("⚠️ Please finish or /save your current game before reinstalling.", alert=True)
            return

        if current_version == "𝖤𝖾𝗏𝖾𝖾":
            await event.answer(
                "❌ 𝖸𝗈𝗎 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽 𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇.\n"
                "𝖸𝗈𝗎 𝖼𝖺𝗇'𝗍 𝗂𝗇𝗌𝗍𝖺𝗅𝗅 𝖻𝗈𝗍𝗁 𝗏𝖾𝗋𝗌𝗂𝗈𝗇𝗌.",
                alert=True
            )
            return
        if current_version == "𝖯𝗂𝗄𝖺𝖼𝗁𝗎":
            await event.answer("ℹ️ 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇 𝗂𝗌 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽.", alert=True)
            return
        
        users.update_one(
            {"uid": session["uid"]},
            {
                "$set": {
                    "installed_game": "𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈",
                    "game_version": "𝖯𝗂𝗄𝖺𝖼𝗁𝗎",
                    "pkmnletsgo": {"pikachu": {}}
                }
            }
        )
        
        await event.edit(
            "「 ✅ 𝖨𝖭𝖲𝖳𝖠𝖫𝖫𝖠𝖳𝖨𝖮𝖭 𝖢𝖮𝖬𝖯𝖫𝖤𝖳𝖤 」\n\n"
            "⚡ **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎** has been successfully installed!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🎮 You can now launch the game from /menu!",
            buttons=[[Button.inline("🎮 Go to Menu", b"menu:account_settings")]]
        )

    @bot.on(events.CallbackQuery(pattern=b"installer:eevee"))
    async def installer_eevee_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        current_version = user.get("game_version")
        
        # Guard: prevent changing game mid-session
        if user.get("in_game", False):
            await event.answer("⚠️ Please finish or /save your current game before reinstalling.", alert=True)
            return

        if current_version == "𝖯𝗂𝗄𝖺𝖼𝗁𝗎":
            await event.answer("❌ 𝖸𝗈𝗎 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇.\n"
                               "𝖸𝗈𝗎 𝖼𝖺𝗇'𝗍 𝗂𝗇𝗌𝗍𝖺𝗅𝗅 𝖻𝗈𝗍𝗁 𝗏𝖾𝗋𝗌𝗂𝗈𝗇𝗌.",
                               alert=True)
            return
        if current_version == "𝖤𝖾𝗏𝖾𝖾":
            await event.answer("ℹ️ 𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇 𝗂𝗌 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽.", alert=True)
            return
        
        users.update_one(
            {"uid": session["uid"]},
            {
                "$set": {
                    "installed_game": "𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈",
                    "game_version": "𝖤𝖾𝗏𝖾𝖾",
                    "pkmnletsgo": {"eevee": {}}
                }
            }
        )
        
        await event.edit(
            "「 ✅ 𝖨𝖭𝖲𝖳𝖠𝖫𝖫𝖠𝖳𝖨𝖮𝖭 𝖢𝖮𝖬𝖯𝖫𝖤𝖳𝖤 」\n\n"
            "🦊 **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖤𝖾𝗏𝖾𝖾** has been successfully installed!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🎮 You can now launch the game from /menu!",
            buttons=[[Button.inline("🎮 Go to Menu", b"menu:account_settings")]]
        )

    @bot.on(events.CallbackQuery(pattern=b"installer:back"))
    async def installer_back_handler(event):
        user_id = event.sender_id
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        installed_game = user.get("installed_game")
        
        buttons = [
            [Button.inline("📦 𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 & 𝖤𝖾𝗏𝖾𝖾", b"installer:lets_go")]
        ]
        await event.edit(
            "📦 **Game Installer**\n\n"
            "Select a game to install:",
            buttons=buttons
        )

    @bot.on(events.CallbackQuery(pattern=b"menu:account_settings"))
    async def account_settings_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return

        user = users.find_one({"uid": session["uid"]})
        # Guard: prevent settings during active game
        if user.get("in_game", False):
            await event.answer("⚠️ Finish or /save your current game before accessing account settings.", alert=True)
            return

        await event.edit(
            "⚙️ **Account Settings**\n\n"
            "Manage your account preferences.",
            buttons=[
                [Button.inline("🚪 𝖫𝗈𝗀 𝖮𝗎𝗍", b"settings:logout")],
                [Button.inline("🗑️ 𝖣𝖾𝗅𝖾𝗍𝖾 𝖲𝖺𝗏𝖾 𝖣𝖺𝗍𝖺", b"settings:delete_save")],
                [Button.inline(f"📸 𝖮𝗉𝗍𝗂𝗈𝗇𝖺𝗅 𝖣𝖺𝗍𝖺: {'On' if user.get('optional_data', False) else 'Off'}", b"settings:toggle_data")]
            ]
        )

    @bot.on(events.CallbackQuery(pattern=b"settings:logout"))
    async def settings_logout_handler(event):
        user_id = event.sender_id
        
        # Guard: prevent logout during active game
        session = sessions.find_one({"telegram_id": user_id})
        if session:
            user = users.find_one({"uid": session["uid"]})
            if user.get("in_game", False):
                await event.answer("⚠️ Finish or /save your current game before logging out.", alert=True)
                return

        # Remove session
        sessions.delete_one({"telegram_id": user_id})
        await event.edit(
            "「 👋 𝖫𝖮𝖦𝖦𝖤𝖣 𝖮𝗎𝗍 」\n\n"
            "✅ You have been successfully logged out.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "𝖴𝗌𝖾 /start to login again."
        )

    @bot.on(events.CallbackQuery(pattern=b"settings:delete_save"))
    async def settings_delete_save_handler(event):
        user_id = event.sender_id
        
        # Guard: prevent delete during active game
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
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return

        user = users.find_one({"uid": session["uid"]})
        # Guard: prevent delete during active game
        if user.get("in_game", False):
            await event.answer("⚠️ Finish or /save your current game before deleting save data.", alert=True)
            return

        users.update_one({"uid": session["uid"]}, {"$unset": {"installed_game": "", "game_version": "", "pkmnletsgo": ""}})
        await event.edit("✅ All save data has been deleted.")
    
    @bot.on(events.CallbackQuery(pattern=b"settings:toggle_data"))
    async def settings_toggle_data_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return

        user = users.find_one({"uid": session["uid"]})
        # Guard: prevent toggle during active game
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
                [Button.inline(f"📸 𝖮𝗉𝗍𝗂𝗈𝗇𝖺𝗑 𝖣𝖺𝗍𝖺: {status}", b"settings:toggle_data")]
            ]
    )
