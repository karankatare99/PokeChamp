from telethon import events, Button
from database import users, sessions
import asyncio, os, json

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

        # --- 1. Send loading sticker/message ---
        try:
            loading_msg = await bot.get_messages(space_id, ids=66)
            if loading_msg:
                sent = await bot.send_file(event.chat_id, loading_msg.media)
                # Optional: wait some seconds
                await asyncio.sleep(3)
                await sent.delete()
        except Exception as e:
            print("Could not send loading message:", e)
            # continue anyway

        # --- 2. Check version ---
        online_state = user.get("online_gamestate")
        if not online_state:
            await event.respond("⚠️ Couldn’t determine your saved game version.")
            return

        # Expect something like "pkmnletsgo:pikachu"
        if "pikachu" in online_state.lower():
            # Version is Pikachu → send message ID 28
            try:
                launch_msg = await bot.get_messages(space_id, ids=28)
                if not launch_msg:
                    await event.respond("⚠️ Failed to retrieve launch scene.")
                    return
                await bot.send_file(event.chat_id, launch_msg.media)
            except Exception as e:
                print("Error sending launch scene:", e)
                await event.respond("⚠️ Failed to load launch scene. Please try again later.")
                return
        else:
            # Not Pikachu version yet
            await event.respond("⚠️ This version is currently in progress. Please check back later.")
            return

        # After this you can proceed with retrieving the rest of the game scenes etc
