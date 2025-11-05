from telethon import events
from utils.functions import messageid_gen
from database import users, sessions
import time

# Id of the group where media assets are stored
space_id = -1003239018222

def to_bool(v):
    """Robust truth-check for DB values like True/False, 'true'/'false', 1/0, '1'/'0' etc."""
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

        # Prevent command in groups
        if event.is_group:
            return

        # -- session lookup with safe guards --
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond("No session found. Please /start to login.")
            return

        user = users.find_one({"uid": session.get("uid")})
        if not user:
            await event.respond(
                "「 ⚠️ 𝖭𝖮 𝖲𝖠𝖵𝖤𝖣 𝖦𝖠𝖬𝖤 」\n\n"
                "You don’t have any saved game yet!\n"
                "Please install or start a game first."
            )
            return

        # -- fetch & debug print --
        gamestate = user.get("online_gamestate", {}) or {}
        version = gamestate.get("Pokemon_lets_go")
        optional_data_raw = user.get("optional_data", False)
        optional_data = to_bool(optional_data_raw)

        # debug info (remove or lower after verifying)
        print(f"[DEBUG] uid={user.get('uid')} version={repr(version)} optional_data_raw={repr(optional_data_raw)} -> optional_data={optional_data}")

        if not version:
            await event.respond("Couldn’t determine your saved game version (Pikachu/Eevee).")
            return

        # --- Select correct launch scene URL ---
        vlow = str(version).strip().lower()
        if "pika" in vlow or "pikachu" in vlow:
            media_url = "https://t.me/c/3239018222/28" if optional_data else "https://t.me/c/3239018222/48"
        elif "eev" in vlow or "eevee" in vlow:
            media_url = "https://t.me/c/3239018222/27" if optional_data else "https://t.me/c/3239018222/49"
        else:
            await event.respond("Unknown game version detected.")
            return

        print(f"[DEBUG] chosen media_url = {media_url}")

        # --- Send launch scene (faster: use msg.media directly) ---
        try:
            # messageid_gen may return an int id or something else; keep same contract
            msg_id = messageid_gen(media_url)
            # ensure msg_id is int if it's string numeric
            try:
                # keep it flexible: if msg_id is like '28' or 28
                mid = int(msg_id)
            except Exception:
                mid = msg_id

            t0 = time.monotonic()
            msg = await bot.get_messages(space_id, ids=mid)
            t1 = time.monotonic()
            if not msg:
                await event.respond("Launch media not found in asset channel.")
                return

            # Log message info for debugging
            print(f"[DEBUG] get_messages took {(t1-t0):.3f}s; msg.id={msg.id} msg.media={bool(msg.media)}")

            # Send directly the media object — faster than downloading to disk first
            t2 = time.monotonic()
            await bot.send_file(event.chat_id, msg.media)
            t3 = time.monotonic()
            print(f"[TIMING] send_file took {(t3-t2):.3f}s (get_messages {(t1-t0):.3f}s)")

        except Exception as e:
            print(f"[ERROR] Launch scene failed: {e}")
            await event.respond("⚠️ Failed to load launch scene. Please try again later.")
