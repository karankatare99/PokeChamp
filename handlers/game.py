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
            sent_msg = await bot.send_file(event.chat_id, msg.media)
            await asyncio.sleep(5)

            # --- Character Select ---
            char_url = "https://t.me/c/3239018222/34"
            char_msg_id = messageid_gen(char_url)
            char_msg = await bot.get_messages(space_id, ids=int(char_msg_id))

            await bot.edit_message(
                event.chat_id,
                sent_msg.id,
                file=char_msg.media,
                buttons=[
                    [
                        Button.inline("Chase 🧢", data="char_chase"),
                        Button.inline("Elaine 🎀", data="char_elaine"),
                    ]
                ],
                text="Choose your character:",
            )

        except Exception as e:
            print(f"[ERROR] Launch scene failed: {e}")
            await event.respond("⚠️ Failed to load launch scene.")

    # --- CHARACTER CHOICE ---
    @bot.on(events.CallbackQuery(pattern=b"char_"))
    async def char_selected(event):
        choice = "Chase" if b"chase" in event.data else "Elaine"
        await event.edit(f"✅ You selected **{choice}**!")

        try:
            msg_id = messageid_gen("https://t.me/c/3239018222/51")
            msg = await bot.get_messages(space_id, ids=int(msg_id))
            await bot.send_file(
                event.chat_id,
                msg.media,
                buttons=[[Button.inline("Go Downstairs ⬇️", data="scene_35")]],
            )
        except Exception as e:
            print(f"[ERROR] First scene failed: {e}")
            await event.respond("⚠️ Failed to load first scene.")

    # --- STORY SEQUENCE ---
    @bot.on(events.CallbackQuery(pattern=b"scene_"))
    async def scene_progress(event):
        try:
            current = int(event.data.decode().split("_")[1])
        except Exception:
            current = 35

        next_scene = current + 1
        is_last = current == 46

        try:
            msg_id = messageid_gen(f"https://t.me/c/3239018222/{current}")
            msg = await bot.get_messages(space_id, ids=int(msg_id))

            btn = [Button.inline("Next ▶️", data=f"scene_{next_scene}")]
            if is_last:
                btn = [Button.inline("Go Downstairs ⬇️", data="story_end")]

            await bot.send_file(event.chat_id, msg.media, buttons=[btn])
        except Exception as e:
            print(f"[ERROR] Story scene {current} failed: {e}")
            await event.respond(f"⚠️ Failed to load scene {current}.")

    # --- STORY END ---
    @bot.on(events.CallbackQuery(pattern=b"story_end"))
    async def story_end(event):
        await event.edit("🏠 You go downstairs...\n\n✨ (Storyline continues in next update!)")
