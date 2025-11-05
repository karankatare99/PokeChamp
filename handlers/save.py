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

        # Example progress dictionary (can expand later)
        progress_data = {
            "current_scene": "scene_35",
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
            f"Scene: {progress_data['current_scene']}\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📂 You can safely exit now. Use /game to resume!"
  )
