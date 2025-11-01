from telethon import events, Button
from database import users, sessions

# User states for conversation flow
installer_states = {}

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
                "𝖯𝗅𝖾𝖺𝗌𝖾 𝗎𝗌𝖾 /start 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝗈𝗋 𝖼𝗋𝖾𝖺𝗍𝖾 𝖺𝗇 𝖺𝖼𝖼𝗈𝗎𝗇𝗍."
            )
            return
        
        buttons = [
            [Button.inline("🎮 𝖦𝖺𝗆𝖾 𝖲𝖾𝗅𝖾𝖼𝗍𝗂𝗈𝗇", b"menu:game_selection")],
            [Button.inline("⚙️ 𝖠𝖼𝖼𝗈𝗎𝗇𝗍 𝖲𝖾𝗍𝗍𝗂𝗇𝗀𝗌", b"menu:account_settings")]
        ]
        
        await event.respond(
            "「 📋 𝖬𝖠𝖨𝖭 𝖬𝖤𝖭𝖴 」\n\n"
            "𝖯𝗅𝖾𝖺𝗌𝖾 𝗌𝖾𝗅𝖾𝖼𝗍 𝖺𝗇 𝗈𝗉𝗍𝗂𝗈𝗇:\n\n"
            "🎮 **𝖦𝖺𝗆𝖾 𝖲𝖾𝗅𝖾𝖼𝗍𝗂𝗈𝗇** - 𝖵𝗂𝖾𝗐 & 𝗅𝖺𝗎𝗇𝖼𝗁 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽 𝗀𝖺𝗆𝖾𝗌\n"
            "⚙️ **𝖠𝖼𝖼𝗈𝗎𝗇𝗍 𝖲𝖾𝗍𝗍𝗂𝗇𝗀𝗌** - 𝖬𝖺𝗇𝖺𝗀𝖾 𝗒𝗈𝗎𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍\n\n"
            "━━━━━━━━━━━━━━━━━━━━",
            buttons=buttons
        )
    
    # ===== INSTALLER COMMAND =====
    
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
                "𝖯𝗅𝖾𝖺𝗌𝖾 𝗎𝗌𝖾 /start 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝗈𝗋 𝖼𝗋𝖾𝖺𝗍𝖾 𝖺𝗇 𝖺𝖼𝖼𝗈𝗎𝗇𝗍."
            )
            return
        
        buttons = [
            [Button.inline("📦 𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 & 𝖤𝖾𝗏𝖾𝖾", b"installer:lets_go")]
        ]
        
        await event.respond(
            "「 📥 𝖦𝖠𝖬𝖤 𝖨𝖭𝖲𝖳𝖠𝖫𝖫𝖤𝖱 」\n\n"
            "𝖠𝗏𝖺𝗂𝗅𝖺𝖻𝗅𝖾 𝗀𝖺𝗆𝖾 𝗍𝗂𝗍𝗅𝖾𝗌:\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "📦 **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 & 𝖤𝖾𝗏𝖾𝖾**\n"
            "   𝖤𝗑𝗉𝗅𝗈𝗋𝖾 𝗍𝗁𝖾 𝖪𝖺𝗇𝗍𝗈 𝗋𝖾𝗀𝗂𝗈𝗇 𝗐𝗂𝗍𝗁 𝗒𝗈𝗎𝗋 𝗉𝖺𝗋𝗍𝗇𝖾𝗋!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "𝖲𝖾𝗅𝖾𝖼𝗍 𝖺 𝗀𝖺𝗆𝖾 𝗍𝗈 𝗂𝗇𝗌𝗍𝖺𝗅𝗅:",
            buttons=buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"installer:lets_go"))
    async def installer_lets_go_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        buttons = [
            [Button.inline("⚡ 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇", b"installer:pikachu")],
            [Button.inline("🦊 𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇", b"installer:eevee")],
            [Button.inline("🔙 𝖡𝖺𝖼𝗄", b"installer:back")]
        ]
        
        await event.edit(
            "「 📦 𝖯𝖮𝖪É𝖬𝖮𝖭: 𝖫𝖤𝖳'𝖲 𝖦𝖮 」\n\n"
            "𝖢𝗁𝗈𝗈𝗌𝖾 𝗒𝗈𝗎𝗋 𝗏𝖾𝗋𝗌𝗂𝗈𝗇:\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⚡ **𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇**\n"
            "   𝖳𝖾𝖺𝗆 𝗎𝗉 𝗐𝗂𝗍𝗁 𝗍𝗁𝖾 𝗂𝖼𝗈𝗇𝗂𝖼 𝖾𝗅𝖾𝖼𝗍𝗋𝗂𝖼 𝗆𝗈𝗎𝗌𝖾!\n\n"
            "🦊 **𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇**\n"
            "   𝖠𝖽𝗏𝖾𝗇𝗍𝗎𝗋𝖾 𝗐𝗂𝗍𝗁 𝗍𝗁𝖾 𝖾𝗏𝗈𝗅𝗎𝗍𝗂𝗈𝗇 𝖯𝗈𝗄é𝗆𝗈𝗇!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⚠️ 𝖸𝗈𝗎 𝖼𝖺𝗇 𝗈𝗇𝗅𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅 𝗈𝗇𝖾 𝗏𝖾𝗋𝗌𝗂𝗈𝗇.",
            buttons=buttons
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
        
        # Check if Eevee version is already installed
        if current_version == "𝖤𝖾𝗏𝖾𝖾":
            await event.answer(
                "❌ 𝖸𝗈𝗎 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽 𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇.\n𝖸𝗈𝗎 𝖼𝖺𝗇'𝗍 𝗂𝗇𝗌𝗍𝖺𝗅𝗅 𝖻𝗈𝗍𝗁 𝗏𝖾𝗋𝗌𝗂𝗈𝗇𝗌.",
                alert=True
            )
            return
        
        # Check if Pikachu is already installed
        if current_version == "𝖯𝗂𝗄𝖺𝖼𝗁𝗎":
            await event.answer("ℹ️ 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇 𝗂𝗌 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽.", alert=True)
            return
        
        # Install Pikachu version
        users.update_one(
            {"uid": session["uid"]},
            {
                "$set": {
                    "installed_game": "𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈",
                    "game_version": "𝖯𝗂𝗄𝖺𝖼𝗁𝗎"
                }
            }
        )
        
        await event.edit(
            "「 ✅ 𝖨𝖭𝖲𝖳𝖠𝖫𝖫𝖠𝖳𝖨𝖮𝖭 𝖢𝖮𝖬𝖯𝖫𝖤𝖳𝖤 」\n\n"
            "⚡ **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎** 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇\n"
            "   𝗌𝗎𝖼𝖼𝖾𝗌𝗌𝖿𝗎𝗅𝗅𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "📥 𝖨𝗇𝗌𝗍𝖺𝗅𝗅𝖺𝗍𝗂𝗈𝗇 𝖼𝗈𝗆𝗉𝗅𝖾𝗍𝖾!\n"
            "✨ 𝖦𝖺𝗆𝖾 𝖽𝖺𝗍𝖺 𝗌𝖺𝗏𝖾𝖽 𝗍𝗈 𝗒𝗈𝗎𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🎮 𝖸𝗈𝗎 𝖼𝖺𝗇 𝗇𝗈𝗐 𝗅𝖺𝗎𝗇𝖼𝗁 𝗍𝗁𝖾 𝗀𝖺𝗆𝖾 𝖿𝗋𝗈𝗆 /menu!",
            buttons=[[Button.inline("🎮 𝖮𝗉𝖾𝗇 𝖬𝖾𝗇𝗎", b"menu:back")]]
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
        
        # Check if Pikachu version is already installed
        if current_version == "𝖯𝗂𝗄𝖺𝖼𝗁𝗎":
            await event.answer(
                "❌ 𝖸𝗈𝗎 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇.\n𝖸𝗈𝗎 𝖼𝖺𝗇'𝗍 𝗂𝗇𝗌𝗍𝖺𝗅𝗅 𝖻𝗈𝗍𝗁 𝗏𝖾𝗋𝗌𝗂𝗈𝗇𝗌.",
                alert=True
            )
            return
        
        # Check if Eevee is already installed
        if current_version == "𝖤𝖾𝗏𝖾𝖾":
            await event.answer("ℹ️ 𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇 𝗂𝗌 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽.", alert=True)
            return
        
        # Install Eevee version
        users.update_one(
            {"uid": session["uid"]},
            {
                "$set": {
                    "installed_game": "𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈",
                    "game_version": "𝖤𝖾𝗏𝖾𝖾"
                }
            }
        )
        
        await event.edit(
            "「 ✅ 𝖨𝖭𝖲𝖳𝖠𝖫𝖫𝖠𝖳𝖨𝖮𝖭 𝖢𝖮𝖬𝖯𝖫𝖤𝖳𝖤 」\n\n"
            "🦊 **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖤𝖾𝗏𝖾𝖾** 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇\n"
            "   𝗌𝗎𝖼𝖼𝖾𝗌𝗌𝖿𝗎𝗅𝗅𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "📥 𝖨𝗇𝗌𝗍𝖺𝗅𝗅𝖺𝗍𝗂𝗈𝗇 𝖼𝗈𝗆𝗉𝗅𝖾𝗍𝖾!\n"
            "✨ 𝖦𝖺𝗆𝖾 𝖽𝖺𝗍𝖺 𝗌𝖺𝗏𝖾𝖽 𝗍𝗈 𝗒𝗈𝗎𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🎮 𝖸𝗈𝗎 𝖼𝖺𝗇 𝗇𝗈𝗐 𝗅𝖺𝗎𝗇𝖼𝗁 𝗍𝗁𝖾 𝗀𝖺𝗆𝖾 𝖿𝗋𝗈𝗆 /menu!",
            buttons=[[Button.inline("🎮 𝖮𝗉𝖾𝗇 𝖬𝖾𝗇𝗎", b"menu:back")]]
        )
    
    @bot.on(events.CallbackQuery(pattern=b"installer:back"))
    async def installer_back_handler(event):
        buttons = [
            [Button.inline("📦 𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 & 𝖤𝖾𝗏𝖾𝖾", b"installer:lets_go")]
        ]
        
        await event.edit(
            "「 📥 𝖦𝖠𝖬𝖤 𝖨𝖭𝖲𝖳𝖠𝖫𝖫𝖤𝖱 」\n\n"
            "𝖠𝗏𝖺𝗂𝗅𝖺𝖻𝗅𝖾 𝗀𝖺𝗆𝖾 𝗍𝗂𝗍𝗅𝖾𝗌:\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "📦 **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 & 𝖤𝖾𝗏𝖾𝖾**\n"
            "   𝖤𝗑𝗉𝗅𝗈𝗋𝖾 𝗍𝗁𝖾 𝖪𝖺𝗇𝗍𝗈 𝗋𝖾𝗀𝗂𝗈𝗇 𝗐𝗂𝗍𝗁 𝗒𝗈𝗎𝗋 𝗉𝖺𝗋𝗍𝗇𝖾𝗋!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "𝖲𝖾𝗅𝖾𝖼𝗍 𝖺 𝗀𝖺𝗆𝖾 𝗍𝗈 𝗂𝗇𝗌𝗍𝖺𝗅𝗅:",
            buttons=buttons
        )𝗍𝗂𝗇𝗀𝗌** - 𝖬𝖺𝗇𝖺𝗀𝖾 𝗒𝗈𝗎𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍\n\n"
            "━━━━━━━━━━━━━━━━━━━━",
            buttons=buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"menu:game_selection"))
    async def game_selection_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽. 𝖯𝗅𝖾𝖺𝗌𝖾 /start 𝖺𝗀𝖺𝗂𝗇.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        installed_game = user.get("installed_game")
        game_version = user.get("game_version")
        
        if not installed_game:
            await event.edit(
                "「 🎮 𝖦𝖠𝖬𝖤 𝖲𝖤𝖫𝖤𝖢𝖳𝖨𝖮𝖭 」\n\n"
                "📭 𝖸𝗈𝗎 𝗁𝖺𝗏𝖾 **𝟢 𝗀𝖺𝗆𝖾𝗌** 𝗅𝗈𝖺𝖽𝖾𝖽.\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "𝖴𝗌𝖾 /installer 𝗍𝗈 𝗂𝗇𝗌𝗍𝖺𝗅𝗅 𝖺 𝗀𝖺𝗆𝖾!",
                buttons=[[Button.inline("🔙 𝖡𝖺𝖼𝗄 𝗍𝗈 𝖬𝖾𝗇𝗎", b"menu:back")]]
            )
            return
        
        game_display = f"{installed_game} ({game_version} 𝖵𝖾𝗋𝗌𝗂𝗈𝗇)"
        
        buttons = [
            [Button.inline(f"▶️ {game_display}", b"game:launch")],
            [Button.inline("🔙 𝖡𝖺𝖼𝗄 𝗍𝗈 𝖬𝖾𝗇𝗎", b"menu:back")]
        ]
        
        await event.edit(
            "「 🎮 𝖦𝖠𝖬𝖤 𝖲𝖤𝖫𝖤𝖢𝖳𝖨𝖮𝖭 」\n\n"
            f"📦 **𝖨𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽 𝖦𝖺𝗆𝖾𝗌:**\n\n"
            f"  • {game_display}\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "𝖲𝖾𝗅𝖾𝖼𝗍 𝖺 𝗀𝖺𝗆𝖾 𝗍𝗈 𝗅𝖺𝗎𝗇𝖼𝗁:",
            buttons=buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"game:launch"))
    async def game_launch_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        game_version = user.get("game_version", "𝖴𝗇𝗄𝗇𝗈𝗐𝗇")
        
        await event.edit(
            "「 ✅ 𝖦𝖠𝖬𝖤 𝖫𝖠𝖴𝖭𝖢𝖧𝖤𝖣 」\n\n"
            f"🎮 𝖫𝖺𝗎𝗇𝖼𝗁𝗂𝗇𝗀 **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 {game_version}**...\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "✨ 𝖦𝖺𝗆𝖾 𝗌𝗍𝖺𝗋𝗍𝖾𝖽 𝗌𝗎𝖼𝖼𝖾𝗌𝗌𝖿𝗎𝗅𝗅𝗒!\n"
            "𝖤𝗇𝗃𝗈𝗒 𝗒𝗈𝗎𝗋 𝖺𝖽𝗏𝖾𝗇𝗍𝗎𝗋𝖾!",
            buttons=[[Button.inline("🔙 𝖡𝖺𝖼𝗄 𝗍𝗈 𝖬𝖾𝗇𝗎", b"menu:back")]]
        )
    
    @bot.on(events.CallbackQuery(pattern=b"menu:account_settings"))
    async def account_settings_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        optional_data = user.get("optional_data", True)
        data_status = "𝖮𝖭 ✅" if optional_data else "𝖮𝖥𝖥 ❌"
        
        buttons = [
            [Button.inline("🚪 𝖫𝗈𝗀 𝖮𝗎𝗍", b"settings:logout")],
            [Button.inline("🗑️ 𝖣𝖾𝗅𝖾𝗍𝖾 𝖲𝖺𝗏𝖾 𝖣𝖺𝗍𝖺", b"settings:delete_save")],
            [Button.inline(f"📸 𝖮𝗉𝗍𝗂𝗈𝗇𝖺𝗅 𝖣𝖺𝗍𝖺: {data_status}", b"settings:toggle_data")],
            [Button.inline("🔙 𝖡𝖺𝖼𝗄 𝗍𝗈 𝖬𝖾𝗇𝗎", b"menu:back")]
        ]
        
        await event.edit(
            "「 ⚙️ 𝖠𝖢𝖢𝖮𝖴𝖭𝖳 𝖲𝖤𝖳𝖳𝖨𝖭𝖦𝖲 」\n\n"
            "𝖬𝖺𝗇𝖺𝗀𝖾 𝗒𝗈𝗎𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍 𝗌𝖾𝗍𝗍𝗂𝗇𝗀𝗌:\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🚪 **𝖫𝗈𝗀 𝖮𝗎𝗍** - 𝖤𝗇𝖽 𝖼𝗎𝗋𝗋𝖾𝗇𝗍 𝗌𝖾𝗌𝗌𝗂𝗈𝗇\n"
            "🗑️ **𝖣𝖾𝗅𝖾𝗍𝖾 𝖲𝖺𝗏𝖾 𝖣𝖺𝗍𝖺** - 𝖱𝖾𝗆𝗈𝗏𝖾 𝖺𝗅𝗅 𝗀𝖺𝗆𝖾 𝖽𝖺𝗍𝖺\n"
            f"📸 **𝖮𝗉𝗍𝗂𝗈𝗇𝖺𝗅 𝖣𝖺𝗍𝖺** - 𝖨𝗆𝖺𝗀𝖾 𝗋𝖾𝗌𝗉𝗈𝗇𝗌𝖾𝗌: **{data_status}**\n\n"
            "━━━━━━━━━━━━━━━━━━━━",
            buttons=buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"settings:logout"))
    async def settings_logout_handler(event):
        user_id = event.sender_id
        
        # Remove session
        sessions.delete_one({"telegram_id": user_id})
        
        await event.edit(
            "「 👋 𝖫𝖮𝖦𝖦𝖤𝖣 𝖮𝖴𝖳 」\n\n"
            "✅ 𝖸𝗈𝗎 𝗁𝖺𝗏𝖾 𝖻𝖾𝖾𝗇 𝗌𝗎𝖼𝖼𝖾𝗌𝗌𝖿𝗎𝗅𝗅𝗒 𝗅𝗈𝗀𝗀𝖾𝖽 𝗈𝗎𝗍.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "𝖴𝗌𝖾 /start 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝖺𝗀𝖺𝗂𝗇."
        )
    
    @bot.on(events.CallbackQuery(pattern=b"settings:delete_save"))
    async def settings_delete_save_handler(event):
        user_id = event.sender_id
        
        buttons = [
            [Button.inline("⚠️ 𝖸𝖾𝗌, 𝖣𝖾𝗅𝖾𝗍𝖾 𝖠𝗅𝗅 𝖣𝖺𝗍𝖺", b"settings:confirm_delete")],
            [Button.inline("❌ 𝖢𝖺𝗇𝖼𝖾𝗅", b"menu:account_settings")]
        ]
        
        await event.edit(
            "「 ⚠️ 𝖢𝖮𝖭𝖥𝖨𝖱𝖬 𝖣𝖤𝖫𝖤𝖳𝖨𝖮𝖭 」\n\n"
            "🗑️ 𝖠𝗋𝖾 𝗒𝗈𝗎 𝗌𝗎𝗋𝖾 𝗒𝗈𝗎 𝗐𝖺𝗇𝗍 𝗍𝗈 𝖽𝖾𝗅𝖾𝗍𝖾 𝖺𝗅𝗅 𝗌𝖺𝗏𝖾 𝖽𝖺𝗍𝖺?\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⚠️ **𝖳𝗁𝗂𝗌 𝗐𝗂𝗅𝗅 𝖽𝖾𝗅𝖾𝗍𝖾:**\n"
            "  • 𝖠𝗅𝗅 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽 𝗀𝖺𝗆𝖾𝗌\n"
            "  • 𝖠𝗅𝗅 𝖯𝗈𝗄é𝗆𝗈𝗇 𝖽𝖺𝗍𝖺\n"
            "  • 𝖠𝗅𝗅 𝗍𝖾𝖺𝗆 𝖽𝖺𝗍𝖺\n\n"
            "❗ **𝖳𝗁𝗂𝗌 𝖺𝖼𝗍𝗂𝗈𝗇 𝖼𝖺𝗇𝗇𝗈𝗍 𝖻𝖾 𝗎𝗇𝖽𝗈𝗇𝖾!**\n\n"
            "━━━━━━━━━━━━━━━━━━━━",
            buttons=buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"settings:confirm_delete"))
    async def settings_confirm_delete_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        # Delete all game data
        users.update_one(
            {"uid": session["uid"]},
            {
                "$unset": {
                    "installed_game": "",
                    "game_version": ""
                },
                "$set": {
                    "pokemon": [],
                    "team": []
                }
            }
        )
        
        await event.edit(
            "「 ✅ 𝖣𝖠𝖳𝖠 𝖣𝖤𝖫𝖤𝖳𝖤𝖣 」\n\n"
            "🗑️ 𝖠𝗅𝗅 𝗌𝖺𝗏𝖾 𝖽𝖺𝗍𝖺 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇 𝖽𝖾𝗅𝖾𝗍𝖾𝖽.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "𝖸𝗈𝗎 𝖼𝖺𝗇 𝗌𝗍𝖺𝗋𝗍 𝖿𝗋𝖾𝗌𝗁 𝖻𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝗂𝗇𝗀 𝖺 𝗇𝖾𝗐 𝗀𝖺𝗆𝖾!",
            buttons=[[Button.inline("🔙 𝖡𝖺𝖼𝗄 𝗍𝗈 𝖬𝖾𝗇𝗎", b"menu:back")]]
        )
    
    @bot.on(events.CallbackQuery(pattern=b"settings:toggle_data"))
    async def settings_toggle_data_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        current_state = user.get("optional_data", True)
        new_state = not current_state
        
        # Toggle the state
        users.update_one(
            {"uid": session["uid"]},
            {"$set": {"optional_data": new_state}}
        )
        
        status = "𝖮𝖭 ✅" if new_state else "𝖮𝖥𝖥 ❌"
        description = "𝖨𝗆𝖺𝗀𝖾 𝗋𝖾𝗌𝗉𝗈𝗇𝗌𝖾𝗌 𝖾𝗇𝖺𝖻𝗅𝖾𝖽" if new_state else "𝖳𝖾𝗑𝗍-𝗈𝗇𝗅𝗒 𝗋𝖾𝗌𝗉𝗈𝗇𝗌𝖾𝗌 𝖾𝗇𝖺𝖻𝗅𝖾𝖽"
        
        await event.answer(f"📸 𝖮𝗉𝗍𝗂𝗈𝗇𝖺𝗅 𝖣𝖺𝗍𝖺: {status}", alert=True)
        
        # Refresh the account settings menu
        user = users.find_one({"uid": session["uid"]})
        optional_data = user.get("optional_data", True)
        data_status = "𝖮𝖭 ✅" if optional_data else "𝖮𝖥𝖥 ❌"
        
        buttons = [
            [Button.inline("🚪 𝖫𝗈𝗀 𝖮𝗎𝗍", b"settings:logout")],
            [Button.inline("🗑️ 𝖣𝖾𝗅𝖾𝗍𝖾 𝖲𝖺𝗏𝖾 𝖣𝖺𝗍𝖺", b"settings:delete_save")],
            [Button.inline(f"📸 𝖮𝗉𝗍𝗂𝗈𝗇𝖺𝗅 𝖣𝖺𝗍𝖺: {data_status}", b"settings:toggle_data")],
            [Button.inline("🔙 𝖡𝖺𝖼𝗄 𝗍𝗈 𝖬𝖾𝗇𝗎", b"menu:back")]
        ]
        
        await event.edit(
            "「 ⚙️ 𝖠𝖢𝖢𝖮𝖴𝖭𝖳 𝖲𝖤𝖳𝖳𝖨𝖭𝖦𝖲 」\n\n"
            "𝖬𝖺𝗇𝖺𝗀𝖾 𝗒𝗈𝗎𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍 𝗌𝖾𝗍𝗍𝗂𝗇𝗀𝗌:\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🚪 **𝖫𝗈𝗀 𝖮𝗎𝗍** - 𝖤𝗇𝖽 𝖼𝗎𝗋𝗋𝖾𝗇𝗍 𝗌𝖾𝗌𝗌𝗂𝗈𝗇\n"
            "🗑️ **𝖣𝖾𝗅𝖾𝗍𝖾 𝖲𝖺𝗏𝖾 𝖣𝖺𝗍𝖺** - 𝖱𝖾𝗆𝗈𝗏𝖾 𝖺𝗅𝗅 𝗀𝖺𝗆𝖾 𝖽𝖺𝗍𝖺\n"
            f"📸 **𝖮𝗉𝗍𝗂𝗈𝗇𝖺𝗅 𝖣𝖺𝗍𝖺** - 𝖨𝗆𝖺𝗀𝖾 𝗋𝖾𝗌𝗉𝗈𝗇𝗌𝖾𝗌: **{data_status}**\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"ℹ️ {description}",
            buttons=buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"menu:back"))
    async def menu_back_handler(event):
        buttons = [
            [Button.inline("🎮 𝖦𝖺𝗆𝖾 𝖲𝖾𝗅𝖾𝖼𝗍𝗂𝗈𝗇", b"menu:game_selection")],
            [Button.inline("⚙️ 𝖠𝖼𝖼𝗈𝗎𝗇𝗍 𝖲𝖾𝗍𝗍𝗂𝗇𝗀𝗌", b"menu:account_settings")]
        ]
        
        await event.edit(
            "「 📋 𝖬𝖠𝖨𝖭 𝖬𝖤𝖭𝖴 」\n\n"
            "𝖯𝗅𝖾𝖺𝗌𝖾 𝗌𝖾𝗅𝖾𝖼𝗍 𝖺𝗇 𝗈𝗉𝗍𝗂𝗈𝗇:\n\n"
            "🎮 **𝖦𝖺𝗆𝖾 𝖲𝖾𝗅𝖾𝖼𝗍𝗂𝗈𝗇** - 𝖵𝗂𝖾𝗐 & 𝗅𝖺𝗎𝗇𝖼𝗁 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽 𝗀𝖺𝗆𝖾𝗌\n"
            "⚙️ **𝖠𝖼𝖼𝗈𝗎𝗇𝗍 𝖲𝖾𝗍𝗍𝗂𝗇𝗀𝗌** - 𝖬𝖺𝗇𝖺𝗀𝖾 𝗒𝗈𝗎𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍\n\n"
            "━━━━━━━━━━━━━━━━━━━━",
            buttons=buttons
        )
    
    # ===== INSTALLER COMMAND =====
    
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
                "𝖯𝗅𝖾𝖺𝗌𝖾 𝗎𝗌𝖾 /start 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝗈𝗋 𝖼𝗋𝖾𝖺𝗍𝖾 𝖺𝗇 𝖺𝖼𝖼𝗈𝗎𝗇𝗍."
            )
            return
        
        buttons = [
            [Button.inline("📦 𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 & 𝖤𝖾𝗏𝖾𝖾", b"installer:lets_go")]
        ]
        
        await event.respond(
            "「 📥 𝖦𝖠𝖬𝖤 𝖨𝖭𝖲𝖳𝖠𝖫𝖫𝖤𝖱 」\n\n"
            "𝖠𝗏𝖺𝗂𝗅𝖺𝖻𝗅𝖾 𝗀𝖺𝗆𝖾 𝗍𝗂𝗍𝗅𝖾𝗌:\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "📦 **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 & 𝖤𝖾𝗏𝖾𝖾**\n"
            "   𝖤𝗑𝗉𝗅𝗈𝗋𝖾 𝗍𝗁𝖾 𝖪𝖺𝗇𝗍𝗈 𝗋𝖾𝗀𝗂𝗈𝗇 𝗐𝗂𝗍𝗁 𝗒𝗈𝗎𝗋 𝗉𝖺𝗋𝗍𝗇𝖾𝗋!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "𝖲𝖾𝗅𝖾𝖼𝗍 𝖺 𝗀𝖺𝗆𝖾 𝗍𝗈 𝗂𝗇𝗌𝗍𝖺𝗅𝗅:",
            buttons=buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"installer:lets_go"))
    async def installer_lets_go_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        buttons = [
            [Button.inline("⚡ 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇", b"installer:pikachu")],
            [Button.inline("🦊 𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇", b"installer:eevee")],
            [Button.inline("🔙 𝖡𝖺𝖼𝗄", b"installer:back")]
        ]
        
        await event.edit(
            "「 📦 𝖯𝖮𝖪É𝖬𝖮𝖭: 𝖫𝖤𝖳'𝖲 𝖦𝖮 」\n\n"
            "𝖢𝗁𝗈𝗈𝗌𝖾 𝗒𝗈𝗎𝗋 𝗏𝖾𝗋𝗌𝗂𝗈𝗇:\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⚡ **𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇**\n"
            "   𝖳𝖾𝖺𝗆 𝗎𝗉 𝗐𝗂𝗍𝗁 𝗍𝗁𝖾 𝗂𝖼𝗈𝗇𝗂𝖼 𝖾𝗅𝖾𝖼𝗍𝗋𝗂𝖼 𝗆𝗈𝗎𝗌𝖾!\n\n"
            "🦊 **𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇**\n"
            "   𝖠𝖽𝗏𝖾𝗇𝗍𝗎𝗋𝖾 𝗐𝗂𝗍𝗁 𝗍𝗁𝖾 𝖾𝗏𝗈𝗅𝗎𝗍𝗂𝗈𝗇 𝖯𝗈𝗄é𝗆𝗈𝗇!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⚠️ 𝖸𝗈𝗎 𝖼𝖺𝗇 𝗈𝗇𝗅𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅 𝗈𝗇𝖾 𝗏𝖾𝗋𝗌𝗂𝗈𝗇.",
            buttons=buttons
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
        
        # Check if Eevee version is already installed
        if current_version == "𝖤𝖾𝗏𝖾𝖾":
            await event.answer(
                "❌ 𝖸𝗈𝗎 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽 𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇.\n𝖸𝗈𝗎 𝖼𝖺𝗇'𝗍 𝗂𝗇𝗌𝗍𝖺𝗅𝗅 𝖻𝗈𝗍𝗁 𝗏𝖾𝗋𝗌𝗂𝗈𝗇𝗌.",
                alert=True
            )
            return
        
        # Check if Pikachu is already installed
        if current_version == "𝖯𝗂𝗄𝖺𝖼𝗁𝗎":
            await event.answer("ℹ️ 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇 𝗂𝗌 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽.", alert=True)
            return
        
        # Install Pikachu version
        users.update_one(
            {"uid": session["uid"]},
            {
                "$set": {
                    "installed_game": "𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈",
                    "game_version": "𝖯𝗂𝗄𝖺𝖼𝗁𝗎"
                }
            }
        )
        
        await event.edit(
            "「 ✅ 𝖨𝖭𝖲𝖳𝖠𝖫𝖫𝖠𝖳𝖨𝖮𝖭 𝖢𝖮𝖬𝖯𝖫𝖤𝖳𝖤 」\n\n"
            "⚡ **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎** 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇\n"
            "   𝗌𝗎𝖼𝖼𝖾𝗌𝗌𝖿𝗎𝗅𝗅𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "📥 𝖨𝗇𝗌𝗍𝖺𝗅𝗅𝖺𝗍𝗂𝗈𝗇 𝖼𝗈𝗆𝗉𝗅𝖾𝗍𝖾!\n"
            "✨ 𝖦𝖺𝗆𝖾 𝖽𝖺𝗍𝖺 𝗌𝖺𝗏𝖾𝖽 𝗍𝗈 𝗒𝗈𝗎𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🎮 𝖸𝗈𝗎 𝖼𝖺𝗇 𝗇𝗈𝗐 𝗅𝖺𝗎𝗇𝖼𝗁 𝗍𝗁𝖾 𝗀𝖺𝗆𝖾 𝖿𝗋𝗈𝗆 /menu!",
            buttons=[[Button.inline("🎮 𝖮𝗉𝖾𝗇 𝖬𝖾𝗇𝗎", b"menu:back")]]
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
        
        # Check if Pikachu version is already installed
        if current_version == "𝖯𝗂𝗄𝖺𝖼𝗁𝗎":
            await event.answer(
                "❌ 𝖸𝗈𝗎 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 𝖵𝖾𝗋𝗌𝗂𝗈𝗇.\n𝖸𝗈𝗎 𝖼𝖺𝗇'𝗍 𝗂𝗇𝗌𝗍𝖺𝗅𝗅 𝖻𝗈𝗍𝗁 𝗏𝖾𝗋𝗌𝗂𝗈𝗇𝗌.",
                alert=True
            )
            return
        
        # Check if Eevee is already installed
        if current_version == "𝖤𝖾𝗏𝖾𝖾":
            await event.answer("ℹ️ 𝖤𝖾𝗏𝖾𝖾 𝖵𝖾𝗋𝗌𝗂𝗈𝗇 𝗂𝗌 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽.", alert=True)
            return
        
        # Install Eevee version
        users.update_one(
            {"uid": session["uid"]},
            {
                "$set": {
                    "installed_game": "𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈",
                    "game_version": "𝖤𝖾𝗏𝖾𝖾"
                }
            }
        )
        
        await event.edit(
            "「 ✅ 𝖨𝖭𝖲𝖳𝖠𝖫𝖫𝖠𝖳𝖨𝖮𝖭 𝖢𝖮𝖬𝖯𝖫𝖤𝖳𝖤 」\n\n"
            "🦊 **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖤𝖾𝗏𝖾𝖾** 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇\n"
            "   𝗌𝗎𝖼𝖼𝖾𝗌𝗌𝖿𝗎𝗅𝗅𝗒 𝗂𝗇𝗌𝗍𝖺𝗅𝗅𝖾𝖽!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "📥 𝖨𝗇𝗌𝗍𝖺𝗅𝗅𝖺𝗍𝗂𝗈𝗇 𝖼𝗈𝗆𝗉𝗅𝖾𝗍𝖾!\n"
            "✨ 𝖦𝖺𝗆𝖾 𝖽𝖺𝗍𝖺 𝗌𝖺𝗏𝖾𝖽 𝗍𝗈 𝗒𝗈𝗎𝗋 𝖺𝖼𝖼𝗈𝗎𝗇𝗍.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🎮 𝖸𝗈𝗎 𝖼𝖺𝗇 𝗇𝗈𝗐 𝗅𝖺𝗎𝗇𝖼𝗁 𝗍𝗁𝖾 𝗀𝖺𝗆𝖾 𝖿𝗋𝗈𝗆 /menu!",
            buttons=[[Button.inline("🎮 𝖮𝗉𝖾𝗇 𝖬𝖾𝗇𝗎", b"menu:back")]]
        )
    
    @bot.on(events.CallbackQuery(pattern=b"installer:back"))
    async def installer_back_handler(event):
        buttons = [
            [Button.inline("📦 𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 & 𝖤𝖾𝗏𝖾𝖾", b"installer:lets_go")]
        ]
        
        await event.edit(
            "「 📥 𝖦𝖠𝖬𝖤 𝖨𝖭𝖲𝖳𝖠𝖫𝖫𝖤𝖱 」\n\n"
            "𝖠𝗏𝖺𝗂𝗅𝖺𝖻𝗅𝖾 𝗀𝖺𝗆𝖾 𝗍𝗂𝗍𝗅𝖾𝗌:\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "📦 **𝖯𝗈𝗄é𝗆𝗈𝗇: 𝖫𝖾𝗍'𝗌 𝖦𝗈 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 & 𝖤𝖾𝗏𝖾𝖾**\n"
            "   𝖤𝗑𝗉𝗅𝗈𝗋𝖾 𝗍𝗁𝖾 𝖪𝖺𝗇𝗍𝗈 𝗋𝖾𝗀𝗂𝗈𝗇 𝗐𝗂𝗍𝗁 𝗒𝗈𝗎𝗋 𝗉𝖺𝗋𝗍𝗇𝖾𝗋!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "𝖲𝖾𝗅𝖾𝖼𝗍 𝖺 𝗀𝖺𝗆𝖾 𝗍𝗈 𝗂𝗇𝗌𝗍𝖺𝗅𝗅:",
            buttons=buttons
        )