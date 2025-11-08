# mydb.py
from telethon import events
from database import users
import json
from bson import ObjectId
from datetime import datetime

def register_mydb_handler(bot):

    @bot.on(events.NewMessage(pattern=r"^/mydb$"))
    async def mydb_handler(event):
        # Only respond in DM
        if not event.is_private:
            await event.reply("⚠️ Use this command in my DM for privacy.")
            return

        user_id = event.sender_id

        # Try fetching by both int and string types (Mongo can be unpredictable)
        user_data = users.find_one({"created_by_telegram_id": user_id}) or users.find_one(
            {"created_by_telegram_id": str(user_id)}
        )

        if not user_data:
            await event.reply("❌ No database entry found for your account.")
            return

        # Clean BSON and non-serializable fields
        def clean_mongo_data(data):
            if isinstance(data, dict):
                return {k: clean_mongo_data(v) for k, v in data.items()}
            elif isinstance(data, list):
                return [clean_mongo_data(i) for i in data]
            elif isinstance(data, ObjectId):
                return str(data)
            elif isinstance(data, datetime):
                return data.isoformat()
            else:
                return data

        cleaned_data = clean_mongo_data(user_data)
        formatted_json = json.dumps(cleaned_data, indent=3, ensure_ascii=False)

        # Telegram message size safety
        if len(formatted_json) > 4000:
            chunks = [formatted_json[i:i + 4000] for i in range(0, len(formatted_json), 4000)]
            await event.respond("📦 Your database data is large, sending in parts...")
            for chunk in chunks:
                await event.respond(f"<code>{chunk}</code>", parse_mode="html")
        else:
            await event.respond(f"<code>{formatted_json}</code>", parse_mode="html")