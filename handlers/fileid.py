from telethon import events

def register_fileid_handler(bot):
    @bot.on(events.NewMessage(pattern=r"^/fileid$"))
    async def fileid_handler(event):
        # Only process if the command is a reply to a media message
        if not event.is_reply:
            await event.reply("❌ Please reply to a media message (photo, video, document, audio, etc.) with /fileid.")
            return

        # Get the replied message
        m = await event.get_reply_message()

        # Detect media type and get file object
        if m.photo:
            file = m.photo
            media_type = "📷 Photo"
        elif m.video:
            file = m.video
            media_type = "🎥 Video"
        elif m.document:
            file = m.document
            media_type = "📄 Document / GIF / File"
        elif m.sticker:
            file = m.sticker
            media_type = "🌟 Sticker"
        elif m.voice:
            file = m.voice
            media_type = "🎙 Voice"
        elif m.audio:
            file = m.audio
            media_type = "🎵 Audio"
        else:
            await event.reply("❌ Unsupported or no media found in the replied message.")
            return

        # Send formatted file info
        msg = (
            f"<b>{media_type} File Info</b>\n"
            f"• <b>ID:</b> <code>{file.id}</code>\n"
            f"• <b>Access Hash:</b> <code>{file.access_hash}</code>\n"
            f"• <b>File Reference:</b> <code>{file.file_reference.hex()}</code>"
        )

        await event.reply(msg, parse_mode="html")
