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

        gamestate = user.get("online_gamestate", {}) or {}
        version = (gamestate.get("Pokemon_lets_go") or "").lower()
        optional_data = to_bool(user.get("optional_data", False))

        # --- Checks ---
        if optional_data:
            await event.respond("🧪 In development (optional data mode).")
            return
        if version != "pikachu":
            await event.respond("🧩 Eevee version storyline is in development.")
            return

        # --- Launch Scene ---
        try:
            launch_url = "https://t.me/c/3239018222/48"
            msg_id = messageid_gen(launch_url)
            msg = await bot.get_messages(space_id, ids=int(msg_id))
            sent = await bot.send_file(event.chat_id, msg.media)
            await asyncio.sleep(5)

            # --- Character Select ---
            char_url = "https://t.me/c/3239018222/34"
            char_msg_id = messageid_gen(char_url)
            char_msg = await bot.get_messages(space_id, ids=int(char_msg_id))

            await bot.edit_message(
                event.chat_id,
                sent.id,
                file=char_msg.media,
                buttons=[
                    [
                        Button.inline("Chase 🧢", data=f"char_chase:{sent.id}"),
                        Button.inline("Elaine 🎀", data=f"char_elaine:{sent.id}"),
                    ]
                ],
                text="Choose your character:",
            )

        except Exception as e:
            print(f"[ERROR] Launch scene failed: {e}")
            await event.respond("⚠️ Failed to load launch scene.")

    # --- CHARACTER CHOICE ---
    @bot.on(events.CallbackQuery(pattern=b"char_"))
    async def character_selected(event):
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
        except Exception as e:
            print(f"[ERROR] Scene 51 failed: {e}")
            await event.answer("Failed to load first scene.", alert=True)

    # --- STORY PROGRESSION (edits same message) ---
    @bot.on(events.CallbackQuery(pattern=b"scene_"))
    async def story_progress(event):
        try:
            data = event.data.decode()
            current, msg_id = data.split(":")
            current_num = int(current.split("_")[1])
            msg_id = int(msg_id)
        except Exception:
            current_num = 35
            msg_id = event.message_id

        next_scene = current_num + 1
        is_last = current_num == 46

        try:
            scene_id = messageid_gen(f"https://t.me/c/3239018222/{current_num}")
            scene_msg = await bot.get_messages(space_id, ids=int(scene_id))

            # Decide next button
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
        except Exception as e:
            print(f"[ERROR] Scene {current_num} failed: {e}")
            await event.answer(f"Scene {current_num} load failed.", alert=True)

    # --- STORY END ---
    @bot.on(events.CallbackQuery(pattern=b"story_end"))
    async def story_end(event):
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
