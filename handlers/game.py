from telethon import events, Button
from utils.functions import messageid_gen
from database import users, sessions
import asyncio

space_id = -1003239018222

def to_bool(v):
    if isinstance(v, bool): return v
    if v is None: return False
    if isinstance(v, (int, float)): return v != 0
    s = str(v).strip().lower()
    return s in ("1", "true", "yes", "on", "y")

def register_gameload_handlers(bot):
    @bot.on(events.NewMessage(pattern=r"^/game$"))
    async def game_handler(event):
        user_id = event.sender_id
        if event.is_group:
            return

        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond("Please /start to login first.")
            return

        user = users.find_one({"uid": session.get("uid")})
        if not user:
            await event.respond("No saved game found.")
            return

        # Resume from saved progress if available
        save_data = user.get("pkmnletsgo", {}).get("pikachu", {}).get("save_data")
        if save_data:
            char = save_data.get("character", user.get("selected_character", ""))
            scene = save_data.get("current_scene", "scene_35")
            await event.respond(f"⏯️ Resuming your adventure as **{char}** from {scene}...")

            try:
                scene_num = int(scene.split("_")[1])
                scene_id = messageid_gen(f"https://t.me/c/3239018222/{scene_num}")
                scene_msg = await bot.get_messages(space_id, ids=int(scene_id))
                sent = await bot.send_file(event.chat_id, scene_msg.media)
                if scene_num == 46:
                    btn = Button.inline("Go Downstairs ⬇️", data=f"story_end:{sent.id}")
                else:
                    btn = Button.inline("Next ▶️", data=f"scene_{scene_num+1}:{sent.id}")
                await bot.edit_message(event.chat_id, sent.id, buttons=[[btn]])
                users.update_one(
                    {"uid": session["uid"]},
                    {"$set": {"in_game": True, "online_gamestate.Pokemon_lets_go": "pikachu", "online_gamestate.current_scene": scene_num}}
                )
            except Exception:
                await event.respond("⚠️ Failed to resume saved game.")
            return

        # --- Checks for new game ---
        optional_data = bool(user.get("optional_data", False))
        game_version = user.get("game_version", "")

        if optional_data:
            await event.respond("🧪 In development (optional data mode).")
            return
        if game_version != "𝖯𝗂𝗄𝖺𝖼𝗁𝗎":
            await event.respond("🧩 Eevee version storyline is in development.")
            return

        # --- Launch Scene ---
        try:
            launch_url = "https://t.me/c/3239018222/48"
            msg_id = messageid_gen(launch_url)
            msg = await bot.get_messages(space_id, ids=int(msg_id))
            sent = await bot.send_file(event.chat_id, msg.media)
            await asyncio.sleep(5)

            char_url = "https://t.me/c/3239018222/34"
            char_msg_id = messageid_gen(char_url)
            char_msg = await bot.get_messages(space_id, ids=int(char_msg_id))

            await bot.edit_message(
                event.chat_id,
                sent.id,
                file=char_msg.media,
                buttons=[
                    [Button.inline("Chase 🧢", data=f"char_chase:{sent.id}"),
                     Button.inline("Elaine 🎀", data=f"char_elaine:{sent.id}")]
                ],
                text="Choose your character:",
            )
        except Exception:
            await event.respond("⚠️ Failed to load launch scene.")

    @bot.on(events.CallbackQuery(pattern=b"char_"))
    async def character_selected(event):
        user_id = event.sender_id
        data = event.data.decode()
        msg_id = int(data.split(":")[1])
        char = "Chase" if "chase" in data else "Elaine"

        try:
            scene51_id = messageid_gen("https://t.me/c/3239018222/51")
            scene51 = await bot.get_messages(space_id, ids=int(scene51_id))

            await bot.edit_message(
                event.chat_id,
                msg_id,
                text=f"✅ You selected **{char}**!\n\n",
                file=scene51.media,
                buttons=[[Button.inline("Go Downstairs ⬇️", data=f"scene_35:{msg_id}")]],
            )
        except Exception:
            await event.answer("Failed to load first scene.", alert=True)
            return

        # Update user's selected character and session state
        session = sessions.find_one({"telegram_id": user_id})
        if session:
            users.update_one(
                {"uid": session["uid"]},
                {"$set": {"selected_character": char, "in_game": True,
                          "online_gamestate.Pokemon_lets_go": "pikachu", "online_gamestate.current_scene": 35}}
            )

    @bot.on(events.CallbackQuery(pattern=b"scene_"))
    async def story_progress(event):
        user_id = event.sender_id
        try:
            data = event.data.decode()
            current, msg_id = data.split(":")
            current_num = int(current.split("_")[1])
            msg_id = int(msg_id)
        except Exception:
            current_num = 35
            msg_id = event.message_id

        next_scene = current_num + 1
        is_last = (current_num == 46)

        try:
            scene_id = messageid_gen(f"https://t.me/c/3239018222/{current_num}")
            scene_msg = await bot.get_messages(space_id, ids=int(scene_id))

            if is_last:
                btns = [Button.inline("Go Downstairs ⬇️", data=f"story_end:{msg_id}")]
            else:
                btns = [Button.inline("Next ▶️", data=f"scene_{next_scene}:{msg_id}")]

            await bot.edit_message(
                event.chat_id,
                msg_id,
                file=scene_msg.media,
                buttons=[btns],
            )
            # Update current scene in user's state
            session = sessions.find_one({"telegram_id": user_id})
            if session:
                users.update_one({"uid": session["uid"]},
                                 {"$set": {"online_gamestate.current_scene": current_num}})
        except Exception:
            await event.answer(f"Scene {current_num} load failed.", alert=True)

    @bot.on(events.CallbackQuery(pattern=b"story_end"))
    async def story_end(event):
        user_id = event.sender_id
        try:
            msg_id = int(event.data.decode().split(":")[1])
        except Exception:
            msg_id = event.message_id

        await bot.edit_message(
            event.chat_id,
            msg_id,
            text="🏠 You go downstairs...\n\n✨ (Storyline continues in next update!)",
            buttons=None,
        )
        # End game session, clear gamestate and save
        session = sessions.find_one({"telegram_id": user_id})
        if session:
            users.update_one(
                {"uid": session["uid"]},
                {"$set": {"in_game": False},
                 "$unset": {"online_gamestate": "", "pkmnletsgo.pikachu.save_data": ""}}
            )
