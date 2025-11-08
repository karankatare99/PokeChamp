import asyncio
import random
import platform
import subprocess
from datetime import datetime
from telethon import TelegramClient, events
from config import API_ID, API_HASH, BOT_TOKEN

from handlers.user_handlers import register_user_handlers
from handlers.game_menu_installer import register_game_handlers
from handlers.game import register_gameload_handlers
from handlers.save import register_save_handlers
from handlers.hunt import register_hunt_handlers
from handlers.fileid import register_fileid_handler
from handlers.mydb import register_mydb_handler
# Initialize bot
bot = TelegramClient("bot", API_ID, API_HASH).start(bot_token=BOT_TOKEN)

LOG_ID = -1003048791988
preview_img = "https://x0.at/7hqK.mp4"


def get_latest_commit():
    """Fetch latest git commit details (id, message, author, date)"""
    try:
        commit_id = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], text=True
        ).strip()
        commit_msg = subprocess.check_output(
            ["git", "log", "-1", "--pretty=%s"], text=True
        ).strip()
        author = subprocess.check_output(
            ["git", "log", "-1", "--pretty=%an"], text=True
        ).strip()
        commit_date = subprocess.check_output(
            ["git", "log", "-1", "--pretty=%cd", "--date=iso"], text=True
        ).strip()
        return commit_id, commit_msg, author, commit_date
    except Exception as e:
        return None, None, None, str(e)


async def send_startup_log():
    """Send startup log message, then commit details"""
    python_ver = platform.python_version()
    telethon_ver = getattr(__import__('telethon'), '__version__', 'Unknown')

    start_texts = [
        " *⟳ ˹ PokeBot˼ Bᴏᴏᴛɪɴɢ ᴜᴘ... Pʟᴇᴀsᴇ Wᴀɪᴛ ᴀ ᴍᴏᴍᴇɴᴛ!*",
        " *⟳ ˹ PokeBot˼ Sᴛᴀʀᴛɪɴɢ Sʏsᴛᴇᴍ... Hᴀɴɢ ᴏɴ ᴀ Sᴇᴄ!*",
        " *⟳ ˹ PokeBot˼ Lᴀᴜɴᴄʜɪɴɢ... Sᴇᴛᴛɪɴɢ ᴜᴘ Cᴏᴍᴘᴏɴᴇɴᴛs!*"
    ]

    hint_texts = [
        " *⟲ Hᴀᴠɪɴɢ ᴛʀᴏᴜʙʟᴇ? Cʜᴇᴄᴋ ᴛʜᴇ ʟᴏɢs ғᴏʀ ᴅᴇᴛᴀɪʟs*",
        " *⟲ Fᴀᴄɪɴɢ ɪssᴜᴇs? Rᴇᴠɪᴇᴡ ʟᴏɢs ᴛᴏ ᴅɪᴀɢɴᴏsᴇ!*",
        " *⟲ Sᴏᴍᴇᴛʜɪɴɢ ᴏғғ? Cᴏɴsᴜʟᴛ ʟᴏɢs ғᴏʀ ᴄʟᴜᴇs!*"
    ]

    # Main startup message
    log_text = f"""
{random.choice(start_texts)} [ㅤ]({preview_img})

{random.choice(hint_texts)}

ㅤㅤPʏᴛʜᴏɴ ⋉ `{python_ver}`
ㅤㅤTᴇʟᴇᴛʜᴏɴ ⋉ `{telethon_ver}`
"""

    try:
        await bot.send_message(LOG_ID, log_text)
        print("🪵 Startup log sent successfully.")
    except Exception as e:
        print(f"⚠️ Failed to send startup log: {e}")
        return  # Skip commit log if startup failed

    # Small delay before sending commit info
    await asyncio.sleep(2)

    # Fetch commit info
    commit_id, commit_msg, author, commit_date = get_latest_commit()

    if commit_id:
        commit_text = f"""
[INFO] - `{commit_id}`  
• Message: `{commit_msg}`  
• Date: `{commit_date}`
"""
    else:
        commit_text = "No commit info found (Git not initialized or .git folder missing)."

    try:
        await bot.send_message(LOG_ID, commit_text)
        print("commit info sent")
    except Exception as e:
        print(f"Failed to send commit info: {e}")


def main():
    """Main function to start the bot"""
    print("Starting Pokémon Showdown Bot...")

    # Register all handlers
    register_user_handlers(bot)
    register_game_handlers(bot)
    register_gameload_handlers(bot)
    register_save_handlers(bot)
    register_fileid_handler(bot)
    register_hunt_handlers(bot)
    register_mydb_handler(bot)
    print("✅ All handlers registered successfully!")
    print("🤖 Bot is running...")

    # Schedule startup log + commit info
    bot.loop.create_task(send_startup_log())

    # Run bot
    bot.run_until_disconnected()


if __name__ == "__main__":
    main()
