from telethon import events, Button
from database import users, sessions
import asyncio,os,json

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

        gamestate = user["online_gamestate"]
        version = gamestate.split(":")[1]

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
            user_id = event.sender_id
        
            session = sessions.find_one({"telegram_id": user_id})
            if not session:
                await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
                return
        
            user = users.find_one({"uid": session["uid"]})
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
            #get the save state of the user
            online_gamestate = user.get("online_gamestate", "")
            game = online_gamestate
            #loading json
            current_dir = os.path.dirname(os.path.abspath(__file__))
            json_path = os.path.join(current_dir,"gamedata.json")
            with open(json_path, "r") as f:
                gamedata = json.load(f)
                orint
            print(user[game])
            if user[game] is not None:
                passu 
            if user[game] is None:
                if not gamedata[game]:
                    await event.respond("⚠️ This game version is currently under development. Please check back later.")
                    return
                #load all required messages
                if gamedata[game]=="pkmnletsgo:pikachu":
                    global fetch_msgs,fetch_inlines
                    fetch_msgs = []
                    fetch_inlines = []
                    index=0
                    for item in gamedata["pkmnletsgo:pikachu"]["ch1"]:
                        msg = await bot.get_messages(space_id, ids=item["id"])
                        inline = item["inline"]
                        fetch_inlines.append(inline)
                        fetch_msgs.append(msg)
                    await event.edit(file = fetch_msgs[index],buttons=[Button.inline(fetch_inlines[index],data=f"gameload:pikachu:ch1:{index}")])
        finally:
            pass
        '''except Exception as e:
            print(f"[ERROR] Launch scene failed: {e}")
            await event.respond("⚠️ Failed to load launch scene. Please try again later.")'''
    @bot.on(events.CallbackQuery(pattern=r"^gameload:pikachu:ch1:(\d+)$"))
    async def gameload_handler(event):
        index = int(event.pattern_match.group(1))
        index += 1
        if index < len(fetch_msgs):
            await event.edit(file = fetch_msgs[index],buttons=[Button.inline(fetch_inlines[index],data=f"gameload:pikachu:ch1:{index}")])
        else:
            await event.edit("✅ 𝖢𝗁𝖺𝗉𝗍𝖾𝗋 1 𝖫𝗈𝖺𝖽𝖾𝖽 𝗌𝗎𝖼𝖼𝖾𝗌𝗌𝖿𝗎𝗅𝗅𝗒!")
# Usage: register handlers with your bot instance
