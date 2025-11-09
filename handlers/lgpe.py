from telethon import events, Button
from database import users, sessions
import asyncio,json,os
space_id = -1003239018222
async def inline_editor(msgid, inlinetext, event,bot):
  data = event.data.decode("utf-8")
  if data == f"gameload:pikachu:34:Chase-Elaine":
    parts = data.split(":")
    msg_id = int(parts[2])
    msg = await bot.get_messages(space_id, ids=msg_id)
    if not msg:
      await event.respond("⚠️ Could not fetch the media for your game scene.")
      return
    inline_msg = await event.edit(file = msg.media,buttons = [Button.inline("Chase",data=b"gameload:pikachu:58:Let's Go:Boy"),Button.inline("Elaine",data=b"gameload:pikachu:58:Let's Go:Girl")])
    return
