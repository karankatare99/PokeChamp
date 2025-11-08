# mydb_handler.py
from telethon import events
from database import users
import json

# Register handler
def register_mydb_handler(bot):

    @bot.on(events.NewMessage(pattern=r"^/mydb$"))
    async def mydb_handler(event):
        # Only respond in private chat
        if not event.is_private:
            await event.reply("⚠️ Use this command in my DM for privacy.")
            return

        user_id = event.sender_id

        # Find user in MongoDB
        user_data = users.find_one({"created_by_telegram_id": {"$numberLong": str(user_id)}})

        # If no user found, try alternate field type (some Mongo drivers store it as int)
        if not user_data:
            user_data = users.find_one({"created_by_telegram_id": user_id})

        if not user_data:
            await event.reply("❌ No database entry found for your account.")
            return

        # Convert ObjectId and other Mongo special fields safely
        def clean_mongo_data(data):
            if isinstance(data, dict):
                return {k: clean_mongo_data(v) for k, v in data.items()}
            elif isinstance(data, list):
                return [clean_mongo_data(i) for i in data]
            elif hasattr(data, "isoformat"):  # handle datetime
                return data.isoformat()
            elif isinstance(data, bytes):
                return data.decode(errors="ignore")
            else:
                return data

        cleaned_data = clean_mongo_data(user_data)

        # Convert to formatted JSON
        formatted_json = json.dumps(cleaned_data, indent=3, ensure_ascii=False)

        # Telegram has message limits — handle large data safely
        if len(formatted_json) > 4000:
            # Split into chunks
            chunks = [formatted_json[i:i+4000] for i in range(0, len(formatted_json), 4000)]
            await event.respond("📦 Your database data is large, sending in parts...")
            for chunk in chunks:
                await event.respond(f"<code>{chunk}</code>", parse_mode="html")
        else:
            await event.respond(f"<code>{formatted_json}</code>", parse_mode="html")