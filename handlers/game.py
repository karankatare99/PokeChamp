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

        # User’s save_state is message-id
        saved_id = user.get("pkmnletsgo:pikachu", {}).get("save_state")
        if saved_id is None or not isinstance(saved_id, int):
            await event.respond("⚠️ Couldn’t determine your saved game state.")
            return

        # Load JSON
        current_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(current_dir, "gamedata.json")
        with open(json_path, "r") as f:
            gamedata = json.load(f)

        version_key = "pkmnletsgo:pikachu"
        chapter_key = "ch1"
        chapter_list = gamedata.get(version_key, {}).get(chapter_key)
        if not chapter_list:
            await event.respond("⚠️ Chapter data not found – contact admin.")
            return

        # Search for the item where id == saved_id
        found_item = None
        found_index = None
        for idx, item in enumerate(chapter_list):
            if item.get("id") == saved_id:
                found_item = item
                found_index = idx
                break

        if not found_item:
            await event.respond("⚠️ Your saved game ID not found in chapter data.")
            return

        msg_id = found_item["id"]
        inline_label = found_item["inline"]

        # Fetch message from storage
        msg = await bot.get_messages(space_id, ids=msg_id)
        if not msg:
            await event.respond("⚠️ Could not fetch the media for your game scene.")
            return

        # Send it with inline button
        await bot.send_file(
            event.chat_id,
            msg.media,
            buttons=[Button.inline(inline_label, data=f"gameload:pikachu:{chapter_key}:{found_index}")]
        )
