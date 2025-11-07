from telethon import TelegramClient, events, types
from database import users, sessions  # your MongoDB collections
from utils.functions import messageid_gen
import asyncio
import warnings

# Suppress the experimental async session warning (optional)
warnings.filterwarnings("ignore", message="Using async sessions support is an experimental feature")

# Fill these with your credentials
api_id = 123456
api_hash = "YOUR_API_HASH"
bot_token = "YOUR_BOT_TOKEN"

bot = TelegramClient("bot", api_id, api_hash).start(bot_token=bot_token)

# Id of the group where media assets are stored (if you need it)
space_id = -1003239018222

def register_gameload_handlers(client):
    @client.on(events.NewMessage(pattern=r"^/game$"))
    async def game_handler(event):
        user_id = event.sender_id

        # Prevent command in groups
        if event.is_group:
            return

        # Fetch session and user data
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond("⚠️ No active session found. Please start or install a game first.")
            return

        user = users.find_one({"uid": session["uid"]})
        if not user:
            await event.respond(
                "「 ⚠️ NO SAVED GAME 」\n\n"
                "You don’t have any saved game yet!\n"
                "Please install or start a game first."
            )
            return

        gamestate = user.get("online_gamestate", {})
        version = gamestate.get("Pokemon_lets_go")
        # optional_data = user.get("optional_data", False)  # if you use it

        if not version:
            await event.respond("Couldn’t determine your saved game version (Pikachu/Eevee).")
            return

        # Select correct media ID based on version
        if version.lower() == "pikachu":
            # Example media: ID, access_hash, file_reference for Pikachu version
            media_id = 884547634142993499
            media_access_hash = 1971633763720278700
            media_file_ref_hex = "0500000000c10f7eee00000042690dc9a637948ce69c4f74cf880509c00fca9c81"
        elif version.lower() == "eevee":
            # Example media for Eevee version
            media_id = 884547634142993500
            media_access_hash = 1971633763720278701
            media_file_ref_hex = "0500000000c10f7eee00000042690dc9a637948ce69c4f74cf880509c00fca9c82"
        else:
            await event.respond("Unknown game version detected.")
            return

        # Helper to build the InputDocument
        def build_input_document(id_, access_hash_, file_ref_hex_):
            return types.InputDocument(
                id=id_,
                access_hash=access_hash_,
                file_reference=bytes.fromhex(file_ref_hex_)
            )

        try:
            file_to_send = build_input_document(media_id, media_access_hash, media_file_ref_hex)
            # Use send_file to send the media
            await client.send_file(event.chat_id, file=file_to_send)
        except Exception as e:
            print(f"[ERROR] Launch scene failed: {e}")
            await event.respond("⚠️ Failed to load launch scene. Please try again later.")

# Register handlers
register_gameload_handlers(bot)

print("Bot is running ...")
bot.run_until_disconnected()
