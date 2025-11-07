from telethon import events
from database import users, sessions
import asyncio

space_id = -1003239018222  # ID of the group/channel where media assets are stored

def register_gameload_handlers(bot):
    @bot.on(events.NewMessage(pattern=r"^/game$"))
    async def game_handler(event):
        user_id = event.sender_id

        if event.is_group:
            return

        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond("⚠️ No active session found. Please start or install a game first.")
            return

        user = users.find_one({"uid": session["uid"]})
        if not user:
            await event.respond(
                "「 ⚠️ NO SAVED GAME 」\n\nYou don’t have any saved game yet!\nPlease install or start a game first."
            )
            return

        gamestate = user.get("online_gamestate", {})
        version = gamestate.get("Pokemon_lets_go")

        if not version:
            await event.respond("Couldn’t determine your saved game version (Pikachu/Eevee).")
            return

        # Here you used `media_url = 28` or `27` — assuming this is message ID
        if version.lower() == "pikachu":
            media_message_id = 28
        elif version.lower() == "eevee":
            media_message_id = 27
        else:
            await event.respond("Unknown game version detected.")
            return

        try:
            # Fetch the “loading” message first (message id 66 you had)
            load_msg = await bot.get_messages(space_id, ids=66)
            # Fetch the launch scene message
            launch_msg = await bot.get_messages(space_id, ids=media_message_id)

            # Send loading media
            load=await bot.send_file(event.chat_id, load_msg.media)
            await asyncio.sleep(3)
            await load.delete()
            # Then send the launch scene media
            await bot.send_file(event.chat_id, launch_msg.media)

        except Exception as e:
            print(f"[ERROR] Launch scene failed: {e}")
            await event.respond("⚠️ Failed to load launch scene. Please try again later.")

# Usage: register handlers with your bot instance
