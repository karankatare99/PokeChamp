from telethon import events
from utils.functions import messageid_gen
from database import users,sessions # your MongoDB users collection
import asyncio
# Id of the group where media assets are stored
space_id = -1003239018222 

def register_gameload_handlers(bot):
    @bot.on(events.NewMessage(pattern=r"^/game$"))
    async def game_handler(event):
        user_id = event.sender_id

        # Prevent command in groups
        if event.is_group:
            return
        session = sessions.find_one({"telegram_id": user_id})
        user = users.find_one({"uid": session["uid"]})
        if not user:
            await event.respond(
                "「 ⚠️ 𝖭𝖮 𝖲𝖠𝖵𝖤𝖣 𝖦𝖠𝖬𝖤 」\n\n"
                "You don’t have any saved game yet!\n"
                "Please install or start a game first."
            )
            return

        gamestate = user.get("online_gamestate", {})
        version = gamestate.get("Pokemon_lets_go")
        optional_data = user.get("optional_data", False)

        if not version:
            await event.respond("Couldn’t determine your saved game version (Pikachu/Eevee).")
            return

        # --- Select correct launch scene URL ---
        if version.lower() == "pikachu":
            media_url = "https://t.me/c/3239018222/28" if optional_data else "https://t.me/c/3239018222/48"
        elif version.lower() == "eevee":
            media_url = "https://t.me/c/3239018222/27" if optional_data else "https://t.me/c/3239018222/49"
        else:
            await event.respond("Unknown game version detected.")
            return

        # --- Send launch scene ---
        try:
            msg_id = messageid_gen(media_url)
            msg = await bot.get_messages(space_id, ids=msg_id)
            file_path=await msg.download_media(file="medialaunch.png")
            await event.respond(file = file_path)
            await asyncio.sleep(5)
            await event.edit("Launching")
        except Exception as e:
            print(f"[ERROR] Launch scene failed: {e}")
            await event.respond("⚠️ Failed to load launch scene. Please try again later.")
