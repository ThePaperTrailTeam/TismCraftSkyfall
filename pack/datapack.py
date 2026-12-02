"""The Skyfall data pack: the block, the eras and the layers.

zip_bytes() returns the data pack as a .zip file. The build puts it in
config/paxi/datapacks/, and Paxi loads it in each world.

The world:
- The Overworld and the Nether are empty (void).
- The block is at BLOCK in the Overworld. When a player breaks it, it
  grows again on the next tick. The current era sets what it grows into.
- The scoreboard "sf" holds the state of the world: #era (1 to 9),
  #breaks (blocks broken), and the flags of the layers.
"""
import io
import json
import zipfile

import packbuild

NS = "skyfall"
PACK_FORMAT = 48  # Minecraft 1.21.1
X, Y, Z = BLOCK = (0, 100, 0)
SPAWN = f"{X} {Y + 1} {Z}"
TOP = f"{X + 0.5} {Y + 1} {Z + 0.5}"  # the top face of the block

# The Hollows open when the players break the block this number of times
# in era 1.
FIRST_BREAKS = 150

# The eras. Each era has:
# - blocks: (weight, block ID) for the block
# - mobs: mobs that come out of the block (3 % of the breaks)
# - loot: loot tables that the block drops (2 % of the breaks)
ERAS = [
    {"name": "Dawn",
     "blocks": [(20, "grass_block"), (15, "dirt"), (15, "oak_log"), (25, "stone"),
                (6, "coal_ore"), (4, "iron_ore"), (4, "copper_ore"), (5, "oak_leaves"),
                (3, "sand"), (3, "gravel"), (2, "birch_log"), (2, "pumpkin")],
     "mobs": ["chicken", "cow", "pig", "sheep"],
     "loot": ["chests/spawn_bonus_chest", "chests/village/village_plains_house"]},
    {"name": "Verdant",
     "blocks": [(10, "grass_block"), (8, "dirt"), (6, "oak_log"), (6, "birch_log"),
                (6, "spruce_log"), (6, "jungle_log"), (4, "jungle_leaves"), (5, "moss_block"),
                (15, "stone"), (6, "deepslate"), (6, "coal_ore"), (6, "iron_ore"),
                (5, "copper_ore"), (3, "gold_ore"), (2, "lapis_ore"), (2, "redstone_ore"),
                (2, "melon"), (2, "pumpkin"), (3, "clay")],
     "mobs": ["zombie", "skeleton", "spider", "creeper", "cow", "sheep"],
     "loot": ["chests/simple_dungeon", "chests/abandoned_mineshaft"]},
    {"name": "Tidal",
     "blocks": [(10, "sand"), (6, "sandstone"), (4, "prismarine"), (5, "gravel"),
                (5, "clay"), (10, "stone"), (5, "dirt"), (6, "oak_log"),
                (3, "dried_kelp_block"), (1, "wet_sponge"), (6, "iron_ore"), (4, "gold_ore"),
                (1, "diamond_ore"), (3, "sea_lantern"), (2, "mangrove_log")],
     "mobs": ["drowned", "zombie", "skeleton", "turtle"],
     "loot": ["chests/shipwreck_treasure", "chests/underwater_ruin_big",
              "chests/buried_treasure"]},
    {"name": "Windswept",
     "blocks": [(6, "snow_block"), (4, "ice"), (3, "packed_ice"), (6, "spruce_log"),
                (5, "calcite"), (10, "stone"), (3, "andesite"), (3, "diorite"),
                (3, "granite"), (2, "emerald_ore"), (6, "iron_ore"), (4, "gold_ore"),
                (1, "diamond_ore"), (3, "lapis_ore"), (3, "redstone_ore"), (3, "grass_block")],
     "mobs": ["stray", "rabbit", "goat", "wolf", "polar_bear"],
     "loot": ["chests/igloo_chest", "chests/village/village_snowy_house",
              "chests/pillager_outpost"]},
    {"name": "Infernal",
     "blocks": [(20, "netherrack"), (6, "soul_sand"), (4, "soul_soil"),
                (6, "nether_quartz_ore"), (5, "nether_gold_ore"), (4, "glowstone"),
                (4, "magma_block"), (6, "blackstone"), (5, "basalt"), (4, "crimson_stem"),
                (4, "warped_stem"), (3, "nether_wart_block"), (8, "stone"), (2, "obsidian"),
                (5, "iron_ore"), (2, "crimson_nylium"), (2, "warped_nylium")],
     "mobs": ["zombified_piglin", "magma_cube", "piglin", "hoglin"],
     "loot": ["chests/nether_bridge", "chests/bastion_other", "chests/ruined_portal"]},
    {"name": "Tempest",
     "blocks": [(8, "tuff"), (6, "copper_ore"), (10, "deepslate"), (5, "deepslate_iron_ore"),
                (3, "deepslate_gold_ore"), (2, "deepslate_diamond_ore"),
                (4, "deepslate_redstone_ore"), (3, "deepslate_lapis_ore"), (3, "amethyst_block"),
                (2, "chiseled_tuff"), (8, "stone"), (4, "dark_oak_log"), (2, "copper_block"),
                (3, "grass_block")],
     "mobs": ["breeze", "witch", "pillager", "creeper"],
     "loot": ["chests/trial_chambers/reward", "chests/woodland_mansion",
              "chests/jungle_temple"]},
    {"name": "Sculk",
     "blocks": [(8, "sculk"), (15, "deepslate"), (1, "sculk_catalyst"), (1, "sculk_sensor"),
                (3, "deepslate_diamond_ore"), (2, "deepslate_emerald_ore"), (1, "ancient_debris"),
                (3, "obsidian"), (2, "crying_obsidian"), (3, "mud"), (4, "dripstone_block"),
                (5, "deepslate_iron_ore"), (3, "deepslate_gold_ore"), (3, "cherry_log")],
     "mobs": ["skeleton", "enderman", "wither_skeleton", "zombie"],
     "loot": ["chests/ancient_city", "chests/stronghold_library", "chests/desert_pyramid"]},
    {"name": "Void",
     "blocks": [(20, "end_stone"), (5, "end_stone_bricks"), (5, "purpur_block"),
                (6, "obsidian"), (2, "chorus_flower"), (8, "deepslate_iron_ore"),
                (2, "ancient_debris"), (3, "diamond_ore"), (3, "emerald_ore"),
                (3, "amethyst_block"), (5, "stone"), (3, "oak_log")],
     "mobs": ["enderman", "endermite", "shulker"],
     "loot": ["chests/end_city_treasure", "chests/stronghold_corridor",
              "chests/bastion_treasure"]},
    {"name": "Skyfall",
     "blocks": [(10, "grass_block"), (10, "stone"), (8, "deepslate"), (6, "oak_log"),
                (4, "netherrack"), (4, "end_stone"), (3, "sculk"), (5, "iron_ore"),
                (3, "gold_ore"), (3, "diamond_ore"), (3, "emerald_ore"), (3, "ancient_debris"),
                (1, "diamond_block"), (2, "amethyst_block"), (2, "obsidian"), (2, "sand")],
     "mobs": ["cow", "sheep", "zombie", "enderman", "blaze"],
     "loot": ["chests/end_city_treasure", "chests/bastion_treasure", "chests/ancient_city"]},
]


# The layers, from the top down. The island (the Overworld) is level 0.
# Each layer is a dimension with floating islands: the vanilla
# "floating_islands" terrain with its own blocks, biome and island size.
# (id, title, level, dimension type, biome, stone, top, filler, fluid, xz_factor)
LAYERS = [
    ("expanse", "The Expanse", 4, "void", "end_highlands",
     "end_stone", "end_stone", "end_stone", None, 110),
    ("stormreach", "Stormreach", 3, "sky", "windswept_hills",
     "andesite", "grass_block", "dirt", None, 65),
    ("cloudsea", "Cloudsea", 2, "sky", "snowy_plains",
     "calcite", "snow_block", "snow_block", None, 120),
    ("canopy", "Canopy", 1, "sky", "jungle",
     "stone", "grass_block", "dirt", None, 80),
    ("hollows", "The Hollows", -1, "deep", "lush_caves",
     "stone", "moss_block", "dirt", None, 70),
    ("sunken", "Sunken Reach", -2, "sky", "warm_ocean",
     "stone", "sand", "sandstone", "water", 100),
    ("ashfall", "Ashfall", -3, "ash", "crimson_forest",
     "netherrack", "crimson_nylium", "netherrack", None, 90),
    ("abyss", "The Abyss", -4, "deep", "deep_dark",
     "deepslate", "sculk", "deepslate", None, 60),
]
ISLAND = ("island", "The Island", 0)
# The water of a layer with a fluid fills each air block below this level.
SEA_LEVEL = 64

# The heights of a layer dimension. A player who goes below FLOOR falls
# into the layer below. A player who climbs above the top of the layer
# goes into the layer above.
LAYER_HEIGHT = 320
FLOOR = -8
LAYER_TOP = 280
ISLAND_TOP = 220
PAD_Y = 150  # the landing pad of each layer is at (0, PAD_Y, 0)

# The order in which the layers open. Era 1 opens the first layer after
# FIRST_BREAKS breaks. The key of the layer of era N starts era N + 1.
OPEN_ORDER = ["hollows", "canopy", "sunken", "cloudsea", "ashfall", "stormreach",
              "abyss", "expanse"]

# The keys: (item, name). A key is a vanilla item with the custom data
# {skyfall_key: "<layer>"}, so a normal item of the same kind is not a key.
KEYS = {
    "hollows": ("raw_gold", "Deep Ore"),
    "canopy": ("stick", "Heartwood"),
    "sunken": ("heart_of_the_sea", "Tide Pearl"),
    "cloudsea": ("feather", "Updraft Feather"),
    "ashfall": ("magma_cream", "Ember Heart"),
    "stormreach": ("breeze_rod", "Storm Core"),
    "abyss": ("echo_shard", "Echo of the Abyss"),
    "expanse": ("nether_star", "Void Star"),
}

# The vault of each layer holds its key. It is VAULT_DISTANCE blocks from
# the landing pad, at VAULT_Y, and a pillar of light marks it.
# (floor block, guard mob or None, bonus loot table)
VAULT_DISTANCE = 240
VAULT_Y = 120
VAULTS = {
    "hollows": ("mossy_cobblestone", "cave_spider", "chests/abandoned_mineshaft"),
    "canopy": ("mossy_stone_bricks", "skeleton", "chests/jungle_temple"),
    "sunken": ("prismarine_bricks", "drowned", "chests/shipwreck_treasure"),
    "cloudsea": ("packed_ice", "stray", "chests/igloo_chest"),
    "ashfall": ("nether_bricks", "blaze", "chests/bastion_treasure"),
    "stormreach": ("polished_tuff", "breeze", "chests/trial_chambers/reward_ominous"),
    # Sculk shriekers guard the Abyss vault. They call the Warden.
    "abyss": ("polished_deepslate", None, "chests/ancient_city"),
    # The Obsidilith guards the Expanse vault. The key comes when it dies.
    "expanse": ("purpur_block", None, "chests/end_city_treasure"),
}
BOSS = "bosses_of_mass_destruction:obsidilith"
BOSS_GONE = 5  # checks, one each second

# The helper blocks. Each era from 2 adds one next to the block.
# (era, x, z, kind, blocks). A "regrow" helper grows again like the block.
# A "refill" helper is a cauldron that fills again while it is at its place.
HELPERS = [
    (2, 3, 0, "regrow", ["oak_log", "birch_log", "spruce_log", "jungle_log",
                         "dark_oak_log", "acacia_log", "cherry_log", "mangrove_log"]),
    (3, -3, 0, "refill", ["water_cauldron[level=3]"]),
    (4, 0, 3, "regrow", ["sand", "red_sand", "gravel", "clay", "dirt", "mud"]),
    (5, 0, -3, "refill", ["lava_cauldron"]),
    (6, 3, 3, "regrow", ["coal_ore", "iron_ore", "copper_ore", "gold_ore", "redstone_ore",
                         "lapis_ore", "diamond_ore", "emerald_ore"]),
    (7, -3, -3, "regrow", ["netherrack", "soul_sand", "glowstone", "nether_quartz_ore",
                           "blackstone", "magma_block"]),
    (8, 3, -3, "regrow", ["end_stone", "obsidian", "purpur_block", "crying_obsidian"]),
    (9, -3, 3, "regrow", ["diamond_ore", "ancient_debris", "emerald_ore", "amethyst_block",
                          "gold_block"]),
]

DIMENSION_TYPES = {
    "sky": {"has_skylight": True, "effects": "minecraft:overworld", "ultrawarm": False,
            "piglin_safe": False, "bed_works": True, "ambient_light": 0.0},
    "deep": {"has_skylight": False, "effects": "minecraft:overworld", "ultrawarm": False,
             "piglin_safe": False, "bed_works": True, "ambient_light": 0.05},
    "ash": {"has_skylight": False, "effects": "minecraft:the_nether", "ultrawarm": True,
            "piglin_safe": True, "bed_works": False, "ambient_light": 0.1,
            "infiniburn": "#minecraft:infiniburn_nether"},
    "void": {"has_skylight": False, "effects": "minecraft:the_end", "ultrawarm": False,
             "piglin_safe": False, "bed_works": True, "ambient_light": 0.0,
             "fixed_time": 6000, "infiniburn": "#minecraft:infiniburn_end"},
}


def chain():
    """All the levels from the bottom up: (id, title, level)."""
    levels = [layer[:3] for layer in LAYERS] + [ISLAND]
    return sorted(levels, key=lambda layer: layer[2])


def dimension(layer_id):
    return "minecraft:overworld" if layer_id == "island" else f"{NS}:{layer_id}"


def j(data):
    return (json.dumps(data, indent=2) + "\n").encode()


class Pack:
    """The files of the data pack: {path in the zip: bytes}."""

    def __init__(self):
        self.files = {}

    def add(self, path, data):
        if path in self.files:
            raise SystemExit(f"Two files have the path {path}")
        self.files[path] = data if isinstance(data, bytes) else j(data)

    def function(self, name, lines):
        """Add the function skyfall:<name>."""
        self.add(f"data/{NS}/function/{name}.mcfunction", ("\n".join(lines) + "\n").encode())


def chooser(weighted, line):
    """Lines that pick one item of `weighted` [(weight, value)] at random.

    `line` makes the command for one value. The lines use the score #p.
    """
    total = sum(w for w, _ in weighted)
    lines = [f"execute store result score #p sf run random value 1..{total}"]
    low = 1
    for weight, value in weighted:
        lines.append(f"execute if score #p sf matches {low}..{low + weight - 1} "
                     f"run return run {line(value)}")
        low += weight
    return lines


def check_loot_tables():
    """Stop the build if a loot table is not in vanilla Minecraft."""
    tables = {t for era in ERAS for t in era["loot"]} | {v[2] for v in VAULTS.values()}
    for table in sorted(tables):
        try:
            packbuild.vanilla_data(f"data/minecraft/loot_table/{table}.json")
        except KeyError:
            raise SystemExit(f"The loot table minecraft:{table} does not exist")


def add_world(pack):
    """Make the Overworld and the Nether empty."""
    for dimension, kind, biome in (("overworld", "overworld", "plains"),
                                   ("the_nether", "the_nether", "nether_wastes")):
        pack.add(f"data/minecraft/dimension/{dimension}.json", {
            "type": f"minecraft:{kind}",
            "generator": {"type": "minecraft:flat", "settings": {
                "layers": [], "biome": f"minecraft:{biome}", "lakes": False,
                "features": False, "structure_overrides": []}}})


def add_block(pack):
    """Add the block and the functions that make it grow again."""
    for number, era in enumerate(ERAS, 1):
        folder = f"block/era{number}"
        pack.function(f"{folder}/pick", chooser(
            era["blocks"], lambda b: f"setblock {X} {Y} {Z} minecraft:{b}"))
        pack.function(f"{folder}/mob", chooser(
            [(1, m) for m in era["mobs"]],
            lambda m: f"summon minecraft:{m} {X + 0.5} {Y + 1} {Z + 0.5}"))
        pack.function(f"{folder}/loot", chooser(
            [(1, t) for t in era["loot"]],
            lambda t: f"loot spawn {X + 0.5} {Y + 1.2} {Z + 0.5} loot minecraft:{t}"))
        pack.function(f"{folder}/grow", [
            "execute store result score #r sf run random value 1..100",
            f"execute if score #r sf matches 1..2 run function {NS}:{folder}/loot",
            f"execute if score #r sf matches 3..5 run function {NS}:{folder}/mob",
            f"function {NS}:{folder}/pick",
        ])
    pack.function("block/grow", [
        "scoreboard players add #breaks sf 1",
        *[f"execute if score #era sf matches {n} run function {NS}:block/era{n}/grow"
          for n in range(1, len(ERAS) + 1)],
        f"execute if score #era sf matches 1 if score #breaks sf matches {FIRST_BREAKS} "
        f"run function {NS}:era/first_layer",
    ])
    pack.function("era/first_layer", [
        'tellraw @a {"text":"The block cracks.","color":"gold"}',
        f"function {NS}:layer/open/hollows",
    ])


def block(name):
    return {"Name": f"minecraft:{name}"}


def add_layers(pack):
    """Add a dimension for each layer."""
    vanilla = json.loads(packbuild.vanilla_data(
        "data/minecraft/worldgen/noise_settings/floating_islands.json"))
    base_noise = json.loads(packbuild.vanilla_data(
        "data/minecraft/worldgen/density_function/end/base_3d_noise.json"))
    for name, kind in DIMENSION_TYPES.items():
        pack.add(f"data/{NS}/dimension_type/{name}.json", {
            "min_y": 0, "height": LAYER_HEIGHT, "logical_height": LAYER_HEIGHT,
            "coordinate_scale": 1.0, "natural": True, "has_ceiling": False,
            "has_raids": True, "respawn_anchor_works": False,
            "infiniburn": "#minecraft:infiniburn_overworld",
            "monster_spawn_light_level": {"type": "minecraft:uniform",
                                          "min_inclusive": 0, "max_inclusive": 7},
            "monster_spawn_block_light_limit": 0,
            **kind})
    for (layer_id, _, _, kind, biome, stone, top, filler, fluid, xz_factor) in LAYERS:
        settings = json.loads(json.dumps(vanilla))
        settings["default_block"] = block(stone)
        settings["default_fluid"] = block(fluid or "air")
        settings["sea_level"] = SEA_LEVEL if fluid else -64
        settings["surface_rule"] = {"type": "minecraft:sequence", "sequence": [
            {"type": "minecraft:condition",
             "if_true": {"type": "minecraft:stone_depth", "offset": 0, "add_surface_depth": False,
                         "secondary_depth_range": 0, "surface_type": "floor"},
             "then_run": {"type": "minecraft:block", "result_state": block(top)}},
            {"type": "minecraft:condition",
             "if_true": {"type": "minecraft:stone_depth", "offset": 0, "add_surface_depth": True,
                         "secondary_depth_range": 0, "surface_type": "floor"},
             "then_run": {"type": "minecraft:block", "result_state": block(filler)}},
        ]}
        # Each layer has its own size of islands: the base noise of the
        # terrain has its own xz_factor.
        noise = dict(base_noise, xz_factor=float(xz_factor))
        router = json.dumps(settings["noise_router"])
        if '"minecraft:end/base_3d_noise"' not in router:
            raise SystemExit("floating_islands no longer uses end/base_3d_noise")
        settings["noise_router"] = json.loads(
            router.replace('"minecraft:end/base_3d_noise"', json.dumps(noise)))
        pack.add(f"data/{NS}/worldgen/noise_settings/{layer_id}.json", settings)
        pack.add(f"data/{NS}/dimension/{layer_id}.json", {
            "type": f"{NS}:{kind}",
            "generator": {"type": "minecraft:noise", "settings": f"{NS}:{layer_id}",
                          "biome_source": {"type": "minecraft:fixed",
                                           "biome": f"minecraft:{biome}"}}})


def add_moves(pack):
    """Move the players between the layers when they fall or climb.

    A player who falls out of the bottom of a layer comes into the top of
    the layer below, at the same x and z, with Slow Falling. A player who
    climbs past the top comes onto the landing pad of the layer above. The
    island is the exception: a player who comes into it lands on the block.
    A closed layer sends the player back.
    """
    levels = chain()
    lines = ["execute store result score @s sf_y run data get entity @s Pos[1]"]
    for layer_id, title, level in levels:
        lines.append(f"execute if dimension {dimension(layer_id)} "
                     f"run return run function {NS}:move/at/{layer_id}")
    # The Nether is empty. A player who falls out of it goes to the block.
    lines.append(f"execute if dimension minecraft:the_nether if score @s sf_y matches ..{FLOOR} "
                 f"run function {NS}:move/home")
    pack.function("move/check", lines)
    pack.function("move/home", [f"execute in minecraft:overworld run tp @s {TOP}",
                                "effect give @s minecraft:slow_falling 5 0 true"])

    for i, (layer_id, title, level) in enumerate(levels):
        top = ISLAND_TOP if layer_id == "island" else LAYER_TOP
        pack.function(f"move/at/{layer_id}", [
            f"execute if score @s sf_y matches ..{FLOOR} run return run function {NS}:move/down/{layer_id}",
            f"execute if score @s sf_y matches {top}.. run return run function {NS}:move/up/{layer_id}",
        ])
        here = (f"execute in minecraft:overworld run tp @s {TOP}" if layer_id == "island"
                else f"execute in {dimension(layer_id)} run tp @s 0.5 {PAD_Y + 1} 0.5")
        closed = 'title @s actionbar {"text":"That layer is closed. Feed the block to open it.","color":"red"}'
        # Down
        if i == 0:
            pack.function(f"move/down/{layer_id}", [
                here, "effect give @s minecraft:slow_falling 5 0 true",
                'title @s actionbar {"text":"Nothing is below the Abyss.","color":"red"}'])
        else:
            below = levels[i - 1][0]
            pack.function(f"move/down/{layer_id}", [
                f"function {NS}:move/enter/island/from_above"] if below == "island" else [
                f"execute if score #open_{below} sf matches 1 run return run function {NS}:move/enter/{below}/from_above",
                here, "effect give @s minecraft:slow_falling 5 0 true", closed])
        # Up
        if i == len(levels) - 1:
            pack.function(f"move/up/{layer_id}", [
                'title @s actionbar {"text":"Nothing is above the Expanse.","color":"red"}'])
        else:
            above = levels[i + 1][0]
            # The island is always open.
            pack.function(f"move/up/{layer_id}", [
                f"function {NS}:move/enter/island/from_below"] if above == "island" else [
                f"execute if score #open_{above} sf matches 1 run return run function {NS}:move/enter/{above}/from_below",
                f"tp @s ~ {top - 16} ~", "effect give @s minecraft:slow_falling 5 0 true", closed])
        # Come into this layer
        name = f'title @s actionbar {{"text":"{title}","color":"gold"}}'
        if layer_id == "island":
            for side in ("from_above", "from_below"):
                pack.function(f"move/enter/island/{side}", [
                    f"execute in minecraft:overworld run tp @s {TOP}",
                    "effect give @s minecraft:slow_falling 5 0 true", name])
        else:
            pack.function(f"move/enter/{layer_id}/from_above", [
                f"execute in {dimension(layer_id)} run tp @s ~ {LAYER_TOP - 12} ~",
                "effect give @s minecraft:slow_falling 20 0 true", name])
            pack.function(f"move/enter/{layer_id}/from_below", [
                f"execute in {dimension(layer_id)} run tp @s 0.5 {PAD_Y + 1} 0.5",
                "effect give @s minecraft:slow_falling 5 0 true", name])


def add_openings(pack):
    """Add layer/open/<id>: open a layer and build its landing pad."""
    for layer_id, title, level, *_ in LAYERS:
        where = dimension(layer_id)
        pack.function(f"layer/open/{layer_id}", [
            f"scoreboard players set #open_{layer_id} sf 1",
            f"execute in {where} run forceload add 0 0",
            f"function {NS}:layer/build/{layer_id}",
            f"function {NS}:vault/start/{layer_id}",
            f'tellraw @a {{"text":"{title} is open.","color":"gold"}}',
        ])
        # The chunk loads after the forceload, so the function tries
        # again until it is loaded.
        p = PAD_Y
        pack.function(f"layer/build/{layer_id}", [
            f"execute in {where} unless loaded 0 {p} 0 "
            f"run return run schedule function {NS}:layer/build/{layer_id} 10t",
            f"execute in {where} run fill -3 {p} -3 3 {p} 3 minecraft:polished_andesite",
            f"execute in {where} run fill -3 {p + 1} -3 3 {p + 5} 3 minecraft:air",
            f"execute in {where} run setblock 0 {p} 0 minecraft:lodestone",
            *[f"execute in {where} run setblock {dx} {p + 1} {dz} minecraft:lantern"
              for dx in (-3, 3) for dz in (-3, 3)],
            f"execute in {where} run forceload remove 0 0",
        ])


def vault_position(layer_id):
    dx, dz = [(1, 0), (0, 1), (-1, 0), (0, -1)][OPEN_ORDER.index(layer_id) % 4]
    return dx * VAULT_DISTANCE, VAULT_Y, dz * VAULT_DISTANCE


def key_item(layer_id):
    item, name = KEYS[layer_id]
    return (f"minecraft:{item}[custom_name='{{\"text\":\"{name}\",\"color\":\"gold\",\"italic\":false}}',"
            f"lore=['{{\"text\":\"Feed it to the block.\",\"color\":\"gray\"}}'],"
            f"custom_data={{skyfall_key:\"{layer_id}\"}},enchantment_glint_override=true]")


def title_of(layer_id):
    return next(layer[1] for layer in LAYERS if layer[0] == layer_id)


def add_vaults(pack):
    """Add vault/build/<id>: build the vault of a layer, with its key."""
    for layer_id in OPEN_ORDER:
        where = dimension(layer_id)
        vx, vy, vz = vault_position(layer_id)
        floor, guard, bonus = VAULTS[layer_id]
        run = f"execute in {where} run"
        lines = [
            f"execute in {where} unless loaded {vx} {vy} {vz} "
            f"run return run schedule function {NS}:vault/build/{layer_id} 10t",
            f"{run} fill {vx - 4} {vy} {vz - 4} {vx + 4} {vy} {vz + 4} minecraft:{floor}",
            f"{run} fill {vx - 4} {vy + 1} {vz - 4} {vx + 4} {vy + 6} {vz + 4} minecraft:air",
            f"{run} fill {vx} {vy + 1} {vz - 4} {vx} {vy + 60} {vz - 4} minecraft:sea_lantern",
            f'{run} setblock {vx + 1} {vy + 1} {vz} minecraft:barrel[facing=up]{{LootTable:"minecraft:{bonus}"}}',
        ]
        if layer_id == "expanse":
            lines += [
                f"{run} summon {BOSS} {vx + 0.5} {vy + 1} {vz + 2.5} "
                '{Tags:["sf_boss"],PersistenceRequired:1b}',
                "scoreboard players set #boss sf 1",
            ]
        else:
            lines += [f"{run} setblock {vx} {vy + 1} {vz} minecraft:chest",
                      f"{run} item replace block {vx} {vy + 1} {vz} container.13 with {key_item(layer_id)}"]
        corners = [(vx + a, vz + b) for a in (-3, 3) for b in (-3, 3)]
        if guard:
            lines += [f"{run} setblock {x} {vy + 1} {z} minecraft:spawner"
                      f'{{SpawnData:{{entity:{{id:"minecraft:{guard}"}}}},RequiredPlayerRange:16s}}'
                      for x, z in corners]
        elif layer_id == "abyss":
            lines += [f"{run} setblock {x} {vy + 1} {z} minecraft:sculk_shrieker[can_summon=true]"
                      for x, z in corners]
        if layer_id != "expanse":
            lines.append(f"execute in {where} run forceload remove {vx} {vz}")
        how = ("The Obsidilith guards it." if layer_id == "expanse"
               else "Look for the pillar of light.")
        lines.append(f'tellraw @a {{"text":"The key of {title_of(layer_id)} is in a vault at '
                     f'x {vx}, y {vy}, z {vz}. {how}","color":"yellow"}}')
        pack.function(f"vault/build/{layer_id}", lines)
        pack.function(f"vault/start/{layer_id}", [
            f"execute in {where} run forceload add {vx} {vz}",
            f"function {NS}:vault/build/{layer_id}",
        ])
    vx, vy, vz = vault_position("expanse")
    # The entities of a chunk load a short time after the chunk. So the boss
    # counts as dead only when it is missing for BOSS_GONE checks in a row.
    near = f"execute in {dimension('expanse')} if loaded {vx} {vy} {vz} positioned {vx} {vy} {vz}"
    pack.function("vault/boss_check", [
        f"{near} if entity @e[tag=sf_boss,distance=..256] run scoreboard players set #boss_gone sf 0",
        f"{near} unless entity @e[tag=sf_boss,distance=..256] run scoreboard players add #boss_gone sf 1",
        f"execute if score #boss_gone sf matches {BOSS_GONE}.. run function {NS}:vault/boss_dead",
    ])
    pack.function("vault/boss_dead", [
        "scoreboard players set #boss sf 2",
        f"execute in {dimension('expanse')} run setblock {vx} {vy + 1} {vz} minecraft:chest",
        f"execute in {dimension('expanse')} run item replace block {vx} {vy + 1} {vz} "
        f"container.13 with {key_item('expanse')}",
        'tellraw @a {"text":"The Obsidilith is dead. The Void Star is in the vault.","color":"gold"}',
        f"execute in {dimension('expanse')} run forceload remove {vx} {vz}",
    ])


def add_eras(pack):
    """Feed the block with keys, and start the next era."""
    check = []
    for era, layer_id in enumerate(OPEN_ORDER, 1):
        check.append(f"execute if score #era sf matches {era} if items entity @s contents "
                     f'*[minecraft:custom_data~{{skyfall_key:"{layer_id}"}}] '
                     f"run return run function {NS}:era/feed")
    pack.function("era/check", check)
    pack.function("era/feed", [
        "kill @s",
        "scoreboard players add #era sf 1",
        *[f"execute if score #era sf matches {n} run function {NS}:era/begin/{n}"
          for n in range(2, len(ERAS) + 1)],
    ])
    for n in range(2, len(ERAS) + 1):
        name = ERAS[n - 1]["name"]
        lines = [
            f'title @a subtitle {{"text":"The block grows into a new era","color":"gray"}}',
            f'title @a title {{"text":"Era {n}: {name}","color":"gold"}}',
            "execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s",
            f"execute in minecraft:overworld run particle minecraft:end_rod {TOP} 0.5 0.5 0.5 0.1 80",
            f"advancement grant @a only {NS}:era/{n}",
        ]
        if n <= len(OPEN_ORDER):
            lines.append(f"function {NS}:layer/open/{OPEN_ORDER[n - 1]}")
        for (era, hx, hz, kind, blocks) in HELPERS:
            if era == n and kind == "regrow":
                lines.append(f"execute in minecraft:overworld run function {NS}:helper/grow/{era}")
            elif era == n:
                lines.append(f"execute in minecraft:overworld run setblock {X + hx} {Y} {Z + hz} "
                             f"minecraft:{blocks[0]}")
        if n == len(ERAS):
            lines.append('tellraw @a {"text":"You finished TC\'s Skyfall. The block now gives '
                         'a bit of each era.","color":"gold"}')
        pack.function(f"era/begin/{n}", lines)

    helpers = []
    for (era, hx, hz, kind, blocks) in HELPERS:
        x, z = X + hx, Z + hz
        if kind == "regrow":
            pack.function(f"helper/grow/{era}", chooser(
                [(1, b) for b in blocks], lambda b: f"setblock {x} {Y} {z} minecraft:{b}"))
            helpers.append(f"execute if score #era sf matches {era}.. if block {x} {Y} {z} "
                           f"minecraft:air run function {NS}:helper/grow/{era}")
        else:
            helpers.append(f"execute if score #era sf matches {era}.. if block {x} {Y} {z} "
                           f"minecraft:cauldron run setblock {x} {Y} {z} minecraft:{blocks[0]}")
    pack.function("helper/tick", [line.replace("execute ", "execute in minecraft:overworld ", 1)
                                  for line in helpers])


def add_advancements(pack):
    """An advancement for each era. Quests use them."""
    pack.add(f"data/{NS}/advancement/era/1.json", {
        "display": {"icon": {"id": "minecraft:grass_block"}, "title": "TC's Skyfall",
                    "description": "Break the block.",
                    "background": "minecraft:textures/block/sculk.png",
                    "show_toast": False, "announce_to_chat": False},
        "criteria": {"tick": {"trigger": "minecraft:tick"}}})
    icons = {2: "raw_gold", 3: "stick", 4: "heart_of_the_sea", 5: "feather",
             6: "magma_cream", 7: "breeze_rod", 8: "echo_shard", 9: "nether_star"}
    for n in range(2, len(ERAS) + 1):
        layer_id = OPEN_ORDER[n - 2]
        pack.add(f"data/{NS}/advancement/era/{n}.json", {
            "parent": f"{NS}:era/{n - 1}",
            "display": {"icon": {"id": f"minecraft:{icons[n]}"},
                        "title": f"Era {n}: {ERAS[n - 1]['name']}",
                        "description": f"Feed the {KEYS[layer_id][1]} to the block.",
                        "frame": "challenge" if n == len(ERAS) else "goal"},
            "criteria": {"fed": {"trigger": "minecraft:impossible"}}})


def add_info(pack):
    """/trigger sf_info shows the era, the next key and where its vault is."""
    lines = ["scoreboard players set @s sf_info 0"]
    for era in range(1, len(ERAS) + 1):
        text = f"Era {era}: {ERAS[era - 1]['name']}."
        if era <= len(OPEN_ORDER):
            layer_id = OPEN_ORDER[era - 1]
            vx, vy, vz = vault_position(layer_id)
            text += (f" Next key: the {KEYS[layer_id][1]}, in the vault of "
                     f"{title_of(layer_id)} at x {vx}, y {vy}, z {vz}.")
        else:
            text += " All the layers are open."
        lines.append(f'execute if score #era sf matches {era} run tellraw @s '
                     f'{{"text":"{text}","color":"yellow"}}')
    lines.append(f'execute if score #era sf matches 1 if score #open_hollows sf matches 0 '
                 f'run tellraw @s {{"text":"The Hollows open after {FIRST_BREAKS} breaks. '
                 f'Breaks now: ","color":"gray","extra":[{{"score":{{"name":"#breaks","objective":"sf"}}}}]}}')
    pack.function("info", lines)


def add_core(pack):
    pack.add("pack.mcmeta", {"pack": {
        "pack_format": PACK_FORMAT,
        "description": "TC's Skyfall: the block, the eras and the layers"}})
    pack.add("data/minecraft/tags/function/load.json", {"values": [f"{NS}:load"]})
    pack.add("data/minecraft/tags/function/tick.json", {"values": [f"{NS}:tick"]})
    pack.function("load", [
        "scoreboard objectives add sf dummy",
        "scoreboard objectives add sf_y dummy",
        "scoreboard objectives add sf_info trigger",
        *[f"execute unless score #open_{layer[0]} sf matches 0.. run scoreboard players set #open_{layer[0]} sf 0"
          for layer in LAYERS],
        f"schedule function {NS}:second 20t",
        f"execute in minecraft:overworld run setworldspawn {SPAWN}",
        "gamerule spawnRadius 0",
        f"execute in minecraft:overworld run forceload add {X} {Z}",
        f"execute unless score #era sf matches 1.. run function {NS}:start",
    ])
    # The first start of the world. The chunk of the block can load after
    # the load function, so the function tries again each second.
    pack.function("start", [
        f"execute in minecraft:overworld unless loaded {X} {Y} {Z} "
        f"run return run schedule function {NS}:start 20t",
        "scoreboard players set #era sf 1",
        "scoreboard players set #breaks sf 0",
        f"execute in minecraft:overworld run setblock {X} {Y} {Z} minecraft:grass_block",
    ])
    pack.function("tick", [
        f"execute in minecraft:overworld if loaded {X} {Y} {Z} "
        f"if block {X} {Y} {Z} minecraft:air run function {NS}:block/grow",
        f"execute as @a[gamemode=!spectator] at @s run function {NS}:move/check",
        f"execute in minecraft:overworld positioned {TOP} as @e[type=item,distance=..1.5] "
        f"run function {NS}:era/check",
        f"function {NS}:helper/tick",
        f"execute as @a[scores={{sf_info=1..}}] run function {NS}:info",
    ])
    pack.function("second", [
        f"schedule function {NS}:second 20t",
        "scoreboard players enable @a sf_info",
        *[f"execute if score #era sf matches {n}.. run advancement grant "
          f"@a[advancements={{{NS}:era/{n}=false}}] only {NS}:era/{n}"
          for n in range(2, len(ERAS) + 1)],
        f"execute if score #boss sf matches 1 run function {NS}:vault/boss_check",
        f'tellraw @a[tag=!sf_seen] {{"text":"Welcome to TC\'s Skyfall. Break the block. '
        f'Type /trigger sf_info to see the era and the next key.","color":"gold"}}',
        "tag @a[tag=!sf_seen] add sf_seen",
    ])


def build():
    check_loot_tables()
    pack = Pack()
    add_core(pack)
    add_world(pack)
    add_block(pack)
    add_layers(pack)
    add_moves(pack)
    add_openings(pack)
    add_vaults(pack)
    add_eras(pack)
    add_advancements(pack)
    add_info(pack)
    return pack.files


def zip_bytes():
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as zipped:
        for path, content in sorted(build().items()):
            zipped.writestr(path, content)
    return data.getvalue()
