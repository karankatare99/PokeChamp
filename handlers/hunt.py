# hunt.py --
# dont even think about touching the code ;D
from telethon import events, Button
from database import users, sessions, wild_encounters
from datetime import datetime, timedelta
import random
import json
import math
from bson import ObjectId
import asyncio

# Load Pokémon data
with open('base.json', 'r') as f:
    POKEMON_DATA = json.load(f)

with open('moves.json', 'r') as f:
    MOVES_DATA = json.load(f)

# Natures and their effects
NATURES = {
    "Hardy": {"increased": None, "decreased": None},
    "Lonely": {"increased": "attack", "decreased": "defense"},
    "Brave": {"increased": "attack", "decreased": "speed"},
    "Adamant": {"increased": "attack", "decreased": "sp_atk"},
    "Naughty": {"increased": "attack", "decreased": "sp_def"},
    "Bold": {"increased": "defense", "decreased": "attack"},
    "Relaxed": {"increased": "defense", "decreased": "speed"},
    "Impish": {"increased": "defense", "decreased": "sp_atk"},
    "Lax": {"increased": "defense", "decreased": "sp_def"},
    "Timid": {"increased": "speed", "decreased": "attack"},
    "Hasty": {"increased": "speed", "decreased": "defense"},
    "Jolly": {"increased": "speed", "decreased": "sp_atk"},
    "Naive": {"increased": "speed", "decreased": "sp_def"},
    "Modest": {"increased": "sp_atk", "decreased": "attack"},
    "Mild": {"increased": "sp_atk", "decreased": "defense"},
    "Quiet": {"increased": "sp_atk", "decreased": "speed"},
    "Bashful": {"increased": None, "decreased": None},
    "Rash": {"increased": "sp_atk", "decreased": "sp_def"},
    "Calm": {"increased": "sp_def", "decreased": "attack"},
    "Gentle": {"increased": "sp_def", "decreased": "defense"},
    "Sassy": {"increased": "sp_def", "decreased": "speed"},
    "Careful": {"increased": "sp_def", "decreased": "sp_atk"},
    "Quirky": {"increased": None, "decreased": None}
}

# Global states
hunt_cooldowns = {}
battle_states = {}
starter_selection = {}
button_cooldowns = {}

def get_pokemon_image_url(pokemon_id):
    """Get Pokémon image from PokeAPI"""
    return f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{pokemon_id}.png"

def create_hp_bar(current_hp, max_hp, length=10):
    """Create a visual HP bar"""
    if max_hp == 0:
        percentage = 0
    else:
        percentage = current_hp / max_hp
    
    filled = int(percentage * length)
    empty = length - filled
    
    # Choose color based on HP percentage
    if percentage > 0.5:
        bar_char = "█"
        color = "🟢"
    elif percentage > 0.2:
        bar_char = "█"
        color = "🟡"
    else:
        bar_char = "█"
        color = "🔴"
    
    bar = bar_char * filled + "░" * empty
    return f"{color} {bar} {current_hp}/{max_hp}"

def calculate_stat(base_stat, iv, ev, level, nature_modifier=1.0, is_hp=False):
    """Calculate Pokémon stat using official formula"""
    if is_hp:
        return int(((2 * base_stat + iv + (ev / 4)) * level / 100) + level + 10)
    else:
        return int((((2 * base_stat + iv + (ev / 4)) * level / 100) + 5) * nature_modifier)

def get_nature_modifier(nature, stat):
    """Get nature modifier for a specific stat"""
    nature_data = NATURES.get(nature, {"increased": None, "decreased": None})
    if nature_data["increased"] == stat:
        return 1.1
    elif nature_data["decreased"] == stat:
        return 0.9
    return 1.0

def calculate_all_stats(pokemon_data, ivs, evs, level, nature):
    """Calculate all stats for a Pokémon"""
    base_stats = pokemon_data["base_stats"]
    
    stats = {
        "hp": calculate_stat(base_stats["hp"], ivs["hp"], evs["hp"], level, is_hp=True),
        "attack": calculate_stat(base_stats["attack"], ivs["attack"], evs["attack"], level, 
                             get_nature_modifier(nature, "attack")),
        "defense": calculate_stat(base_stats["defense"], ivs["defense"], evs["defense"], level, 
                             get_nature_modifier(nature, "defense")),
        "sp_atk": calculate_stat(base_stats["sp_atk"], ivs["sp_atk"], evs["sp_atk"], level, 
                             get_nature_modifier(nature, "sp_atk")),
        "sp_def": calculate_stat(base_stats["sp_def"], ivs["sp_def"], evs["sp_def"], level, 
                             get_nature_modifier(nature, "sp_def")),
        "speed": calculate_stat(base_stats["speed"], ivs["speed"], evs["speed"], level, 
                             get_nature_modifier(nature, "speed"))
    }
    
    return stats

def calculate_damage(attacker_level, power, attack, defense, modifier=1.0):
    """Calculate damage using simplified Pokémon formula"""
    if power is None or power == 0:
        return 0
    
    # Random factor between 0.85 and 1.0
    random_factor = random.uniform(0.85, 1.0)
    
    damage = (((2 * attacker_level / 5 + 2) * power * (attack / defense)) / 50 + 2) * modifier * random_factor
    return max(1, int(damage))

def calculate_catch_rate(max_hp, current_hp, pokemon_catch_rate, ball_modifier=1.0):
    """Calculate catch probability"""
    catch_value = ((3 * max_hp - 2 * current_hp) * ball_modifier * pokemon_catch_rate) / (3 * max_hp)
    # Convert to probability (0-100%)
    catch_chance = min(100, (catch_value / 255) * 100)
    return catch_chance

def get_pokemon_moves(species, level):
    """Get moves a Pokémon should know at a given level"""
    species_lower = species.lower()
    if species_lower not in MOVES_DATA:
        return []
    
    levelup_moves = MOVES_DATA[species_lower].get("levelup_moves", [])
    known_moves = []
    
    for move_data in levelup_moves:
        if move_data["level"] <= level:
            known_moves.append(move_data)
    
    # Return last 4 moves learned
    return known_moves[-4:] if len(known_moves) > 4 else known_moves

def get_pokemon_by_name(name):
    """Find Pokémon data by name"""
    name_lower = name.lower()
    for poke_id, poke_data in POKEMON_DATA.items():
        if poke_data["name"].lower() == name_lower:
            return poke_id, poke_data
    return None, None

def generate_wild_pokemon(species=None, level=5):
    """Generate a wild Pokémon with random IVs and stats"""
    if species is None:
        # Random Pokémon from available data
        poke_id = random.choice(list(POKEMON_DATA.keys()))
        pokemon_data = POKEMON_DATA[poke_id]
    else:
        poke_id, pokemon_data = get_pokemon_by_name(species)
        if not pokemon_data:
            return None
    
    # Generate random IVs (0-31)
    ivs = {stat: random.randint(0, 31) for stat in ["hp", "attack", "defense", "sp_atk", "sp_def", "speed"]}
    
    # Wild Pokémon have no EVs
    evs = {stat: 0 for stat in ["hp", "attack", "defense", "sp_atk", "sp_def", "speed"]}
    
    # Random nature
    nature = random.choice(list(NATURES.keys()))
    
    # Calculate stats
    stats = calculate_all_stats(pokemon_data, ivs, evs, level, nature)
    
    # Get moves
    moves = get_pokemon_moves(pokemon_data["name"], level)
    
    # Get types
    types = [pokemon_data["type1"]]
    if pokemon_data.get("type2"):
        types.append(pokemon_data["type2"])
    
    wild_pokemon = {
        "id": poke_id,
        "species": pokemon_data["name"],
        "level": level,
        "ivs": ivs,
        "evs": evs,
        "nature": nature,
        "stats": stats,
        "current_hp": stats["hp"],
        "max_hp": stats["hp"],
        "moves": moves,
        "catch_rate": pokemon_data.get("catch_rate", 45),
        "ev_yield": pokemon_data.get("ev_yield", {"sp_atk": 1}),
        "types": types
    }
    
    return wild_pokemon

def register_hunt_handlers(bot):
    
    @bot.on(events.NewMessage(pattern="/hunt"))
    async def hunt_handler(event):
        user_id = event.sender_id
        
        # Check if in group
        if event.is_group:
            button = Button.url("🎮 𝖴𝗌𝖾 𝗂𝗇 𝖣𝖬", f"t.me/{(await bot.get_me()).username}?start=hunt")
            await event.respond(
                "ㅤ─━━━━━━━━━━─\n"
                "ㅤ       < 𝖧𝖴𝖭𝖳 𝖢𝖮𝖬𝖬𝖠𝖭𝖣 >\n"
                "ㅤ                 ─━━━━━━━━━━─\n\n"
                "🌲 𝖳𝗈 𝗁𝗎𝗇𝗍 𝖿𝗈𝗋 𝖯𝗈𝗄é𝗆𝗈𝗇, 𝗉𝗅𝖾𝖺𝗌𝖾 𝗎𝗌𝖾 𝗍𝗁𝗂𝗌\n"
                "   𝖼𝗈𝗆𝗆𝖺𝗇𝖽 𝗂𝗇 𝗉𝗋𝗂𝗏𝖺𝗍𝖾 𝖼𝗁𝖺𝗍 𝗐𝗂𝗍𝗁 𝗍𝗁𝖾 𝖻𝗈𝗍!",
                buttons=[button]
            )
            return
        
        # Check if logged in
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond(
                "「 🔒 𝖫𝖮𝖦𝖨𝖭 𝖱𝖤𝖰𝖴𝖨𝖱𝖤𝖣 」\n\n"
                "⚠️ 𝖸𝗈𝗎 𝗇𝖾𝖾𝖽 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝖿𝗂𝗋𝗌𝗍!\n\n"
                "𝖯𝗅𝖾𝖺𝗌𝖾 𝗎𝗌𝖾 /start 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝗈𝗋 𝖼𝗋𝖾𝖺𝗍𝖾 𝖺𝗇 𝖺𝖼𝖼𝗈𝗎𝗇𝗍."
            )
            return
        
        user = users.find_one({"uid": session["uid"]})
        
        # Check cooldown (3 seconds)
        now = datetime.now()
        if user_id in hunt_cooldowns:
            last_hunt = hunt_cooldowns[user_id]
            if (now - last_hunt).total_seconds() < 3:
                remaining = 3 - int((now - last_hunt).total_seconds())
                await event.respond(
                    f"⏳ 𝖯𝗅𝖾𝖺𝗌𝖾 𝗐𝖺𝗂𝗍 {remaining} 𝗌𝖾𝖼𝗈𝗇𝖽(𝗌) 𝖻𝖾𝖿𝗈𝗋𝖾 𝗁𝗎𝗇𝗍𝗂𝗇𝗀 𝖺𝗀𝖺𝗂𝗇!"
                )
                return
        
        # Check if user needs to select starter
        if not user.get("pokemon") or len(user.get("pokemon", [])) == 0:
            if user_id in starter_selection:
                await event.respond("🎯 𝖸𝗈𝗎 𝖺𝗅𝗋𝖾𝖺𝖽𝗒 𝗁𝖺𝗏𝖾 𝖺 𝗌𝗍𝖺𝗋𝗍𝖾𝗋 𝗌𝖾𝗅𝖾𝖼𝗍𝗂𝗈𝗇 𝗉𝖾𝗇𝖽𝗂𝗇𝗀!")
                return
            
            starter_selection[user_id] = True
            buttons = [
                [Button.inline("🔥 𝖢𝗁𝖺𝗋𝗆𝖺𝗇𝖽𝖾𝗋", b"starter:charmander")],
                [Button.inline("🌿 𝖡𝗎𝗅𝖻𝖺𝗌𝖺𝗎𝗋", b"starter:bulbasaur")],
                [Button.inline("💧 𝖲𝗊𝗎𝗂𝗋𝗍𝗅𝖾", b"starter:squirtle")],
                [Button.inline("⚡ 𝖯𝗂𝗄𝖺𝖼𝗁𝗎 (𝖣𝖾𝖿𝖺𝗎𝗅𝗍)", b"starter:pikachu")]
            ]
            
            await event.respond(
                "ㅤ─━━━━━━━━━━─\n"
                "ㅤ  < 𝖢𝖧𝖮𝖮𝖲𝖤 𝖸𝖮𝖴𝖱 𝖲𝖳𝖠𝖱𝖳𝖤𝖱 >\n"
                "ㅤ                 ─━━━━━━━━━━─\n\n"
                "👋 𝖶𝖾𝗅𝖼𝗈𝗆𝖾 𝗍𝗈 𝗒𝗈𝗎𝗋 𝖯𝗈𝗄é𝗆𝗈𝗇 𝗃𝗈𝗎𝗋𝗇𝖾𝗒!\n\n"
                "𝖯𝗅𝖾𝖺𝗌𝖾 𝖼𝗁𝗈𝗈𝗌𝖾 𝗒𝗈𝗎𝗋 𝗌𝗍𝖺𝗋𝗍𝖾𝗋 𝖯𝗈𝗄é𝗆𝗈𝗇:\n\n"
                "🔥 **𝖢𝗁𝖺𝗋𝗆𝖺𝗇𝖽𝖾𝗋** - 𝖥𝗂𝗋𝖾 𝖳𝗒𝗉𝖾\n"
                "🌿 **𝖡𝗎𝗅𝖻𝖺𝗌𝖺𝗎𝗋** - 𝖦𝗋𝖺𝗌𝗌/𝖯𝗈𝗂𝗌𝗈𝗇 𝖳𝗒𝗉𝖾\n"
                "💧 **𝖲𝗊𝗎𝗂𝗋𝗍𝗅𝖾** - 𝖶𝖺𝗍𝖾𝗋 𝖳𝗒𝗉𝖾\n"
                "⚡ **𝖯𝗂𝗄𝖺𝖼𝗁𝗎** - 𝖤𝗅𝖾𝖼𝗍𝗋𝗂𝖼 𝖳𝗒𝗉𝖾\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "⏰ 𝖢𝗁𝗈𝗈𝗌𝖾 𝗐𝗂𝗌𝖾𝗅𝗒! 𝖳𝗁𝗂𝗌 𝗐𝗂𝗅𝗅 𝖻𝖾 𝗒𝗈𝗎𝗋 𝖿𝗂𝗋𝗌𝗍 𝗉𝖺𝗋𝗍𝗇𝖾𝗋!",
                buttons=buttons
            )
            return
        
        # Update cooldown
        hunt_cooldowns[user_id] = now
        
        # Generate wild Pokémon
        wild_level = random.randint(3, 10)
        wild_pokemon = generate_wild_pokemon(level=wild_level)
        
        if not wild_pokemon:
            await event.respond("❌ 𝖭𝗈 𝖯𝗈𝗄é𝗆𝗈𝗇 𝖿𝗈𝗎𝗇𝖽!")
            return
        
        # Store encounter
        encounter_id = str(ObjectId())
        wild_encounters.insert_one({
            "_id": encounter_id,
            "user_id": user_id,
            "uid": session["uid"],
            "pokemon": wild_pokemon,
            "timestamp": now
        })
        
        # Store in battle state
        battle_states[user_id] = {
            "encounter_id": encounter_id,
            "wild_pokemon": wild_pokemon,
            "player_pokemon_index": 0
        }
        
        # Format encounter message
        types_str = "/".join(wild_pokemon["types"])
        iv_total = sum(wild_pokemon["ivs"].values())
        iv_percent = round((iv_total / 186) * 100, 1)
        
        # Get Pokémon image URL
        image_url = get_pokemon_image_url(wild_pokemon["id"])
        
        buttons = [
            [Button.inline("⚔️ 𝖤𝗇𝗀𝖺𝗀𝖾", b"battle:engage"), 
             Button.inline("📊 𝖤𝖵 𝖸𝗂𝖾𝗅𝖽", b"battle:ev_yield")]
        ]
        
        message_text = (
            f"ㅤ─━━━━━━━━━━─\n"
            f"ㅤ  < 𝖶𝖨𝖫𝖣 𝖯𝖮𝖪É𝖬𝖮𝖭 >\n"
            f"ㅤ                 ─━━━━━━━━━━─\n\n"
            f"🌲 𝖠 𝗐𝗂𝗅𝖽 **{wild_pokemon['species']}** 𝖺𝗉𝗉𝖾𝖺𝗋𝖾𝖽!\n\n"
            f"```\n"
            f"📊 𝖲𝖳𝖠𝖳𝖲\n"
            f"├─ 𝖫𝖾𝗏𝖾𝗅: {wild_pokemon['level']}\n"
            f"├─ 𝖳𝗒𝗉𝖾: {types_str}\n"
            f"├─ 𝖧𝖯: {create_hp_bar(wild_pokemon['current_hp'], wild_pokemon['max_hp'])}\n"
            f"├─ 𝖭𝖺𝗍𝗎𝗋𝖾: {wild_pokemon['nature']}\n"
            f"└─ 𝖨𝖵: {iv_percent}%\n"
            f"```\n"
            f"𝖶𝗁𝖺𝗍 𝗐𝗂𝗅𝗅 𝗒𝗈𝗎 𝖽𝗈?"
        )
        
        # Send with image
        try:
            await event.respond(message_text, buttons=buttons, file=image_url)
        except:
            # Fallback without image
            await event.respond(message_text, buttons=buttons)
    
    @bot.on(events.CallbackQuery(pattern=b"starter:(.*)"))
    async def starter_selection_handler(event):
        user_id = event.sender_id
        starter_choice = event.pattern_match.group(1).decode()
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        if user_id not in starter_selection:
            await event.answer("❌ 𝖭𝗈 𝗌𝗍𝖺𝗋𝗍𝖾𝗋 𝗌𝖾𝗅𝖾𝖼𝗍𝗂𝗈𝗇 𝗉𝖾𝗇𝖽𝗂𝗇𝗀.", alert=True)
            return
        
        # Generate starter Pokémon
        starter_pokemon = generate_wild_pokemon(species=starter_choice, level=5)
        
        if not starter_pokemon:
            await event.answer("❌ 𝖲𝗍𝖺𝗋𝗍𝖾𝗋 𝗇𝗈𝗍 𝖿𝗈𝗎𝗇𝖽!", alert=True)
            return
        
        # Create Pokémon document
        pokemon_doc = {
            "_id": str(ObjectId()),
            "species": starter_pokemon["species"],
            "level": starter_pokemon["level"],
            "ivs": starter_pokemon["ivs"],
            "evs": starter_pokemon["evs"],
            "nature": starter_pokemon["nature"],
            "moves": [m["move"] for m in starter_pokemon["moves"]],
            "caught_at": datetime.now(),
            "trainer_uid": session["uid"]
        }
        
        # Add to user's Pokémon
        users.update_one(
            {"uid": session["uid"]},
            {
                "$push": {"pokemon": pokemon_doc["_id"]},
                "$set": {f"pokemon_data.{pokemon_doc['_id']}": pokemon_doc}
            }
        )
        
        del starter_selection[user_id]
        
        await event.edit(
            f"ㅤ─━━━━━━━━━━─\n"
            f"ㅤ  < 𝖲𝖳𝖠𝖱𝖳𝖤𝖱 𝖱𝖤𝖢𝖤𝖨𝖵𝖤𝖣 >\n"
            f"ㅤ                 ─━━━━━━━━━━─\n\n"
            f"🎉 𝖢𝗈𝗇𝗀𝗋𝖺𝗍𝗎𝗅𝖺𝗍𝗂𝗈𝗇𝗌!\n\n"
            f"𝖸𝗈𝗎 𝗋𝖾𝖼𝖾𝗂𝗏𝖾𝖽 **{starter_pokemon['species']}**!\n\n"
            f"📊 **𝖲𝗍𝖺𝗍𝗌:**\n"
            f"  • 𝖫𝖾𝗏𝖾𝗅: {starter_pokemon['level']}\n"
            f"  • 𝖭𝖺𝗍𝗎𝗋𝖾: {starter_pokemon['nature']}\n"
            f"  • 𝖧𝖯: {starter_pokemon['stats']['hp']}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"✨ 𝖸𝗈𝗎𝗋 𝗃𝗈𝗎𝗋𝗇𝖾𝗒 𝖻𝖾𝗀𝗂𝗇𝗌 𝗇𝗈𝗐!\n"
            f"𝖴𝗌𝖾 /hunt 𝗍𝗈 𝖿𝗂𝗇𝖽 𝗆𝗈𝗋𝖾 𝖯𝗈𝗄é𝗆𝗈𝗇!"
        )

    @bot.on(events.CallbackQuery(pattern=b"battle:ev_yield"))
    async def ev_yield_handler(event):
        user_id = event.sender_id
        
        # Anti-spam check
        if user_id in button_cooldowns:
            if (datetime.now() - button_cooldowns[user_id]).total_seconds() < 2:
                await event.answer("⏳ 𝖯𝗅𝖾𝖺𝗌𝖾 𝗐𝖺𝗂𝗍 𝖺 𝗆𝗈𝗆𝖾𝗇𝗍...", alert=True)
                return
        
        button_cooldowns[user_id] = datetime.now()
        
        if user_id not in battle_states:
            await event.answer("❌ 𝖭𝗈 𝖺𝖼𝗍𝗂𝗏𝖾 𝖻𝖺𝗍𝗍𝗅𝖾.", alert=True)
            return
        
        wild_pokemon = battle_states[user_id]["wild_pokemon"]
        ev_yield = wild_pokemon["ev_yield"]
        
        ev_text = "\n".join([f"  • {stat.upper().replace('_', ' ')}: +{value}" for stat, value in ev_yield.items() if value > 0])
        
        await event.answer(
            f"📊 𝖤𝖵 𝖸𝗂𝖾𝗅𝖽 𝖿𝗈𝗋 {wild_pokemon['species']}:\n\n{ev_text}",
            alert=True
        )
    
    @bot.on(events.CallbackQuery(pattern=b"battle:engage"))
    async def battle_engage_handler(event):
        user_id = event.sender_id
        
        # Anti-spam check
        if user_id in button_cooldowns:
            if (datetime.now() - button_cooldowns[user_id]).total_seconds() < 2:
                await event.answer("⏳ 𝖯𝗅𝖾𝖺𝗌𝖾 𝗐𝖺𝗂𝗍 𝖺 𝗆𝗈𝗆𝖾𝗇𝗍...", alert=True)
                return
        
        button_cooldowns[user_id] = datetime.now()
        
        if user_id not in battle_states:
            await event.answer("❌ 𝖭𝗈 𝖺𝖼𝗍𝗂𝗏𝖾 𝖻𝖺𝗍𝗍𝗅𝖾.", alert=True)
            return
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        wild_pokemon = battle_states[user_id]["wild_pokemon"]
        
        # Get player's first Pokémon
        if not user.get("pokemon") or len(user.get("pokemon", [])) == 0:
            await event.answer("❌ 𝖸𝗈𝗎 𝗁𝖺𝗏𝖾 𝗇𝗈 𝖯𝗈𝗄é𝗆𝗈𝗇!", alert=True)
            return
        
        player_pokemon_id = user["pokemon"][0]
        player_pokemon_data = user.get("pokemon_data", {}).get(player_pokemon_id)
        
        if not player_pokemon_data:
            await event.answer("❌ 𝖯𝗈𝗄é𝗆𝗈𝗇 𝖽𝖺𝗍𝖺 𝗇𝗈𝗍 𝖿𝗈𝗎𝗇𝖽!", alert=True)
            return
        
        # Recalculate player Pokémon stats
        poke_id, base_data = get_pokemon_by_name(player_pokemon_data["species"])
        if not base_data:
            await event.answer("❌ 𝖯𝗈𝗄é𝗆𝗈𝗇 𝖽𝖺𝗍𝖺 𝗇𝗈𝗍 𝖿𝗈𝗎𝗇𝖽!", alert=True)
            return
        
        player_stats = calculate_all_stats(
            base_data,
            player_pokemon_data["ivs"],
            player_pokemon_data["evs"],
            player_pokemon_data["level"],
            player_pokemon_data["nature"]
        )
        
        player_pokemon_data["stats"] = player_stats
        player_pokemon_data["current_hp"] = player_stats["hp"]
        player_pokemon_data["max_hp"] = player_stats["hp"]
        
        # Get player moves
        player_moves = get_pokemon_moves(player_pokemon_data["species"], player_pokemon_data["level"])
        
        # Create move buttons (2 per row)
        move_buttons = []
        row = []
        for i, move in enumerate(player_moves[:4]):
            row.append(Button.inline(f"⚡ {move['move']}", f"battle:move:{i}".encode()))
            if len(row) == 2 or i == len(player_moves) - 1:
                move_buttons.append(row)
                row = []
        
        # Add switch and run buttons
        action_buttons = [
            [Button.inline("🔄 𝖲𝗐𝗂𝗍𝖼𝗁", b"battle:switch"), 
             Button.inline("🏃 𝖱𝗎𝗇", b"battle:run")]
        ]
        
        all_buttons = move_buttons + action_buttons
        
        # Store updated player Pokémon in battle state
        battle_states[user_id]["player_pokemon"] = player_pokemon_data
        battle_states[user_id]["player_moves"] = player_moves
        
        player_hp_bar = create_hp_bar(player_pokemon_data['current_hp'], player_pokemon_data['max_hp'])
        wild_hp_bar = create_hp_bar(wild_pokemon['current_hp'], wild_pokemon['max_hp'])
        
        await event.edit(
            f"ㅤ─━━━━━━━━━━─\n"
            f"ㅤ  < 𝖡𝖠𝖳𝖳𝖫𝖤 𝖲𝖳𝖠𝖱𝖳𝖤𝖣 >\n"
            f"ㅤ                 ─━━━━━━━━━━─\n\n"
            f"```\n"
            f"👤 {player_pokemon_data['species']} (𝖫𝗏𝗅.{player_pokemon_data['level']})\n"
            f"   {player_hp_bar}\n\n"
            f"🌲 𝖶𝗂𝗅𝖽 {wild_pokemon['species']} (𝖫𝗏𝗅.{wild_pokemon['level']})\n"
            f"   {wild_hp_bar}\n"
            f"```\n"
            f"𝖢𝗁𝗈𝗈𝗌𝖾 𝗒𝗈𝗎𝗋 𝗆𝗈𝗏𝖾:",
            buttons=all_buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"battle:move:(.*)"))
    async def battle_move_handler(event):
        user_id = event.sender_id
        move_index = int(event.pattern_match.group(1).decode())
        
        # Anti-spam check
        if user_id in button_cooldowns:
            if (datetime.now() - button_cooldowns[user_id]).total_seconds() < 2:
                await event.answer("⏳ 𝖯𝗅𝖾𝖺𝗌𝖾 𝗐𝖺𝗂𝗍 𝖺 𝗆𝗈𝗆𝖾𝗇𝗍...", alert=True)
                return
        
        button_cooldowns[user_id] = datetime.now()
        
        if user_id not in battle_states:
            await event.answer("❌ 𝖭𝗈 𝖺𝖼𝗍𝗂𝗏𝖾 𝖻𝖺𝗍𝗍𝗅𝖾.", alert=True)
            return
        
        state = battle_states[user_id]
        player_pokemon = state["player_pokemon"]
        wild_pokemon = state["wild_pokemon"]
        player_moves = state["player_moves"]
        
        if move_index >= len(player_moves):
            await event.answer("❌ 𝖨𝗇𝗏𝖺𝗅𝗂𝖽 𝗆𝗈𝗏𝖾.", alert=True)
            return
        
        selected_move = player_moves[move_index]
        
        # Calculate damage
        move_power = selected_move.get("power", 0)
        if move_power is None:
            move_power = 0
        
        # Determine if physical or special
        if selected_move["category"] == "Physical":
            attack_stat = player_pokemon["stats"]["attack"]
            defense_stat = wild_pokemon["stats"]["defense"]
        else:
            attack_stat = player_pokemon["stats"]["sp_atk"]
            defense_stat = wild_pokemon["stats"]["sp_def"]
        
        # Calculate damage
        damage = calculate_damage(
            player_pokemon["level"],
            move_power,
            attack_stat,
            defense_stat,
            modifier=1.0
        )
        
        # Apply damage
        wild_pokemon["current_hp"] = max(0, wild_pokemon["current_hp"] - damage)
        
        battle_log = f"⚡ {player_pokemon['species']} 𝗎𝗌𝖾𝖽 {selected_move['move']}!\n"
        
        if damage > 0:
            battle_log += f"💥 𝖣𝖾𝖺𝗅𝗍 {damage} 𝖽𝖺𝗆𝖺𝗀𝖾!\n"
        else:
            battle_log += f"❌ 𝖨𝗍 𝗁𝖺𝖽 𝗇𝗈 𝖾𝖿𝖿𝖾𝖼𝗍...\n"
        
        # Check if wild Pokémon fainted
        if wild_pokemon["current_hp"] <= 0:
            battle_log += f"\n✅ 𝖳𝗁𝖾 𝗐𝗂𝗅𝖽 {wild_pokemon['species']} 𝖿𝖺𝗂𝗇𝗍𝖾𝖽!\n"
            
            # Offer to catch or run
            buttons = [
                [Button.inline("⚾ 𝖳𝗁𝗋𝗈𝗐 𝖯𝗈𝗄é𝖻𝖺𝗅𝗅", b"battle:catch"), 
                 Button.inline("🏃 𝖫𝖾𝖺𝗏𝖾", b"battle:run")]
            ]
            
            await event.edit(
                f"ㅤ─━━━━━━━━━━─\n"
                f"ㅤ  < 𝖡𝖠𝖳𝖳𝖫𝖤 𝖱𝖤𝖲𝖴𝖫𝖳 >\n"
                f"ㅤ                 ─━━━━━━━━━━─\n\n"
                f"```\n{battle_log}```\n"
                f"𝖶𝗁𝖺𝗍 𝗐𝗂𝗅𝗅 𝗒𝗈𝗎 𝖽𝗈?",
                buttons=buttons
            )
            return
        
        # Wild Pokémon's turn
        wild_moves = wild_pokemon["moves"]
        if wild_moves:
            wild_move = random.choice(wild_moves)
            wild_power = wild_move.get("power", 0)
            if wild_power is None:
                wild_power = 0
            
            if wild_move["category"] == "Physical":
                wild_attack = wild_pokemon["stats"]["attack"]
                player_defense = player_pokemon["stats"]["defense"]
            else:
                wild_attack = wild_pokemon["stats"]["sp_atk"]
                player_defense = player_pokemon["stats"]["sp_def"]
            
            wild_damage = calculate_damage(
                wild_pokemon["level"],
                wild_power,
                wild_attack,
                player_defense,
                modifier=1.0
            )
            
            player_pokemon["current_hp"] = max(0, player_pokemon["current_hp"] - wild_damage)
            
            battle_log += f"\n🌲 𝖶𝗂𝗅𝖽 {wild_pokemon['species']} 𝗎𝗌𝖾𝖽 {wild_move['move']}!\n"
            if wild_damage > 0:
                battle_log += f"💥 𝖣𝖾𝖺𝗅𝗍 {wild_damage} 𝖽𝖺𝗆𝖺𝗀𝖾!\n"
            else:
                battle_log += f"❌ 𝖨𝗍 𝗁𝖺𝖽 𝗇𝗈 𝖾𝖿𝖿𝖾𝖼𝗍...\n"
        
        # Check if player Pokémon fainted
        if player_pokemon["current_hp"] <= 0:
            battle_log += f"\n💀 𝖸𝗈𝗎𝗋 {player_pokemon['species']} 𝖿𝖺𝗂𝗇𝗍𝖾𝖽!\n"
            battle_log += f"🏃 𝖸𝗈𝗎 𝗋𝖺𝗇 𝖺𝗐𝖺𝗒 𝗍𝗈 𝗌𝖺𝖿𝖾𝗍𝗒...\n"
            
            del battle_states[user_id]
            
            await event.edit(
                f"ㅤ─━━━━━━━━━━─\n"
                f"ㅤ  < 𝖡𝖠𝖳𝖳𝖫𝖤 𝖫𝖮𝖲𝖳 >\n"
                f"ㅤ                 ─━━━━━━━━━━─\n\n"
                f"```\n{battle_log}```"
            )
            return
        
        # Continue battle
        player_moves_list = state["player_moves"]
        move_buttons = []
        row = []
        for i, move in enumerate(player_moves_list[:4]):
            row.append(Button.inline(f"⚡ {move['move']}", f"battle:move:{i}".encode()))
            if len(row) == 2 or i == len(player_moves_list) - 1:
                move_buttons.append(row)
                row = []
        
        action_buttons = [
            [Button.inline("🔄 𝖲𝗐𝗂𝗍𝖼𝗁", b"battle:switch"), 
             Button.inline("🏃 𝖱𝗎𝗇", b"battle:run")]
        ]
        
        all_buttons = move_buttons + action_buttons
        
        player_hp_bar = create_hp_bar(player_pokemon['current_hp'], player_pokemon['max_hp'])
        wild_hp_bar = create_hp_bar(wild_pokemon['current_hp'], wild_pokemon['max_hp'])
        
        await event.edit(
            f"ㅤ─━━━━━━━━━━─\n"
            f"ㅤ  < 𝖡𝖠𝖳𝖳𝖫𝖤 >\n"
            f"ㅤ                 ─━━━━━━━━━━─\n\n"
            f"```\n{battle_log}\n"
            f"👤 {player_pokemon['species']} (𝖫𝗏𝗅.{player_pokemon['level']})\n"
            f"   {player_hp_bar}\n\n"
            f"🌲 𝖶𝗂𝗅𝖽 {wild_pokemon['species']} (𝖫𝗏𝗅.{wild_pokemon['level']})\n"
            f"   {wild_hp_bar}\n"
            f"```\n"
            f"𝖢𝗁𝗈𝗈𝗌𝖾 𝗒𝗈𝗎𝗋 𝗆𝗈𝗏𝖾:",
            buttons=all_buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"battle:catch"))
    async def battle_catch_handler(event):
        user_id = event.sender_id
        
        # Anti-spam check
        if user_id in button_cooldowns:
            if (datetime.now() - button_cooldowns[user_id]).total_seconds() < 2:
                await event.answer("⏳ 𝖯𝗅𝖾𝖺𝗌𝖾 𝗐𝖺𝗂𝗍 𝖺 𝗆𝗈𝗆𝖾𝗇𝗍...", alert=True)
                return
        
        button_cooldowns[user_id] = datetime.now()
        
        if user_id not in battle_states:
            await event.answer("❌ 𝖭𝗈 𝖺𝖼𝗍𝗂𝗏𝖾 𝖻𝖺𝗍𝗍𝗅𝖾.", alert=True)
            return
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        state = battle_states[user_id]
        wild_pokemon = state["wild_pokemon"]
        
        # Calculate catch rate
        catch_chance = calculate_catch_rate(
            wild_pokemon["max_hp"],
            wild_pokemon["current_hp"],
            wild_pokemon["catch_rate"],
            ball_modifier=1.0
        )
        
        # Attempt catch
        roll = random.uniform(0, 100)
        caught = roll <= catch_chance
        
        if caught:
            # Create Pokémon document
            pokemon_doc = {
                "_id": str(ObjectId()),
                "species": wild_pokemon["species"],
                "level": wild_pokemon["level"],
                "ivs": wild_pokemon["ivs"],
                "evs": wild_pokemon["evs"],
                "nature": wild_pokemon["nature"],
                "moves": [m["move"] for m in wild_pokemon["moves"]],
                "caught_at": datetime.now(),
                "trainer_uid": session["uid"]
            }
            
            # Add to user's Pokémon
            users.update_one(
                {"uid": session["uid"]},
                {
                    "$push": {"pokemon": pokemon_doc["_id"]},
                    "$set": {f"pokemon_data.{pokemon_doc['_id']}": pokemon_doc}
                }
            )
            
            del battle_states[user_id]
            
            iv_total = sum(wild_pokemon["ivs"].values())
            iv_percent = round((iv_total / 186) * 100, 1)
            
            await event.edit(
                f"ㅤ─━━━━━━━━━━─\n"
                f"ㅤ  < 𝖢𝖠𝖴𝖦𝖧𝖳 >\n"
                f"ㅤ                 ─━━━━━━━━━━─\n\n"
                f"✅ 𝖦𝗈𝗍𝖼𝗁𝖺! **{wild_pokemon['species']}** 𝗐𝖺𝗌 𝖼𝖺𝗎𝗀𝗁𝗍!\n\n"
                f"```\n"
                f"📊 𝖲𝖳𝖠𝖳𝖲\n"
                f"├─ 𝖫𝖾𝗏𝖾𝗅: {wild_pokemon['level']}\n"
                f"├─ 𝖭𝖺𝗍𝗎𝗋𝖾: {wild_pokemon['nature']}\n"
                f"└─ 𝖨𝖵: {iv_percent}%\n"
                f"```\n"
                f"🎉 {wild_pokemon['species']} 𝗁𝖺𝗌 𝖻𝖾𝖾𝗇 𝖺𝖽𝖽𝖾𝖽 𝗍𝗈 𝗒𝗈𝗎𝗋 𝗍𝖾𝖺𝗆!"
            )
        else:
            await event.edit(
                f"ㅤ─━━━━━━━━━━─\n"
                f"ㅤ  < 𝖤𝖲𝖢𝖠𝖯𝖤𝖣 >\n"
                f"ㅤ                 ─━━━━━━━━━━─\n\n"
                f"❌ 𝖮𝗁 𝗇𝗈! {wild_pokemon['species']} 𝖻𝗋𝗈𝗄𝖾 𝖿𝗋𝖾𝖾!\n\n"
                f"```\n𝖢𝖺𝗍𝖼𝗁 𝖢𝗁𝖺𝗇𝖼𝖾: {catch_chance:.1f}%```\n\n"
                f"💡 𝖳𝗋𝗒 𝗐𝖾𝖺𝗄𝖾𝗇𝗂𝗇𝗀 𝗂𝗍 𝗆𝗈𝗋𝖾 𝗇𝖾𝗑𝗍 𝗍𝗂𝗆𝖾!"
            )
            
            del battle_states[user_id]
    
    @bot.on(events.CallbackQuery(pattern=b"battle:run"))
    async def battle_run_handler(event):
        user_id = event.sender_id
        
        # Anti-spam check
        if user_id in button_cooldowns:
            if (datetime.now() - button_cooldowns[user_id]).total_seconds() < 2:
                await event.answer("⏳ 𝖯𝗅𝖾𝖺𝗌𝖾 𝗐𝖺𝗂𝗍 𝖺 𝗆𝗈𝗆𝖾𝗇𝗍...", alert=True)
                return
        
        button_cooldowns[user_id] = datetime.now()
        
        if user_id in battle_states:
            del battle_states[user_id]
        
        await event.edit(
            f"ㅤ─━━━━━━━━━━─\n"
            f"ㅤ  < 𝖱𝖠𝖭 𝖠𝖶𝖠𝖸 >\n"
            f"ㅤ                 ─━━━━━━━━━━─\n\n"
            f"🏃 𝖸𝗈𝗎 𝗌𝖺𝖿𝖾𝗅𝗒 𝗀𝗈𝗍 𝖺𝗐𝖺𝗒!\n\n"
            f"━━━━━━━━━━━━━━━━━━━━"
        )
    
    @bot.on(events.CallbackQuery(pattern=b"battle:switch"))
    async def battle_switch_handler(event):
        user_id = event.sender_id
        
        # Anti-spam check
        if user_id in button_cooldowns:
            if (datetime.now() - button_cooldowns[user_id]).total_seconds() < 2:
                await event.answer("⏳ 𝖯𝗅𝖾𝖺𝗌𝖾 𝗐𝖺𝗂𝗍 𝖺 𝗆𝗈𝗆𝖾𝗇𝗍...", alert=True)
                return
        
        button_cooldowns[user_id] = datetime.now()
        
        if user_id not in battle_states:
            await event.answer("❌ 𝖭𝗈 𝖺𝖼𝗍𝗂𝗏𝖾 𝖻𝖺𝗍𝗍𝗅𝖾.", alert=True)
            return
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        pokemon_list = user.get("pokemon", [])
        
        if len(pokemon_list) <= 1:
            await event.answer("❌ 𝖸𝗈𝗎 𝗁𝖺𝗏𝖾 𝗇𝗈 𝗈𝗍𝗁𝖾𝗋 𝖯𝗈𝗄é𝗆𝗈𝗇!", alert=True)
            return
        
        # Show list of Pokémon to switch to
        buttons = []
        for i, poke_id in enumerate(pokemon_list[:6]):
            poke_data = user.get("pokemon_data", {}).get(poke_id)
            if poke_data:
                buttons.append([Button.inline(
                    f"🔄 {poke_data['species']} (𝖫𝗏𝗅.{poke_data['level']})",
                    f"battle:switch_to:{i}".encode()
                )])
        
        buttons.append([Button.inline("🔙 𝖡𝖺𝖼𝗄", b"battle:engage")])
        
        await event.edit(
            f"ㅤ─━━━━━━━━━━─\n"
            f"ㅤ  < 𝖲𝖶𝖨𝖳𝖢𝖧 𝖯𝖮𝖪É𝖬𝖮𝖭 >\n"
            f"ㅤ                 ─━━━━━━━━━━─\n\n"
            f"𝖢𝗁𝗈𝗈𝗌𝖾 𝖺 𝖯𝗈𝗄é𝗆𝗈𝗇 𝗍𝗈 𝗌𝗐𝗂𝗍𝖼𝗁 𝗍𝗈:",
            buttons=buttons
        )

    @bot.on(events.NewMessage(pattern="/mypokemons"))
    async def mypokemons_handler(event):
        user_id = event.sender_id
        
        if event.is_group:
            return
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond(
                "「 🔒 𝖫𝖮𝖦𝖨𝖭 𝖱𝖤𝖰𝖴𝖨𝖱𝖤𝖣 」\n\n"
                "⚠️ 𝖸𝗈𝗎 𝗇𝖾𝖾𝖽 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝖿𝗂𝗋𝗌𝗍!\n\n"
                "𝖯𝗅𝖾𝖺𝗌𝖾 𝗎𝗌𝖾 /start 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝗈𝗋 𝖼𝗋𝖾𝖺𝗍𝖾 𝖺𝗇 𝖺𝖼𝖼𝗈𝗎𝗇𝗍."
            )
            return
        
        user = users.find_one({"uid": session["uid"]})
        pokemon_list = user.get("pokemon", [])
        
        if not pokemon_list:
            await event.respond(
                f"ㅤ─━━━━━━━━━━─\n"
                f"ㅤ  < 𝖬𝖸 𝖯𝖮𝖪É𝖬𝖮𝖭 >\n"
                f"ㅤ                 ─━━━━━━━━━━─\n\n"
                f"📭 𝖸𝗈𝗎 𝗁𝖺𝗏𝖾𝗇'𝗍 𝖼𝖺𝗎𝗀𝗁𝗍 𝖺𝗇𝗒 𝖯𝗈𝗄é𝗆𝗈𝗇 𝗒𝖾𝗍!\n\n"
                f"𝖴𝗌𝖾 /hunt 𝗍𝗈 𝗌𝗍𝖺𝗋𝗍 𝖼𝖺𝗍𝖼𝗁𝗂𝗇𝗀!"
            )
            return
        
        # Build Pokémon list
        pokemon_text = f"ㅤ─━━━━━━━━━━─\n"
        pokemon_text += f"ㅤ  < 𝖬𝖸 𝖯𝖮𝖪É𝖬𝖮𝖭 >\n"
        pokemon_text += f"ㅤ                 ─━━━━━━━━━━─\n\n"
        pokemon_text += f"📦 𝖳𝗈𝗍𝖺𝗅: {len(pokemon_list)} 𝖯𝗈𝗄é𝗆𝗈𝗇\n\n"
        pokemon_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        
        for i, poke_id in enumerate(pokemon_list[:20], 1):
            poke_data = user.get("pokemon_data", {}).get(poke_id)
            if poke_data:
                iv_total = sum(poke_data["ivs"].values())
                iv_percent = round((iv_total / 186) * 100, 1)
                ev_total = sum(poke_data["evs"].values())
                
                pokemon_text += f"**{i}. {poke_data['species']}** (𝖫𝗏𝗅.{poke_data['level']})\n"
                pokemon_text += f"   • 𝖭𝖺𝗍𝗎𝗋𝖾: {poke_data['nature']}\n"
                pokemon_text += f"   • 𝖨𝖵: {iv_percent}%\n"
                pokemon_text += f"   • 𝖤𝖵𝗌: {ev_total}/510\n\n"
        
        if len(pokemon_list) > 20:
            pokemon_text += f"\n... 𝖺𝗇𝖽 {len(pokemon_list) - 20} 𝗆𝗈𝗋𝖾!\n"
        
        await event.respond(pokemon_text)

    @bot.on(events.NewMessage(pattern="/team"))
    async def team_handler(event):
        user_id = event.sender_id
        
        if event.is_group:
            return
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.respond(
                "「 🔒 𝖫𝖮𝖦𝖨𝖭 𝖱𝖤𝖰𝖴𝖨𝖱𝖤𝖣 」\n\n"
                "⚠️ 𝖸𝗈𝗎 𝗇𝖾𝖾𝖽 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝖿𝗂𝗋𝗌𝗍!\n\n"
                "𝖯𝗅𝖾𝖺𝗌𝖾 𝗎𝗌𝖾 /start 𝗍𝗈 𝗅𝗈𝗀𝗂𝗇 𝗈𝗋 𝖼𝗋𝖾𝖺𝗍𝖾 𝖺𝗇 𝖺𝖼𝖼𝗈𝗎𝗇𝗍."
            )
            return
        
        user = users.find_one({"uid": session["uid"]})
        teams = user.get("teams", {})
        active_team = user.get("active_team", "team1")
        
        # Initialize teams if not exists
        if not teams:
            teams = {
                "team1": {"name": "𝖳𝖾𝖺𝗆 1", "pokemon": [], "is_main": True},
                "team2": {"name": "𝖳𝖾𝖺𝗆 2", "pokemon": [], "is_main": False},
                "team3": {"name": "𝖳𝖾𝖺𝗆 3", "pokemon": [], "is_main": False}
            }
            users.update_one({"uid": session["uid"]}, {"$set": {"teams": teams, "active_team": "team1"}})
        
        # Display current team
        current_team = teams.get(active_team, {"name": "𝖳𝖾𝖺𝗆 1", "pokemon": []})
        team_pokemon = current_team.get("pokemon", [])
        is_main = current_team.get("is_main", False)
        
        team_text = f"ㅤ─━━━━━━━━━━─\n"
        team_text += f"ㅤ  < {current_team['name'].upper()} >\n"
        team_text += f"ㅤ                 ─━━━━━━━━━━─\n\n"
        
        if is_main:
            team_text += f"⭐ **𝖬𝖺𝗂𝗇 𝖳𝖾𝖺𝗆**\n\n"
        
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        
        if not team_pokemon:
            team_text += f"📭 𝖳𝗁𝗂𝗌 𝗍𝖾𝖺𝗆 𝗂𝗌 𝖾𝗆𝗉𝗍𝗒!\n\n"
        else:
            for i, poke_id in enumerate(team_pokemon, 1):
                poke_data = user.get("pokemon_data", {}).get(poke_id)
                if poke_data:
                    team_text += f"**{i}. {poke_data['species']}** (𝖫𝗏𝗅.{poke_data['level']})\n"
                    team_text += f"   • 𝖭𝖺𝗍𝗎𝗋𝖾: {poke_data['nature']}\n\n"
        
        # Add slots remaining
        slots_used = len(team_pokemon)
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        team_text += f"📊 𝖲𝗅𝗈𝗍𝗌: {slots_used}/5\n"
        
        buttons = [
            [Button.inline("➕ 𝖠𝖽𝖽 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:add")],
            [Button.inline("➖ 𝖱𝖾𝗆𝗈𝗏𝖾 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:remove")],
            [Button.inline("🔄 𝖢𝗁𝖺𝗇𝗀𝖾 𝖳𝖾𝖺𝗆", b"team:change")],
            [Button.inline("⭐ 𝖲𝖾𝗍 𝖺𝗌 𝖬𝖺𝗂𝗇", b"team:set_main")]
        ]
        
        await event.respond(team_text, buttons=buttons)
    
    @bot.on(events.CallbackQuery(pattern=b"team:add"))
    async def team_add_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        active_team = user.get("active_team", "team1")
        teams = user.get("teams", {})
        current_team = teams.get(active_team, {"pokemon": []})
        team_pokemon = current_team.get("pokemon", [])
        
        if len(team_pokemon) >= 5:
            await event.answer("❌ 𝖳𝖾𝖺𝗆 𝗂𝗌 𝖿𝗎𝗅𝗅! (𝖬𝖺𝗑 5 𝖯𝗈𝗄é𝗆𝗈𝗇)", alert=True)
            return
        
        # Get available Pokémon (not in current team)
        all_pokemon = user.get("pokemon", [])
        available = [p for p in all_pokemon if p not in team_pokemon]
        
        if not available:
            await event.answer("❌ 𝖭𝗈 𝖺𝗏𝖺𝗂𝗅𝖺𝖻𝗅𝖾 𝖯𝗈𝗄é𝗆𝗈𝗇!", alert=True)
            return
        
        # Show available Pokémon
        buttons = []
        for i, poke_id in enumerate(available[:10]):
            poke_data = user.get("pokemon_data", {}).get(poke_id)
            if poke_data:
                buttons.append([Button.inline(
                    f"➕ {poke_data['species']} (𝖫𝗏𝗅.{poke_data['level']})",
                    f"team:add_confirm:{poke_id}".encode()
                )])
        
        buttons.append([Button.inline("🔙 𝖡𝖺𝖼𝗄", b"team:back")])
        
        await event.edit(
            f"ㅤ─━━━━━━━━━━─\n"
            f"ㅤ  < 𝖠𝖣𝖣 𝖯𝖮𝖪É𝖬𝖮𝖭 >\n"
            f"ㅤ                 ─━━━━━━━━━━─\n\n"
            f"𝖲𝖾𝗅𝖾𝖼𝗍 𝖺 𝖯𝗈𝗄é𝗆𝗈𝗇 𝗍𝗈 𝖺𝖽𝖽:",
            buttons=buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"team:add_confirm:(.*)"))
    async def team_add_confirm_handler(event):
        user_id = event.sender_id
        poke_id = event.pattern_match.group(1).decode()
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        active_team = user.get("active_team", "team1")
        
        # Add Pokémon to team
        users.update_one(
            {"uid": session["uid"]},
            {"$push": {f"teams.{active_team}.pokemon": poke_id}}
        )
        
        poke_data = user.get("pokemon_data", {}).get(poke_id)
        pokemon_name = poke_data.get("species", "𝖯𝗈𝗄é𝗆𝗈𝗇") if poke_data else "𝖯𝗈𝗄é𝗆𝗈𝗇"
        
        await event.answer(f"✅ {pokemon_name} 𝖺𝖽𝖽𝖾𝖽 𝗍𝗈 𝗍𝖾𝖺𝗆!", alert=True)
        
        # Refresh team view - simulate /team command
        user = users.find_one({"uid": session["uid"]})
        teams = user.get("teams", {})
        current_team = teams.get(active_team, {"name": "𝖳𝖾𝖺𝗆 1", "pokemon": []})
        team_pokemon = current_team.get("pokemon", [])
        is_main = current_team.get("is_main", False)
        
        team_text = f"ㅤ─━━━━━━━━━━─\n"
        team_text += f"ㅤ  < {current_team['name'].upper()} >\n"
        team_text += f"ㅤ                 ─━━━━━━━━━━─\n\n"
        
        if is_main:
            team_text += f"⭐ **𝖬𝖺𝗂𝗇 𝖳𝖾𝖺𝗆**\n\n"
        
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        
        if not team_pokemon:
            team_text += f"📭 𝖳𝗁𝗂𝗌 𝗍𝖾𝖺𝗆 𝗂𝗌 𝖾𝗆𝗉𝗍𝗒!\n\n"
        else:
            for i, poke_id in enumerate(team_pokemon, 1):
                poke_data = user.get("pokemon_data", {}).get(poke_id)
                if poke_data:
                    team_text += f"**{i}. {poke_data['species']}** (𝖫𝗏𝗅.{poke_data['level']})\n"
                    team_text += f"   • 𝖭𝖺𝗍𝗎𝗋𝖾: {poke_data['nature']}\n\n"
        
        slots_used = len(team_pokemon)
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        team_text += f"📊 𝖲𝗅𝗈𝗍𝗌: {slots_used}/5\n"
        
        buttons = [
            [Button.inline("➕ 𝖠𝖽𝖽 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:add")],
            [Button.inline("➖ 𝖱𝖾𝗆𝗈𝗏𝖾 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:remove")],
            [Button.inline("🔄 𝖢𝗁𝖺𝗇𝗀𝖾 𝖳𝖾𝖺𝗆", b"team:change")],
            [Button.inline("⭐ 𝖲𝖾𝗍 𝖺𝗌 𝖬𝖺𝗂𝗇", b"team:set_main")]
        ]
        
        await event.edit(team_text, buttons=buttons)
    
    @bot.on(events.CallbackQuery(pattern=b"team:remove"))
    async def team_remove_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        active_team = user.get("active_team", "team1")
        teams = user.get("teams", {})
        current_team = teams.get(active_team, {"pokemon": []})
        team_pokemon = current_team.get("pokemon", [])
        
        if not team_pokemon:
            await event.answer("❌ 𝖳𝖾𝖺𝗆 𝗂𝗌 𝖾𝗆𝗉𝗍𝗒!", alert=True)
            return
        
        # Show team Pokémon
        buttons = []
        for i, poke_id in enumerate(team_pokemon):
            poke_data = user.get("pokemon_data", {}).get(poke_id)
            if poke_data:
                buttons.append([Button.inline(
                    f"➖ {poke_data['species']} (𝖫𝗏𝗅.{poke_data['level']})",
                    f"team:remove_confirm:{poke_id}".encode()
                )])
        
        buttons.append([Button.inline("🔙 𝖡𝖺𝖼𝗄", b"team:back")])
        
        await event.edit(
            f"ㅤ─━━━━━━━━━━─\n"
            f"ㅤ  < 𝖱𝖤𝖬𝖮𝖵𝖤 𝖯𝖮𝖪É𝖬𝖮𝖭 >\n"
            f"ㅤ                 ─━━━━━━━━━━─\n\n"
            f"𝖲𝖾𝗅𝖾𝖼𝗍 𝖺 𝖯𝗈𝗄é𝗆𝗈𝗇 𝗍𝗈 𝗋𝖾𝗆𝗈𝗏𝖾:",
            buttons=buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"team:remove_confirm:(.*)"))
    async def team_remove_confirm_handler(event):
        user_id = event.sender_id
        poke_id = event.pattern_match.group(1).decode()
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        active_team = user.get("active_team", "team1")
        
        # Remove Pokémon from team
        users.update_one(
            {"uid": session["uid"]},
            {"$pull": {f"teams.{active_team}.pokemon": poke_id}}
        )
        
        poke_data = user.get("pokemon_data", {}).get(poke_id)
        pokemon_name = poke_data.get("species", "𝖯𝗈𝗄é𝗆𝗈𝗇") if poke_data else "𝖯𝗈𝗄é𝗆𝗈𝗇"
        
        await event.answer(f"✅ {pokemon_name} 𝗋𝖾𝗆𝗈𝗏𝖾𝖽 𝖿𝗋𝗈𝗆 𝗍𝖾𝖺𝗆!", alert=True)
        
        # Refresh team view
        user = users.find_one({"uid": session["uid"]})
        teams = user.get("teams", {})
        current_team = teams.get(active_team, {"name": "𝖳𝖾𝖺𝗆 1", "pokemon": []})
        team_pokemon = current_team.get("pokemon", [])
        is_main = current_team.get("is_main", False)
        
        team_text = f"ㅤ─━━━━━━━━━━─\n"
        team_text += f"ㅤ  < {current_team['name'].upper()} >\n"
        team_text += f"ㅤ                 ─━━━━━━━━━━─\n\n"
        
        if is_main:
            team_text += f"⭐ **𝖬𝖺𝗂𝗇 𝖳𝖾𝖺𝗆**\n\n"
        
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        
        if not team_pokemon:
            team_text += f"📭 𝖳𝗁𝗂𝗌 𝗍𝖾𝖺𝗆 𝗂𝗌 𝖾𝗆𝗉𝗍𝗒!\n\n"
        else:
            for i, poke_id in enumerate(team_pokemon, 1):
                poke_data = user.get("pokemon_data", {}).get(poke_id)
                if poke_data:
                    team_text += f"**{i}. {poke_data['species']}** (𝖫𝗏𝗅.{poke_data['level']})\n"
                    team_text += f"   • 𝖭𝖺𝗍𝗎𝗋𝖾: {poke_data['nature']}\n\n"
        
        slots_used = len(team_pokemon)
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        team_text += f"📊 𝖲𝗅𝗈𝗍𝗌: {slots_used}/5\n"
        
        buttons = [
            [Button.inline("➕ 𝖠𝖽𝖽 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:add")],
            [Button.inline("➖ 𝖱𝖾𝗆𝗈𝗏𝖾 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:remove")],
            [Button.inline("🔄 𝖢𝗁𝖺𝗇𝗀𝖾 𝖳𝖾𝖺𝗆", b"team:change")],
            [Button.inline("⭐ 𝖲𝖾𝗍 𝖺𝗌 𝖬𝖺𝗂𝗇", b"team:set_main")]
        ]
        
        await event.edit(team_text, buttons=buttons)
    
    @bot.on(events.CallbackQuery(pattern=b"team:change"))
    async def team_change_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        teams = user.get("teams", {})
        
        buttons = []
        for team_id, team_data in teams.items():
            team_name = team_data.get("name", team_id)
            team_size = len(team_data.get("pokemon", []))
            is_main = "⭐" if team_data.get("is_main", False) else ""
            
            buttons.append([Button.inline(
                f"{is_main} {team_name} ({team_size}/5)",
                f"team:switch_to:{team_id}".encode()
            )])
        
        buttons.append([Button.inline("🔙 𝖡𝖺𝖼𝗄", b"team:back")])
        
        await event.edit(
            f"ㅤ─━━━━━━━━━━─\n"
            f"ㅤ  < 𝖢𝖧𝖠𝖭𝖦𝖤 𝖳𝖤𝖠𝖬 >\n"
            f"ㅤ                 ─━━━━━━━━━━─\n\n"
            f"𝖲𝖾𝗅𝖾𝖼𝗍 𝖺 𝗍𝖾𝖺𝗆:",
            buttons=buttons
        )
    
    @bot.on(events.CallbackQuery(pattern=b"team:switch_to:(.*)"))
    async def team_switch_to_handler(event):
        user_id = event.sender_id
        team_id = event.pattern_match.group(1).decode()
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        # Switch to selected team
        users.update_one(
            {"uid": session["uid"]},
            {"$set": {"active_team": team_id}}
        )
        
        await event.answer(f"✅ 𝖲𝗐𝗂𝗍𝖼𝗁𝖾𝖽 𝗍𝗈 {team_id}!", alert=True)
        
        # Refresh team view
        user = users.find_one({"uid": session["uid"]})
        teams = user.get("teams", {})
        current_team = teams.get(team_id, {"name": "𝖳𝖾𝖺𝗆 1", "pokemon": []})
        team_pokemon = current_team.get("pokemon", [])
        is_main = current_team.get("is_main", False)
        
        team_text = f"ㅤ─━━━━━━━━━━─\n"
        team_text += f"ㅤ  < {current_team['name'].upper()} >\n"
        team_text += f"ㅤ                 ─━━━━━━━━━━─\n\n"
        
        if is_main:
            team_text += f"⭐ **𝖬𝖺𝗂𝗇 𝖳𝖾𝖺𝗆**\n\n"
        
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        
        if not team_pokemon:
            team_text += f"📭 𝖳𝗁𝗂𝗌 𝗍𝖾𝖺𝗆 𝗂𝗌 𝖾𝗆𝗉𝗍𝗒!\n\n"
        else:
            for i, poke_id in enumerate(team_pokemon, 1):
                poke_data = user.get("pokemon_data", {}).get(poke_id)
                if poke_data:
                    team_text += f"**{i}. {poke_data['species']}** (𝖫𝗏𝗅.{poke_data['level']})\n"
                    team_text += f"   • 𝖭𝖺𝗍𝗎𝗋𝖾: {poke_data['nature']}\n\n"
        
        slots_used = len(team_pokemon)
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        team_text += f"📊 𝖲𝗅𝗈𝗍𝗌: {slots_used}/5\n"
        
        buttons = [
            [Button.inline("➕ 𝖠𝖽𝖽 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:add")],
            [Button.inline("➖ 𝖱𝖾𝗆𝗈𝗏𝖾 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:remove")],
            [Button.inline("🔄 𝖢𝗁𝖺𝗇𝗀𝖾 𝖳𝖾𝖺𝗆", b"team:change")],
            [Button.inline("⭐ 𝖲𝖾𝗍 𝖺𝗌 𝖬𝖺𝗂𝗇", b"team:set_main")]
        ]
        
        await event.edit(team_text, buttons=buttons)
    
    @bot.on(events.CallbackQuery(pattern=b"team:set_main"))
    async def team_set_main_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        active_team = user.get("active_team", "team1")
        
        # Unset all main flags
        teams = user.get("teams", {})
        for team_id in teams.keys():
            users.update_one(
                {"uid": session["uid"]},
                {"$set": {f"teams.{team_id}.is_main": False}}
            )
        
        # Set current team as main
        users.update_one(
            {"uid": session["uid"]},
            {"$set": {f"teams.{active_team}.is_main": True}}
        )
        
        await event.answer(f"⭐ 𝖲𝖾𝗍 𝖺𝗌 𝗆𝖺𝗂𝗇 𝗍𝖾𝖺𝗆!", alert=True)
        
        # Refresh team view
        user = users.find_one({"uid": session["uid"]})
        teams = user.get("teams", {})
        current_team = teams.get(active_team, {"name": "𝖳𝖾𝖺𝗆 1", "pokemon": []})
        team_pokemon = current_team.get("pokemon", [])
        is_main = current_team.get("is_main", False)
        
        team_text = f"ㅤ─━━━━━━━━━━─\n"
        team_text += f"ㅤ  < {current_team['name'].upper()} >\n"
        team_text += f"ㅤ                 ─━━━━━━━━━━─\n\n"
        
        if is_main:
            team_text += f"⭐ **𝖬𝖺𝗂𝗇 𝖳𝖾𝖺𝗆**\n\n"
        
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        
        if not team_pokemon:
            team_text += f"📭 𝖳𝗁𝗂𝗌 𝗍𝖾𝖺𝗆 𝗂𝗌 𝖾𝗆𝗉𝗍𝗒!\n\n"
        else:
            for i, poke_id in enumerate(team_pokemon, 1):
                poke_data = user.get("pokemon_data", {}).get(poke_id)
                if poke_data:
                    team_text += f"**{i}. {poke_data['species']}** (𝖫𝗏𝗅.{poke_data['level']})\n"
                    team_text += f"   • 𝖭𝖺𝗍𝗎𝗋𝖾: {poke_data['nature']}\n\n"
        
        slots_used = len(team_pokemon)
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        team_text += f"📊 𝖲𝗅𝗈𝗍𝗌: {slots_used}/5\n"
        
        buttons = [
            [Button.inline("➕ 𝖠𝖽𝖽 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:add")],
            [Button.inline("➖ 𝖱𝖾𝗆𝗈𝗏𝖾 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:remove")],
            [Button.inline("🔄 𝖢𝗁𝖺𝗇𝗀𝖾 𝖳𝖾𝖺𝗆", b"team:change")],
            [Button.inline("⭐ 𝖲𝖾𝗍 𝖺𝗌 𝖬𝖺𝗂𝗇", b"team:set_main")]
        ]
        
        await event.edit(team_text, buttons=buttons)
    
    @bot.on(events.CallbackQuery(pattern=b"team:back"))
    async def team_back_handler(event):
        user_id = event.sender_id
        
        session = sessions.find_one({"telegram_id": user_id})
        if not session:
            await event.answer("🔒 𝖲𝖾𝗌𝗌𝗂𝗈𝗇 𝖾𝗑𝗉𝗂𝗋𝖾𝖽.", alert=True)
            return
        
        user = users.find_one({"uid": session["uid"]})
        teams = user.get("teams", {})
        active_team = user.get("active_team", "team1")
        
        # Display current team
        current_team = teams.get(active_team, {"name": "𝖳𝖾𝖺𝗆 1", "pokemon": []})
        team_pokemon = current_team.get("pokemon", [])
        is_main = current_team.get("is_main", False)
        
        team_text = f"ㅤ─━━━━━━━━━━─\n"
        team_text += f"ㅤ  < {current_team['name'].upper()} >\n"
        team_text += f"ㅤ                 ─━━━━━━━━━━─\n\n"
        
        if is_main:
            team_text += f"⭐ **𝖬𝖺𝗂𝗇 𝖳𝖾𝖺𝗆**\n\n"
        
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        
        if not team_pokemon:
            team_text += f"📭 𝖳𝗁𝗂𝗌 𝗍𝖾𝖺𝗆 𝗂𝗌 𝖾𝗆𝗉𝗍𝗒!\n\n"
        else:
            for i, poke_id in enumerate(team_pokemon, 1):
                poke_data = user.get("pokemon_data", {}).get(poke_id)
                if poke_data:
                    team_text += f"**{i}. {poke_data['species']}** (𝖫𝗏𝗅.{poke_data['level']})\n"
                    team_text += f"   • 𝖭𝖺𝗍𝗎𝗋𝖾: {poke_data['nature']}\n\n"
        
        slots_used = len(team_pokemon)
        team_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        team_text += f"📊 𝖲𝗅𝗈𝗍𝗌: {slots_used}/5\n"
        
        buttons = [
            [Button.inline("➕ 𝖠𝖽𝖽 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:add")],
            [Button.inline("➖ 𝖱𝖾𝗆𝗈𝗏𝖾 𝖯𝗈𝗄é𝗆𝗈𝗇", b"team:remove")],
            [Button.inline("🔄 𝖢𝗁𝖺𝗇𝗀𝖾 𝖳𝖾𝖺𝗆", b"team:change")],
            [Button.inline("⭐ 𝖲𝖾𝗍 𝖺𝗌 𝖬𝖺𝗂𝗇", b"team:set_main")]
        ]
        
        await event.edit(team_text, buttons=buttons)