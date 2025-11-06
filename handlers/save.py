# handlers/save_progress.py
from telethon import events
from database import users, sessions

def register_save_handlers(bot):
    @bot.on(events.NewMessage(pattern=r"^/save$"))
    async def save_handler(event):
        user_id = event.sender_id
        if event.is_group:
            return
        
        # Validate session
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond("🔒 Please /start to login first.")
            return

        user = users.find_one({"uid": session["uid"]})
        if not user:
            await event.respond("⚠️ No saved game found.")
            return
        
        gamestate = user.get("online_gamestate", {}) or {}
        version = (gamestate.get("Pokemon_lets_go") or "").lower()
        optional_data = bool(user.get("optional_data", False))

        # Only Pikachu version + optional data off allowed for now
        if version != "pikachu" or optional_data:
            await event.respond("🧩 Saving is currently supported only for Pikachu (optional data OFF).")
            return

        # Determine current scene from last message
        history = await bot.get_messages(event.chat_id, limit=5)
        bot_msg = None
        for msg in history:
            if getattr(msg, "out", False):
                bot_msg = msg
                break
        if not bot_msg or not getattr(bot_msg, 'buttons', None) or not bot_msg.buttons:
            await event.respond("⚠️ No active game progress found to save.")
            return

        btn = bot_msg.buttons[0][0]
        data = btn.data.decode() if isinstance(btn.data, (bytes, str)) else ""
        if data.startswith("scene_"):
            next_num = int(data.split(":")[0].split("_")[1])
            if next_num == 35:
                current_num = 51
            else:
                current_num = next_num - 1
        elif data.startswith("story_end"):
            current_num = 46
        else:
            await event.respond("⚠️ Unable to determine current scene.")
            return

        scene_url = f"https://t.me/c/3239018222/{current_num}"
        progress_data = {
            "scene_url": scene_url,
            "character": user.get("selected_character", "Chase"),
            "timestamp": event.date.isoformat(),
        }

        users.update_one(
            {"uid": session["uid"]},
            {"$set": {"pkmnletsgo.pikachu.save_data": progress_data}}
        )

        await event.respond(
            "💾 **Progress Saved Successfully!**\n\n"
            f"Character: {progress_data['character']}\n"
            f"Scene: scene_{progress_data['scene_url'].split('/')[-1]}\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📂 You can safely exit now. Use /game to resume!"
        )
