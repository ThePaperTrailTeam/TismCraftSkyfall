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
        'tellraw @a {"text":"The block cracks. The Hollows open below the island.","color":"gold"}',
    ])


def add_core(pack):
    pack.add("pack.mcmeta", {"pack": {
        "pack_format": PACK_FORMAT,
        "description": "TC's Skyfall: the block, the eras and the layers"}})
    pack.add("data/minecraft/tags/function/load.json", {"values": [f"{NS}:load"]})
    pack.add("data/minecraft/tags/function/tick.json", {"values": [f"{NS}:tick"]})
    pack.function("load", [
        "scoreboard objectives add sf dummy",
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
    ])


def build():
    pack = Pack()
    add_core(pack)
    add_world(pack)
    add_block(pack)
    return pack.files


def zip_bytes():
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as zipped:
        for path, content in sorted(build().items()):
            zipped.writestr(path, content)
    return data.getvalue()
