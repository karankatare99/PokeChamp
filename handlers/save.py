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
            await event.respond("🔒 **Please /start to login first.**")
            return

        user = users.find_one({"uid": session["uid"]})
        if not user:
            await event.respond("⚠️ No saved game found.")
            return

        # Check active game session
        if not user.get("in_game", False):
            await event.respond("⚠️ **No active game to save.**")
            return

        # Only Pikachu version + optional data off allowed
        game_version = user.get("game_version", "")
        optional_data = bool(user.get("optional_data", False))

        if optional_data:
            await event.respond("🧪 **Saving is disabled in optional data mode.**")
            return

        if game_version != "𝖯𝗂𝗄𝖺𝖼𝗁𝗎":
            await event.respond("🧩 **Saving is only supported for the Pikachu version.**")
            return

        # Retrieve current scene and character from user state
        gamestate = user.get("online_gamestate", {}) or {}
        current_scene_num = gamestate.get("current_scene")
        if current_scene_num is None:
            await event.respond("⚠️ **No progress to save yet.**")
            return

        character = user.get("selected_character", "")
        if not character:
            await event.respond("⚠️ **No character selected.**")
            return

        progress_data = {
            "current_scene": f"scene_{current_scene_num}",
            "character": character,
            "timestamp": event.date.isoformat(),
        }

        users.update_one(
            {"uid": session["uid"]},
            {"$set": {"pkmnletsgo.pikachu.save_data": progress_data, "in_game": False}}
        )

        await event.respond(
            "💾 **Progress Saved Successfully!**\n\n"
            f"Character: {progress_data['character']}\n"
            f"Scene: {progress_data['current_scene']}\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📂 You can safely exit now. Use /game to resume!"
        )
