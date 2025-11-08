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

        # Assume save_state stored as integer
        index = user.get("save_state")
        if index is None or not isinstance(index, int):
            await event.respond("⚠️ Couldn’t determine your saved game state.")
            return

        # Load game data from JSON
        current_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(current_dir, "gamedata.json")
        with open(json_path, "r") as f:
            gamedata = json.load(f)

        # Example: fixed version “pikachu”
        version_key = "pkmnletsgo:pikachu"
        if version_key not in gamedata:
            await event.respond("⚠️ This game version is currently under development. Please check back later.")
            return

        chapter_key = "ch1"
        chapter_list = gamedata[version_key].get(chapter_key)
        if not chapter_list:
            await event.respond("⚠️ Chapter data not found – contact admin.")
            return

        if index >= len(chapter_list):
            await event.respond("✅ You’ve completed this chapter!")
            return

        item = chapter_list[index]
        msg_id = item["id"]
        inline_label = item["inline"]

        # Fetch the media message from space
        msg = await bot.get_messages(space_id, ids=msg_id)
        if not msg:
            await event.respond("⚠️ Could not fetch the media for your game scene.")
            return

        # Send the scene with inline button
        await bot.send_file(
            event.chat_id,
            msg.media,
            buttons=[Button.inline(inline_label, data=f"gameload:pikachu:{chapter_key}:{index}")]
        )

    @bot.on(events.CallbackQuery(pattern=r"^gameload:pikachu:(ch\d+):(\d+)$"))
    async def gameload_handler(event):
        chapter_key = event.pattern_match.group(1)
        index = int(event.pattern_match.group(2)) + 1

        # Load game data from JSON
        current_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(current_dir, "gamedata.json")
        with open(json_path, "r") as f:
            gamedata = json.load(f)

        version_key = "pkmnletsgo:pikachu"
        chapter_list = gamedata.get(version_key, {}).get(chapter_key)
        if not chapter_list or index >= len(chapter_list):
            await event.edit("✅ Chapter completed successfully!")
            return

        item = chapter_list[index]
        msg_id = item["id"]
        inline_label = item["inline"]

        msg = await event.client.get_messages(space_id, ids=msg_id)
        if not msg:
            await event.edit("⚠️ Could not load next scene.")
            return

        # Edit the existing message with next scene
        await event.edit(
            file = msg.media,
            buttons = [Button.inline(inline_label, data=f"gameload:pikachu:{chapter_key}:{index}")]
        )

        # Optionally, update the user’s save_state in DB here
        users.update_one({"uid": session["uid"]}, {"$set": {"save_state": index}})
