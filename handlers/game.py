from telethon import events, types
from utils.functions import messageid_gen
from database import users, sessions  # your MongoDB users collection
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
        if not session:
            await event.respond(
                "⚠️ No active session found. Please start or install a game first."
            )
            return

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

        # --- Select correct launch scene media ID ---
        if version.lower() == "pikachu":
            media_url = 28
        elif version.lower() == "eevee":
            media_url = 27
        else:
            await event.respond("Unknown game version detected.")
            return

        # --- Function to convert stored media details into InputDocument ---
        def mediafn(id, hash, ref):
            return types.InputDocument(
                id=id,
                access_hash=hash,
                file_reference=bytes.fromhex(ref)
            )

        # --- Send launch scene ---
        try:
            file = mediafn(
                884547634142993499,
                1971633763720278700,
                "0500000000c10f7eee00000042690dc9a637948ce69c4f74cf880509c00fca9c81"
            )

            # ✅ Use bot.send_file() instead of event.respond()
            await bot.send_file(event.chat_id, file=file)

        except Exception as e:
            print(f"[ERROR] Launch scene failed: {e}")
            await event.respond("⚠️ Failed to load launch scene. Please try again later.")
