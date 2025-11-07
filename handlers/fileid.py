from telethon import events

def register_fileid_handler(bot):
    @bot.on(events.NewMessage(pattern=r"^/fileid$"))
    async def fileid_handler(event):
        # Only process if the command is a reply to a media message
        if not event.is_reply:
            await event.reply("❌ Please reply to a media message (photo, video, document, audio, etc) with /fileid.")
            return

        reply_msg = await event.get_reply_message()
        m = reply_msg

        # Supported media
        if m.photo:
            file_id = m.photo
            t = "Photo"
        elif m.document:
            file_id = m.document
            t = "Document/Video/GIF/Audio"
        elif m.sticker:
            file_id = m.sticker
            t = "Sticker"
        elif m.voice:
            file_id = m.voice
            t = "Voice"
        elif m.audio:
            file_id = m.audio
            t = "Audio"
        elif m.video:
            file_id = m.video
            t = "Video"
        else:
            await event.reply("❌ Unsupported or no media found in replied message.")
            return

        # Show object information (Access Hash, ID) for developers
        await event.reply(f"「 ℹ️ {t} file info 」\n - ID: <code>{file_id.id}</code>
- Access Hash: <code>{file_id.access_hash}</code>
- File Reference: <code>{file_id.file_reference.hex()}</code>", parse_mode="html")
