from telethon import events
from utils.function import messageid_gen
from config import users  # assuming your MongoDB users collection is imported here


@bot.on(events.NewMessage(pattern=r'^/game$'))
async def game_handler(event):
    user_id = event.sender_id
    user = users.find_one({"uid": user_id})

    if not user:
        await event.reply("No game data found. Please install a game first.")
        return

    gamestate = user.get("online_gamestate", {})
    version = gamestate.get("Pokemon_lets_go")
    optional_data = user.get("optional_data", False)

    if not version:
        await event.reply("Couldn't determine your game version.")
        return

    # --- Choose correct media URL ---
    if version.lower() == "pikachu":
        media_url = "https://t.me/c/3239018222/28" if optional_data else "https://t.me/c/3239018222/48"
    elif version.lower() == "eevee":
        media_url = "https://t.me/c/3239018222/27" if optional_data else "https://t.me/c/3239018222/49"
    else:
        await event.reply("Unknown game version.")
        return

    try:
        # messageid_gen will convert Telegram post URL -> message ID or file ID
        media_ref = messageid_gen(media_url)
        await bot.send_file(event.chat_id, media_ref)
    except Exception as e:
        print(f"[ERROR] Failed to send launch scene: {e}")
        await event.reply("Failed to load launch scene. Please try again later.")
