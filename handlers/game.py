from telethon import events, Button
from utils.functions import messageid_gen
from database import users, sessions
import asyncio

space_id = -1003239018222

def to_bool(v):
    if isinstance(v, bool):
        return v
    if v is None:
        return False
    if isinstance(v, (int, float)):
        return v != 0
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
            await event.respond("🔒 Please /start to login first.")
            return

        user = users.find_one({"uid": session.get("uid")})
        if not user:
            await event.respond("⚠️ No saved game found.")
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

        # --- Resume from saved progress if available ---
        save_data = user.get("pkmnletsgo", {}).get("pikachu", {}).get("save_data")
        if save_data:
            try:
                scene_url = save_data.get("scene_url")
                char = save_data.get("character", user.get("selected_character", "Chase"))
                current_num = int(scene_url.split("/")[-1])
                scene_msg = await bot.get_messages(space_id, ids=current_num)
                sent = await bot.send_file(event.chat_id, scene_msg.media)
                if current_num < 46:
                    next_scene = current_num + 1
                    text = f"🏁 Resuming your journey with **{char}**...\n\n{scene_msg.message or ''}"
                    await bot.edit_message(
                        event.chat_id,
                        sent.id,
                        text=text,
                        buttons=[[Button.inline("Next ▶️", data=f"scene_{next_scene}:{sent.id}")]]
                    )
                else:
                    text = "🏠 You have reached the end of the story. No further content available!"
                    await bot.edit_message(event.chat_id, sent.id, text=text, buttons=None)
                return
            except Exception as e:
                print(f"[ERROR] Failed to resume game: {e}")
                await event.respond("⚠️ Failed to resume saved game. Starting new story.")

        # --- Launch Scene for a new game ---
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
            await event.respond("⚠️ Unable to start the game right now.")
