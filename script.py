import random
import asyncio
from mcrcon import MCRcon, MCRconException
from TikTokLive import TikTokLiveClient
from TikTokLive.events import GiftEvent, FollowEvent

# ======================
# CONFIG
# ======================
TIKTOK_USER = "xhenminecraft"
TARGET_PLAYER = "xhenminecraft"

RCON_HOST = "127.0.0.1"
RCON_PORT = 25575
RCON_PASSWORD = ""

# ======================
# GLOBALS
# ======================
rcon = None
event_queue = asyncio.Queue()
shutdown_event = asyncio.Event()

# ======================
# HELPER FUNCTIONS
# ======================
def get_username(event):
    """
    Extrae el nombre de usuario del evento de manera robusta.
    """
    try:
        # Intento 1: nickname
        if hasattr(event, 'user') and hasattr(event.user, 'nickname'):
            return event.user.nickname
        # Intento 2: nick_name
        elif hasattr(event, 'user') and hasattr(event.user, 'nick_name'):
            return event.user.nick_name
        # Intento 3: unique_id
        elif hasattr(event, 'user') and hasattr(event.user, 'unique_id'):
            return event.user.unique_id
        # Intento 4: uniqueId
        elif hasattr(event, 'user') and hasattr(event.user, 'uniqueId'):
            return event.user.uniqueId
        # Intento 5: desde display_id
        elif hasattr(event, 'user') and hasattr(event.user, 'display_id'):
            return event.user.display_id
        else:
            return "Usuario_Desconocido"
    except Exception as e:
        print(f"[WARN] Error obteniendo username: {e}")
        return "Usuario_Desconocido"

# ======================
# RCON
# ======================
def init_rcon():
    global rcon
    try:
        rcon = MCRcon(RCON_HOST, RCON_PASSWORD, port=RCON_PORT)
        rcon.connect()
        print("[✓] RCON conectado")
    except Exception as e:
        print(f"[RCON ERROR] {e}")

def send_rcon(cmd: str):
    try:
        if rcon:
            rcon.command(cmd)
    except MCRconException as e:
        print(f"[RCON CMD ERROR] {e}")

# ======================
# SPAWN MOBS
# ======================
def spawn_mob(mob_type: str, count: int, username: str = ""):
    """
    Spawns mobs in the game with a clean custom name for each mob.
    """
    for _ in range(count):
        if username:
            safe_name = username.replace('"', '\\"')
            cmd = f'execute at {TARGET_PLAYER} run summon {mob_type} ~ ~ ~ {{CustomName:{{"text":"{safe_name}: "}},"CustomNameVisible":1}}'
        else:
            cmd = f"execute at {TARGET_PLAYER} run summon {mob_type}"
        send_rcon(cmd)
    print(f"[+] Spawned {count}x {mob_type}" + (f" (by {username})" if username else ""))

def spawn_wither_skeleton_with_sword(count: int, username: str = ""):
    """
    Spawns wither skeletons with stone sword - GUARANTEED equipment from spawn.
    ✅ Solución limpia que funciona SIEMPRE
    """
    for _ in range(count):
        if username:
            safe_name = username.replace('"', '\\"')
            # ✅ MÉTODO CORRECTO: Incluir HandItems DIRECTAMENTE en el summon
            cmd = f'execute at {TARGET_PLAYER} run summon wither_skeleton ~ ~ ~ {{HandItems:[{{id:"minecraft:stone_sword",Count:1b}},{{}}],HandDropChances:[0.0f,0.0f],CustomName:{{"text":"{safe_name}: "}},"CustomNameVisible":1}}'
        else:
            # Sin nombre personalizado pero CON espada garantizada
            cmd = f'execute at {TARGET_PLAYER} run summon wither_skeleton ~ ~ ~ {{HandItems:[{{id:"minecraft:stone_sword",Count:1b}},{{}}],HandDropChances:[0.0f,0.0f]}}'
        send_rcon(cmd)
    print(f"[+] Spawned {count}x wither skeleton with sword" + (f" (by {username})" if username else ""))

def spawn_charged_creeper(count: int, username: str = ""):
    """
    Spawns charged creepers (lightning creepers) with custom name.
    """
    for _ in range(count):
        if username:
            safe_name = username.replace('"', '\\"')
            cmd = f'execute at {TARGET_PLAYER} run summon creeper ~ ~ ~ {{powered:1b,CustomName:{{"text":"{safe_name}: "}},"CustomNameVisible":1}}'
        else:
            cmd = f'execute at {TARGET_PLAYER} run summon creeper ~ ~ ~ {{powered:1b}}'
        send_rcon(cmd)
    print(f"[+] Spawned {count}x charged creeper" + (f" (by {username})" if username else ""))

def spawn_tamed_parrot(username: str):
    """
    Spawns a tamed parrot with the player as owner and custom name.
    """
    safe_name = username.replace('"', '\\"')
    # Variante aleatoria de loro (0-4: rojo, azul, verde, cyan, gris)
    variant = random.randint(0, 4)
    cmd = f'execute at {TARGET_PLAYER} run summon parrot ~ ~ ~ {{Owner:"{TARGET_PLAYER}",Tame:1b,Variant:{variant},CustomName:{{"text":"{safe_name}: "}},"CustomNameVisible":1}}'
    send_rcon(cmd)
    print(f"[+] Spawned tamed parrot (variant {variant}) (by {username})")

def spawn_tamed_wolves(count: int, username: str):
    """
    Spawns multiple tamed wolves with the player as owner and custom name.
    """
    safe_name = username.replace('"', '\\"')
    for _ in range(count):
        cmd = f'execute at {TARGET_PLAYER} run summon wolf ~ ~ ~ {{Owner:"{TARGET_PLAYER}",Tame:1b,CustomName:{{"text":"{safe_name}: "}},"CustomNameVisible":1}}'
        send_rcon(cmd)
    print(f"[+] Spawned {count}x tamed wolves (by {username})")

def give_item(item: str, count: int = 1):
    """
    Gives an item to the target player.
    """
    cmd = f"give {TARGET_PLAYER} {item} {count}"
    send_rcon(cmd)
    print(f"[+] Gave {count}x {item} to {TARGET_PLAYER}")

def give_ender_pearls():
    """
    Gives 16 ender pearls to the target player.
    """
    give_item("ender_pearl", 16)

def give_golden_apples(combo: int):
    """
    Gives 2 golden apples per combo to the target player.
    """
    give_item("golden_apple", 2 * combo)

def clear_armor_and_tools():
    """
    Clears only armor and tools from the player's inventory, keeping everything else.
    """
    # Lista de todos los tipos de armadura
    armor_items = [
        "leather_helmet", "leather_chestplate", "leather_leggings", "leather_boots",
        "chainmail_helmet", "chainmail_chestplate", "chainmail_leggings", "chainmail_boots",
        "iron_helmet", "iron_chestplate", "iron_leggings", "iron_boots",
        "golden_helmet", "golden_chestplate", "golden_leggings", "golden_boots",
        "diamond_helmet", "diamond_chestplate", "diamond_leggings", "diamond_boots",
        "netherite_helmet", "netherite_chestplate", "netherite_leggings", "netherite_boots"
    ]
    
    # Lista de todas las herramientas y armas
    tool_items = [
        "wooden_sword", "wooden_pickaxe", "wooden_axe", "wooden_shovel", "wooden_hoe",
        "stone_sword", "stone_pickaxe", "stone_axe", "stone_shovel", "stone_hoe",
        "iron_sword", "iron_pickaxe", "iron_axe", "iron_shovel", "iron_hoe",
        "golden_sword", "golden_pickaxe", "golden_axe", "golden_shovel", "golden_hoe",
        "diamond_sword", "diamond_pickaxe", "diamond_axe", "diamond_shovel", "diamond_hoe",
        "netherite_sword", "netherite_pickaxe", "netherite_axe", "netherite_shovel", "netherite_hoe",
        "shield", "bow", "crossbow", "trident"
    ]
    
    # Limpiar armadura
    for armor in armor_items:
        send_rcon(f"clear {TARGET_PLAYER} {armor}")
    
    # Limpiar herramientas
    for tool in tool_items:
        send_rcon(f"clear {TARGET_PLAYER} {tool}")
    
    print(f"[+] Armadura y herramientas eliminadas (otros items conservados)")

def give_random_kit():
    """
    Gives a random complete kit (armor + tools + weapon) of the same material.
    Only clears previous armor and tools, keeps other items.
    """
    # Materiales disponibles
    materials = [
        {
            "name": "Leather",
            "armor": ["leather_helmet", "leather_chestplate", "leather_leggings", "leather_boots"],
            "sword": "wooden_sword",
            "pickaxe": "wooden_pickaxe",
            "axe": "wooden_axe",
            "shovel": "wooden_shovel"
        },
        {
            "name": "Chainmail",
            "armor": ["chainmail_helmet", "chainmail_chestplate", "chainmail_leggings", "chainmail_boots"],
            "sword": "stone_sword",
            "pickaxe": "stone_pickaxe",
            "axe": "stone_axe",
            "shovel": "stone_shovel"
        },
        {
            "name": "Iron",
            "armor": ["iron_helmet", "iron_chestplate", "iron_leggings", "iron_boots"],
            "sword": "iron_sword",
            "pickaxe": "iron_pickaxe",
            "axe": "iron_axe",
            "shovel": "iron_shovel"
        },
        {
            "name": "Gold",
            "armor": ["golden_helmet", "golden_chestplate", "golden_leggings", "golden_boots"],
            "sword": "golden_sword",
            "pickaxe": "golden_pickaxe",
            "axe": "golden_axe",
            "shovel": "golden_shovel"
        },
        {
            "name": "Diamond",
            "armor": ["diamond_helmet", "diamond_chestplate", "diamond_leggings", "diamond_boots"],
            "sword": "diamond_sword",
            "pickaxe": "diamond_pickaxe",
            "axe": "diamond_axe",
            "shovel": "diamond_shovel"
        },
        {
            "name": "Netherite",
            "armor": ["netherite_helmet", "netherite_chestplate", "netherite_leggings", "netherite_boots"],
            "sword": "netherite_sword",
            "pickaxe": "netherite_pickaxe",
            "axe": "netherite_axe",
            "shovel": "netherite_shovel"
        }
    ]
    
    # Seleccionar un material aleatorio
    kit = random.choice(materials)
    
    print(f"\n🎁 Kit aleatorio seleccionado: {kit['name']}")
    
    # Limpiar SOLO armadura y herramientas anteriores
    clear_armor_and_tools()
    
    # Dar armadura nueva
    for armor_piece in kit["armor"]:
        give_item(armor_piece, 1)
    
    # Dar herramientas y arma nueva
    give_item(kit["sword"], 1)
    give_item(kit["pickaxe"], 1)
    give_item(kit["axe"], 1)
    give_item(kit["shovel"], 1)
    
    # Dar escudo adicional
    give_item("shield", 1)
    
    print(f"✅ Kit completo de {kit['name']} entregado!")

def spawn_tnt(count: int, username: str = ""):
    """
    Spawns primed TNT at the player's location with faster explosion.
    Fuse:1 = muy rápido
    """
    for _ in range(count):
        cmd = f"execute at {TARGET_PLAYER} run summon tnt ~ ~ ~ {{Fuse:1}}"
        send_rcon(cmd)
    print(f"[+] Spawned {count}x TNT (fast fuse)" + (f" (by {username})" if username else ""))

def spawn_snowman(count: int, username: str = ""):
    """
    Spawns a snow golem (snowman) with a custom name.
    """
    for _ in range(count):
        if username:
            safe_name = username.replace('"', '\\"')
            cmd = f'execute at {TARGET_PLAYER} run summon snow_golem ~ ~ ~ {{CustomName:{{"text":"{safe_name}: "}},"CustomNameVisible":1}}'
        else:
            cmd = f"execute at {TARGET_PLAYER} run summon snow_golem"
        send_rcon(cmd)
    print(f"[+] Spawned {count}x snowman" + (f" (by {username})" if username else ""))

def spawn_iron_golem(count: int, username: str = ""):
    """
    Spawns an iron golem with a custom name.
    """
    for _ in range(count):
        if username:
            safe_name = username.replace('"', '\\"')
            cmd = f'execute at {TARGET_PLAYER} run summon iron_golem ~ ~ ~ {{CustomName:{{"text":"{safe_name}: "}},"CustomNameVisible":1}}'
        else:
            cmd = f"execute at {TARGET_PLAYER} run summon iron_golem"
        send_rcon(cmd)
    print(f"[+] Spawned {count}x iron golem" + (f" (by {username})" if username else ""))

# ======================
# WORKER
# ======================
async def rcon_worker():
    print("⚙️ RCON worker activo")
    while not shutdown_event.is_set():
        event = await event_queue.get()
        try:
            event_type = event["type"]
            combo = event.get("combo", 1)
            username = event.get("username", "")

            if event_type == "rose":
                spawn_mob("zombie", combo, username)
            elif event_type == "doughnut":
                spawn_mob("cave_spider", 50 * combo, username)
            elif event_type == "hat_and_mustache":
                spawn_wither_skeleton_with_sword(100 * combo, username)
            elif event_type == "money_gun":
                spawn_charged_creeper(500 * combo, username)
            elif event_type == "galaxy":
                spawn_mob("witch", 1000 * combo, username)
            elif event_type == "heart_me":
                give_ender_pearls()
            elif event_type == "follow":
                give_item("totem_of_undying", 1)
            elif event_type == "gg":
                spawn_tnt(combo, username)
            elif event_type == "finger_heart":
                spawn_charged_creeper(2 * combo, username)
            elif event_type == "tiktok":
                give_golden_apples(combo)
            elif event_type == "rosa":
                spawn_tamed_wolves(12 * combo, username)
            elif event_type == "perfume":
                give_random_kit()
        finally:
            event_queue.task_done()

# ======================
# TIKTOK
# ======================
client = TikTokLiveClient(unique_id=TIKTOK_USER)

@client.on(GiftEvent)
async def on_gift(event: GiftEvent):
    try:
        gift_name = event.gift.name.lower()
        combo = event.repeat_count or 1
        username = get_username(event)

        print(f"[DEBUG] Nombre del regalo: '{gift_name}', Combo: {combo}, Finalizado: {event.repeat_end}")
        print(f"🎁 {username} envió {gift_name} x{combo} (end={event.repeat_end})")

        # Caso especial: Procesar sin esperar end=1 (regalos con animación)
        if "hat and mustache" in gift_name:
            await event_queue.put({"type": "hat_and_mustache", "combo": combo, "username": username})
            return

        if "money gun" in gift_name:
            await event_queue.put({"type": "money_gun", "combo": combo, "username": username})
            return

        if "galaxy" in gift_name:
            await event_queue.put({"type": "galaxy", "combo": combo, "username": username})
            return

        if "heart me" in gift_name:
            await event_queue.put({"type": "heart_me", "combo": combo, "username": username})
            return

        # Procesar normalmente cuando el combo termine (end=1)
        if event.repeat_end == 1:
            if "rose" in gift_name:
                await event_queue.put({"type": "rose", "combo": combo, "username": username})
            elif "doughnut" in gift_name:
                await event_queue.put({"type": "doughnut", "combo": combo, "username": username})
            elif "gg" in gift_name:
                await event_queue.put({"type": "gg", "combo": combo, "username": username})
            elif "finger heart" in gift_name:
                await event_queue.put({"type": "finger_heart", "combo": combo, "username": username})
            elif "tiktok" in gift_name:
                await event_queue.put({"type": "tiktok", "combo": combo, "username": username})
            elif "rosa" in gift_name:
                await event_queue.put({"type": "rosa", "combo": combo, "username": username})
            elif "perfume" in gift_name:
                await event_queue.put({"type": "perfume", "combo": combo, "username": username})
            else:
                print(f"🎁 Regalo sin acción: {gift_name}")
        else:
            print("   [IGNORADO] Regalo no procesado (combo incompleto)")

    except Exception as e:
        print(f"[GIFT ERROR] {e}")

@client.on(FollowEvent)
async def on_follow(event: FollowEvent):
    try:
        username = get_username(event)
        print(f"➕ Nuevo seguidor: {username}")
        await event_queue.put({"type": "follow", "username": username})
    except Exception as e:
        print(f"[FOLLOW ERROR] {e}")

# ======================
# MAIN
# ======================
async def main():
    init_rcon()
    asyncio.create_task(rcon_worker())

    print("🚀 Conectando a TikTok Live...")
    await client.start()

    print("🟢 Escuchando eventos (CTRL+C para salir)")
    await shutdown_event.wait()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⛔ Cerrando sistema...")
        shutdown_event.set()
    finally:
        if rcon:
            rcon.disconnect()
            print("[✓] RCON cerrado")