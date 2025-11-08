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

        # 1) Send loading media
        try:
            loading_msg = await bot.get_messages(space_id, ids=66)
            if loading_msg:
                sent = await bot.send_file(event.chat_id, loading_msg.media)
                await asyncio.sleep(5)
                await sent.delete()
        except Exception as e:
            print("Error sending loading media:", e)
            # Continue even if this fails

        # 2) Check version
        online_state = user.get("online_gamestate")
        if not online_state:
            await event.respond("⚠️ Couldn’t determine your saved game version.")
            return

        if "pikachu" in online_state.lower():
            # Send launch scene by editing the /game message
            try:
                launch_msg = await bot.get_messages(space_id, ids=28)
                if not launch_msg:
                    await event.respond("⚠️ Failed to retrieve launch scene.")
                    return
                launch=await event.respond(
                    file=launch_msg.media
                )
                await asyncio.sleep(5)
                await launch.delete()
            except Exception as e:
                print("Error sending launch scene:", e)
                await event.respond("⚠️ Failed to load launch scene. Please try again later.")
                return
        else:
            await event.respond("⚠️ This version is currently in progress. Please check back later.")
            return

        # 3) Storyline flow: load JSON, find current save message ID, fetch next scene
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

        # User’s save_state is message ID
        saved_id = user.get(version_key, {}).get("save_state")
        if saved_id is None or not isinstance(saved_id, int):
            await event.respond("⚠️ Couldn’t determine your saved game state.")
            return

        # Find the item in the list with id == saved_id
        found_index = None
        for idx, item in enumerate(chapter_list):
            if item.get("id") == saved_id:
                found_index = idx
                break

        if found_index is None:
            await event.respond("⚠️ Your saved game ID not found in chapter data.")
            return

        # Prepare next scene (or same scene depending your logic)
        item = chapter_list[found_index]
        msg_id = item["id"]
        inline_label = item["inline"]
        time_req = item["time"]

        msg = await bot.get_messages(space_id, ids=msg_id)
        if not msg:
            await event.respond("⚠️ Could not fetch the media for your game scene.")
            return
        sent_data = await bot.send_file(
            event.chat_id,
            msg.media
        )
        await asyncio.sleep(time_req)
        await sent_data.edit(
            msg.media,
            buttons=[Button.inline(inline_label, data=f"gameload:pikachu:{chapter_key}:{found_index}")]
        )

    @bot.on(events.CallbackQuery(pattern=r"^gameload:pikachu:(ch\d+):(\d+)$"))
    async def gameload_handler(event):
        chapter_key = event.pattern_match.group(1)
        index = int(event.pattern_match.group(2)) + 1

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

        await event.edit(
            file=msg.media,
            buttons=[Button.inline(inline_label, data=f"gameload:pikachu:{chapter_key}:{index}")]
        )

        # Optionally update user's save_state in DB here:
        sessions = sessions  # make sure you're using correct collection
        users.update_one({"uid": session["uid"]}, {"$set": {f"{version_key}.save_state": msg_id}})
