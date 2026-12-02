"""The questline of TC's Skyfall, for Odyssey Quests (Heracles).

quest_files() returns the files that go in overrides/config/heracles/.
Each quest is a JSON file in quests/<chapter>/<id>.json. groups.txt sets
the order of the chapters.

A quest is (id, title, icon, x, y, dependencies, tasks, rewards, text).
x and y are grid cells. The script multiplies them by STEP.
"""
import json

STEP = 36

# Heracles 2.0.3 does not center a chapter when it opens. It sets the view
# offset to half the width of the chapter plus a margin of 100, so the view
# centers on the point (-100, -100) to the left of and above the right and
# bottom edges. quest_json() moves each chapter so that its last column and
# its last row are at -100 - HALF, which puts the center of the chapter in
# the center of the screen. HALF is half the width of a quest icon (24).
MARGIN = 100
HALF = 12


# Tasks -------------------------------------------------------------------

def item(name, amount=1, title=""):
    """Have `name` (an item ID or #tag) in the inventory."""
    task = {"type": "heracles:item", "item": name, "amount": amount,
            "collection": "AUTOMATIC"}
    if title:
        task["title"] = title
    return task


def kill(entity, amount=1):
    return {"type": "heracles:kill_entity", "entity": {"type": entity}, "amount": amount}


def enter(dimension):
    return {"type": "heracles:changed_dimension", "to": dimension}


def find(structure):
    """Stand in `structure` (an ID or #tag)."""
    return {"type": "heracles:structure", "structures": structure}


def visit(biome):
    return {"type": "heracles:biome", "biomes": biome}


def era(number):
    """The block is in era `number` or later (an advancement of datapack.py)."""
    return {"type": "heracles:advancement", "advancements": [f"skyfall:era/{number}"]}


def check():
    """A box that the player clicks."""
    return {"type": "heracles:check"}


# Rewards -----------------------------------------------------------------

def give(name, count=1):
    return {"type": "heracles:item", "item": {"id": name, "count": count}}


def levels(amount):
    return {"type": "heracles:xp", "xptype": "LEVEL", "amount": amount}


# The quests --------------------------------------------------------------


CHAPTERS = {
    "Guide": [
        ("g_start", "Read Me", "minecraft:book", 0, 1, [], [check()], [give("minecraft:bread", 4)],
         ["# TC's Skyfall",
          "You start on one block in the void. The block grows again each time you break it.",
          "Press **U** to open this book. Read a page, then click its box.",
          "Type **/trigger sf_info** to see the era, the next key and where its vault is."]),
        ("g_keys", "Keys", "minecraft:lever", 1, 1, ["g_start"], [check()], [],
         ["# Keys of the pack",
          "- **U:** quest book",
          "- **C:** zoom",
          "- **R:** dodge roll",
          "- **B:** open the backpack that you wear. **Z:** change the tool in its hands",
          "- **K:** storage terminal",
          "- **M:** world map. **J:** new waypoint. **;** waypoint list. **Y:** minimap settings",
          "- **V:** voice chat menu. **I:** mute your microphone",
          "- **1 to 9:** cast the spells in the spell hotbar. Hold **Left Alt** to use the normal hotbar",
          "---",
          "Change keys in Options > Controls > Key Binds."]),
        ("g_block", "The Block", "minecraft:grass_block", 2, 0, ["g_keys"], [check()], [],
         ["# The block",
          "The block is at x 0, y 100, z 0. All players share it.",
          "Each era changes what it grows into: blocks, ores, loot and mobs.",
          "Build a floor around it, so that the drops and the mobs do not fall."]),
        ("g_layers", "Layers", "minecraft:feather", 2, 1, ["g_keys"], [check()], [],
         ["# Fall down, climb up",
          "Eight layers are above and below the island. Each layer is a world of floating islands.",
          "- **Fall** out of the bottom of a layer: you come into the top of the layer below, with Slow Falling.",
          "- **Climb** higher than y 220 on the island, or y 280 in a layer: you come onto the landing pad of the layer above.",
          "- From a layer, a climb or a fall into the island puts you on the block.",
          "A closed layer sends you back. Feed the block to open the next layer."]),
        ("g_feed", "Feeding", "minecraft:raw_gold", 2, 2, ["g_keys"], [check()], [],
         ["# Keys and eras",
          "The Hollows open after 150 breaks of the block.",
          "Each layer has a vault with a key. A pillar of light marks the vault.",
          "Throw the key onto the block. The block grows into the next era, and the next layer opens.",
          "Type **/trigger sf_info** to see where the next vault is."]),
        ("g_helpers", "Helper Blocks", "minecraft:cauldron", 3, 0, ["g_block"], [check()], [],
         ["# Helper blocks",
          "Each new era adds a helper block next to the block:",
          "- **Era 2:** logs at x 3, z 0",
          "- **Era 3:** a water cauldron at x -3, z 0",
          "- **Era 4:** sand, gravel and clay at x 0, z 3",
          "- **Era 5:** a lava cauldron at x 0, z -3",
          "- **Era 6:** ores at x 3, z 3",
          "- **Era 7:** Nether blocks at x -3, z -3",
          "- **Era 8:** End blocks at x 3, z -3",
          "- **Era 9:** rare blocks at x -3, z 3",
          "The helpers grow again like the block. A cauldron fills again while it is at its place."]),
        ("g_recipes", "Recipes", "minecraft:crafting_table", 3, 1, ["g_layers"], [check()], [],
         ["# EMI and Jade",
          "EMI shows each item at the side of your inventory.",
          "- Put the mouse on an item and press **R** to see its recipes.",
          "- Press **U** on an item to see what it makes.",
          "Jade shows the block or mob that you look at, and which mod adds it."]),
        ("g_void", "No Terrain", "minecraft:cobblestone", 3, 2, ["g_feed"], [check()], [],
         ["# Sky Void Additions",
          "There is no normal terrain. Sky Void Additions adds ways to get items without it.",
          "Its guide book and EMI show these recipes."]),
        ("g_death", "When You Die", "minecraft:skeleton_skull", 4, 0, ["g_helpers"], [check()], [],
         ["# Graves",
          "When you die, your items and all your experience go into a grave.",
          "- You get a death compass. It points to your grave.",
          "- Sneak and use the grave to take all the items at once.",
          "Sleep in a bed to set where you wake up. Without a bed, you wake up on the block."]),
        ("g_loot", "Loot", "minecraft:barrel", 4, 1, ["g_recipes"], [check()], [],
         ["# Lootr",
          "Each vault has a barrel of loot. All players share one inventory in each loot barrel.",
          "Take what you need and leave the rest for your friends."]),
        ("g_voice", "Voice Chat", "minecraft:note_block", 4, 2, ["g_void"], [check()], [],
         ["# Simple Voice Chat",
          "Players near you hear you. Press **V** to open the voice chat menu.",
          "Press **I** to mute your microphone."]),
        ("g_classes", "Classes", "wizards:wand_novice", 5, 0, ["g_death"], [check()], [],
         ["# Classes and spells",
          "Craft a class weapon to get its spells. Wizard, priest and paladin spells use runes.",
          "Open the Arms and Classes chapter for each class."]),
        ("g_server", "The Server", "minecraft:emerald", 5, 1, ["g_loot"], [check()], [],
         ["# TC's Skyfall server",
          "- Chat works for all accounts, also accounts that the game restricts.",
          "- Chat reports are off.",
          "- When a new release of the pack comes out, update your pack before you join."]),
    ],
    "Dawn": [
        ("welcome", "One Block", "minecraft:grass_block", 0, 0, [], [check()],
         [give("minecraft:bread", 8)],
         ["Break the block. It grows again on the next tick.",
          "Click the box to start."]),
        ("logs", "Timber", "minecraft:oak_log", 1, 0, ["welcome"],
         [item("#minecraft:logs", 16)], [give("minecraft:oak_sapling", 2), levels(1)],
         ["Plant a sapling. A tree on the island gives wood for a long time."]),
        ("floor", "Solid Ground", "minecraft:cobblestone", 2, -1, ["logs"],
         [item("minecraft:cobblestone", 64)], [give("minecraft:torch", 16), levels(2)],
         ["Build a floor around the block. Then the mobs and the drops stay on the island."]),
        ("tools", "Stone Age", "minecraft:stone_pickaxe", 2, 0, ["logs"],
         [item("minecraft:crafting_table"), item("minecraft:furnace"),
          item("minecraft:stone_pickaxe")], [levels(2)], []),
        ("farm", "Farmer", "minecraft:wheat", 2, 1, ["logs"],
         [item("minecraft:wheat_seeds", 8)], [give("minecraft:bone_meal", 16), levels(1)],
         ["Grass gives seeds. Put dirt near water and make a small farm."]),
        ("iron", "Iron Age", "minecraft:iron_ingot", 3, 0, ["tools"],
         [item("minecraft:iron_ingot", 8)], [give("minecraft:bucket"), levels(3)], []),
        ("bed", "Sleep Tight", "minecraft:red_bed", 3, 1, ["farm"],
         [item("#minecraft:beds")], [levels(1)],
         ["Sheep come out of the block. Sleep in a bed to set where you wake up."]),
        ("cracks", "The Block Cracks", "minecraft:stone", 4, 0, ["iron"],
         [enter("skyfall:hollows")], [give("minecraft:ladder", 32), levels(3)],
         ["After 150 breaks, the Hollows open below the island.",
          "Jump off the island to fall into them. Bring blocks to build a way back up."]),
    ],
    "The Layers": [
        # Each row is a layer: enter it, do its task, and feed its key.
        # Below the island
        ("hollows", "The Hollows", "minecraft:moss_block", 0, 0, [],
         [enter("skyfall:hollows")], [levels(3)],
         ["Dark islands of stone and moss, with ores inside them.",
          "The vault is at x 240, y 120, z 0. Cave spiders guard it."]),
        ("hollows_task", "Deep Miner", "minecraft:diamond", 1, 0, ["hollows"],
         [item("minecraft:diamond", 3)], [levels(4)],
         ["Mine into the islands of the Hollows for diamonds."]),
        ("hollows_key", "Deep Ore", "minecraft:raw_gold", 2, 0, ["hollows"],
         [era(2)], [levels(5)],
         ["Throw the Deep Ore onto the block. Era 2 opens Canopy above the island."]),
        ("canopy", "Canopy", "minecraft:jungle_log", 0, 1, ["hollows_key"],
         [enter("skyfall:canopy")], [levels(3)],
         ["Jungle islands above the island. Climb higher than y 220 to go up.",
          "The vault is at x 0, y 120, z 240. Skeletons guard it."]),
        ("canopy_task", "Cocoa", "minecraft:cocoa_beans", 1, 1, ["canopy"],
         [item("minecraft:cocoa_beans", 8)], [give("minecraft:cookie", 8), levels(4)], []),
        ("canopy_key", "Heartwood", "minecraft:stick", 2, 1, ["canopy"],
         [era(3)], [levels(5)],
         ["Feed the Heartwood. Era 3 opens Sunken Reach below the Hollows."]),
        ("sunken", "Sunken Reach", "minecraft:sand", 0, 2, ["canopy_key"],
         [enter("skyfall:sunken")], [levels(4)],
         ["A sea with no floor. Fall through the Hollows to come here.",
          "The vault is at x -240, y 120, z 0. Drowned guard it."]),
        ("sunken_task", "Trident", "minecraft:trident", 1, 2, ["sunken"],
         [kill("minecraft:drowned", 10)], [levels(5)],
         ["Some drowned drop a trident."]),
        ("sunken_key", "Tide Pearl", "minecraft:heart_of_the_sea", 2, 2, ["sunken"],
         [era(4)], [levels(6)],
         ["Feed the Tide Pearl. Era 4 opens Cloudsea above Canopy."]),
        ("cloudsea", "Cloudsea", "minecraft:snow_block", 0, 3, ["sunken_key"],
         [enter("skyfall:cloudsea")], [levels(4)],
         ["White islands of snow and calcite.",
          "The vault is at x 0, y 120, z -240. Strays guard it."]),
        ("cloudsea_task", "Cold Shot", "minecraft:tipped_arrow", 1, 3, ["cloudsea"],
         [kill("minecraft:stray", 5)], [levels(5)], []),
        ("cloudsea_key", "Updraft Feather", "minecraft:feather", 2, 3, ["cloudsea"],
         [era(5)], [levels(6)],
         ["Feed the Updraft Feather. Era 5 opens Ashfall below Sunken Reach."]),
        ("ashfall", "Ashfall", "minecraft:crimson_nylium", 0, 4, ["cloudsea_key"],
         [enter("skyfall:ashfall")], [levels(5)],
         ["Nether islands with crimson forests, piglins and hoglins. Water does not stay here.",
          "The vault is at x 240, y 120, z 0. Blazes guard it."]),
        ("ashfall_task", "Blaze Rods", "minecraft:blaze_rod", 1, 4, ["ashfall"],
         [item("minecraft:blaze_rod", 6)], [give("minecraft:brewing_stand"), levels(6)], []),
        ("ashfall_key", "Ember Heart", "minecraft:magma_cream", 2, 4, ["ashfall"],
         [era(6)], [levels(8)],
         ["Feed the Ember Heart. Era 6 opens Stormreach above Cloudsea."]),
        ("stormreach", "Stormreach", "minecraft:andesite", 0, 5, ["ashfall_key"],
         [enter("skyfall:stormreach")], [levels(5)],
         ["Windswept islands high in the sky.",
          "The vault is at x 0, y 120, z 240. Breezes guard it. Their wind can push you off."]),
        ("stormreach_task", "Wind Charges", "minecraft:wind_charge", 1, 5, ["stormreach"],
         [item("minecraft:wind_charge", 16)], [levels(6)],
         ["A breeze rod makes four wind charges. A wind charge under your feet lifts you."]),
        ("stormreach_key", "Storm Core", "minecraft:breeze_rod", 2, 5, ["stormreach"],
         [era(7)], [levels(8)],
         ["Feed the Storm Core. Era 7 opens the Abyss, the lowest layer."]),
        ("abyss", "The Abyss", "minecraft:sculk", 0, 6, ["stormreach_key"],
         [enter("skyfall:abyss")], [levels(6)],
         ["Dark islands of sculk and deepslate. Be quiet.",
          "The vault is at x -240, y 120, z 0. Sculk shriekers call the Warden."]),
        ("abyss_task", "Silence", "minecraft:sculk_catalyst", 1, 6, ["abyss"],
         [kill("minecraft:warden")], [give("minecraft:golden_apple", 4), levels(15)],
         ["Kill the Warden. Bring friends, strong armor and food."]),
        ("abyss_key", "Echo of the Abyss", "minecraft:echo_shard", 2, 6, ["abyss"],
         [era(8)], [levels(10)],
         ["Feed the Echo of the Abyss. Era 8 opens the Expanse, the highest layer."]),
        ("expanse", "The Expanse", "minecraft:end_stone", 0, 7, ["abyss_key"],
         [enter("skyfall:expanse")], [levels(6)],
         ["End islands with chorus trees and endermen. The last layer.",
          "The vault is at x 0, y 120, z -240. The Obsidilith guards it."]),
        ("expanse_task", "Obsidilith", "bosses_of_mass_destruction:obsidian_heart", 1, 7, ["expanse"],
         [kill("bosses_of_mass_destruction:obsidilith")], [levels(20)],
         ["Kill the Obsidilith. Then the Void Star comes into the vault chest."]),
        ("expanse_key", "Skyfall", "minecraft:nether_star", 2, 7, ["expanse_task"],
         [era(9)], [give("minecraft:diamond_block", 2), give("minecraft:elytra"), levels(20)],
         ["Feed the Void Star. The block grows into era 9 and gives a bit of each era.",
          "You finished TC's Skyfall."]),
    ],
    "Arms and Classes": [
        # Start, runes and spells
        ("path", "Choose a Path", "minecraft:iron_sword", 0, 4, [], [check()],
         [levels(2)],
         ["# Six classes",
          "- **Wizard:** fire, frost and arcane spells",
          "- **Priest:** heals and shields friends",
          "- **Paladin:** a holy tank with a shield",
          "- **Rogue:** stealth and fast daggers",
          "- **Warrior:** big axes and battle shouts",
          "- **Archer:** bows, crossbows and skills",
          "---",
          "A class weapon gives its spells. Class armor adds spell power.",
          "You can take one class or many. Each line ends in netherite."]),
        ("altar", "Rune Crafting", "runes:crafting_altar", 1, 2, ["path"],
         [item("runes:crafting_altar")], [give("runes:small_rune_pouch")],
         ["Wizard, priest and paladin spells use runes.",
          "Make runes from a stone material and a reagent:",
          "- **Arcane:** amethyst shard, ender pearl",
          "- **Fire:** coal, gunpowder, blaze powder",
          "- **Frost:** snowball, ice",
          "- **Healing:** gold nugget, gold ingot, honeycomb",
          "The altar makes four times more runes than a crafting table.",
          "A rune pouch holds your runes."]),
        ("binding", "Spell Binding", "spell_engine:spell_binding", 1, 6, ["path"],
         [item("spell_engine:spell_binding")], [give("minecraft:lapis_lazuli", 16), levels(3)],
         ["Use the Spell Binding Table to make and fill spell books.",
          "A spell book gives your class more spells. Each spell costs levels.",
          "Put spells in the spell hotbar and cast them with the number keys."]),
        ("traders", "Class Traders", "rogues:arms_workbench", 0, 6, ["path"], [check()],
         [give("minecraft:emerald", 8)],
         ["Some villagers sell class gear:",
          "- **Arms Dealer:** Arms Station",
          "- **Archery Artisan:** Archery Artisan Table",
          "- **Monk:** Monk Workbench",
          "Put the workbench near a villager without a job."]),
        # Wizard
        ("wizard", "Wizard", "wizards:wand_novice", 2, 1, ["path"],
         [item("wizards:wand_novice")], [give("runes:arcane_stone", 16), levels(3)],
         ["A stick and coal make the Novice Wand. Its spell uses arcane runes."]),
        ("wiz_robes", "Apprentice Robes", "wizards:wizard_robe_chest", 3, 1, ["wizard"],
         [item("wizards:wizard_robe_head"), item("wizards:wizard_robe_chest"),
          item("wizards:wizard_robe_legs"), item("wizards:wizard_robe_feet")],
         [levels(5)],
         ["Lapis and wool make the wizard robes. They add spell power."]),
        ("fire_mage", "Fire Mage", "wizards:staff_fire", 4, 0, ["wiz_robes"],
         [item("wizards:staff_fire"), item("wizards:fire_robe_chest")],
         [give("runes:fire_stone", 32), levels(5)],
         ["Fire spells burn over time. The Fire Staff needs blaze powder and nether bricks."]),
        ("frost_mage", "Frost Mage", "wizards:staff_frost", 4, 1, ["wiz_robes"],
         [item("wizards:staff_frost"), item("wizards:frost_robe_chest")],
         [give("runes:frost_stone", 32), levels(5)],
         ["Frost spells slow and freeze your enemies."]),
        ("arcane_mage", "Arcane Mage", "wizards:staff_arcane", 4, 2, ["wiz_robes"],
         [item("wizards:staff_arcane"), item("wizards:arcane_robe_chest")],
         [give("runes:arcane_stone", 32), levels(5)],
         ["Arcane spells are fast missiles and blinks. Ender pearls make the arcane robes."]),
        ("fire_master", "Master of Fire", "wizards:staff_netherite_fire", 5, 0, ["fire_mage"],
         [item("wizards:staff_netherite_fire"), item("wizards:netherite_fire_robe_chest")],
         [levels(12)], ["Upgrade the staff and the robes at a smithing table."]),
        ("frost_master", "Master of Frost", "wizards:staff_netherite_frost", 5, 1, ["frost_mage"],
         [item("wizards:staff_netherite_frost"), item("wizards:netherite_frost_robe_chest")],
         [levels(12)], []),
        ("arcane_master", "Master of Arcana", "wizards:staff_netherite_arcane", 5, 2, ["arcane_mage"],
         [item("wizards:staff_netherite_arcane"), item("wizards:netherite_arcane_robe_chest")],
         [levels(12)], []),
        ("spell_duel", "Duel of Spells", "minecraft:totem_of_undying", 6, 1, ["wiz_robes"],
         [kill("minecraft:evoker")], [give("minecraft:experience_bottle", 16)],
         ["Beat an evoker at its own game. Find one in a woodland mansion or a raid."]),
        # Priest
        ("priest", "Priest", "paladins:holy_wand", 2, 4, ["path"],
         [item("paladins:holy_wand")], [give("runes:healing_stone", 16), levels(3)],
         ["Iron and gold make the Holy Wand. Its spells heal and use healing runes."]),
        ("priest_robes", "Vestments", "paladins:priest_robe_chest", 3, 4, ["priest"],
         [item("paladins:priest_robe_head"), item("paladins:priest_robe_chest"),
          item("paladins:priest_robe_legs"), item("paladins:priest_robe_feet")],
         [levels(5)], ["Chains and wool make the priest robes."]),
        ("holy_staff", "Holy Staff", "paladins:holy_staff", 4, 4, ["priest_robes"],
         [item("paladins:holy_staff")], [give("runes:healing_stone", 32), levels(5)],
         ["A staff heals your friends from far away."]),
        ("prior", "Prior", "paladins:prior_robe_chest", 5, 4, ["holy_staff"],
         [item("paladins:prior_robe_chest"), item("paladins:diamond_holy_staff")],
         [give("minecraft:golden_apple", 2), levels(8)],
         ["The prior robes need ghast tears from the Nether."]),
        ("priest_master", "High Priest", "paladins:netherite_holy_staff", 6, 4, ["prior"],
         [item("paladins:netherite_holy_staff"), item("paladins:netherite_prior_robe_chest")],
         [levels(12)], []),
        # Paladin
        ("paladin", "Paladin", "paladins:iron_kite_shield", 2, 5, ["path"],
         [item("paladins:iron_kite_shield")], [give("runes:healing_stone", 16), levels(3)],
         ["A kite shield blocks hits and gives the paladin spells."]),
        ("paladin_armor", "Shining Armor", "paladins:paladin_armor_chest", 3, 5, ["paladin"],
         [item("paladins:paladin_armor_head"), item("paladins:paladin_armor_chest"),
          item("paladins:paladin_armor_legs"), item("paladins:paladin_armor_feet")],
         [levels(5)], ["Iron and copper make the paladin armor."]),
        ("hammer", "Hammer Time", "paladins:iron_great_hammer", 4, 5, ["paladin_armor"],
         [item("paladins:iron_great_hammer")], [levels(5)],
         ["A great hammer hits all enemies in front of you."]),
        ("crusader", "Crusader", "paladins:crusader_armor_chest", 5, 5, ["hammer"],
         [item("paladins:crusader_armor_head"), item("paladins:crusader_armor_chest"),
          item("paladins:crusader_armor_legs"), item("paladins:crusader_armor_feet")],
         [give("minecraft:golden_apple", 2), levels(8)],
         ["The crusader armor needs ghast tears from the Nether."]),
        ("paladin_master", "Holy Bulwark", "paladins:netherite_kite_shield", 6, 5, ["crusader"],
         [item("paladins:netherite_kite_shield"), item("paladins:netherite_crusader_armor_chest")],
         [levels(12)], []),
        ("undead", "Turn the Undead", "minecraft:zombie_head", 7, 5, ["paladin_armor"],
         [kill("minecraft:zombie", 30), kill("minecraft:skeleton", 30)],
         [give("minecraft:golden_carrot", 16)], ["Holy damage is strong against the undead."]),
        # Rogue
        ("rogue", "Rogue", "rogues:iron_dagger", 2, 6, ["path"],
         [item("rogues:iron_dagger")], [give("minecraft:golden_carrot", 8), levels(3)],
         ["Daggers are fast. Rogue spells hide you and hit from behind."]),
        ("rogue_armor", "Light Feet", "rogues:rogue_armor_chest", 3, 6, ["rogue"],
         [item("rogues:rogue_armor_head"), item("rogues:rogue_armor_chest"),
          item("rogues:rogue_armor_legs"), item("rogues:rogue_armor_feet")],
         [levels(5)], ["Leather and wool make the rogue armor."]),
        ("assassin", "Assassin", "rogues:assassin_armor_chest", 4, 6, ["rogue_armor"],
         [item("rogues:assassin_armor_head"), item("rogues:assassin_armor_chest"),
          item("rogues:assassin_armor_legs"), item("rogues:assassin_armor_feet"),
          item("rogues:diamond_dagger")],
         [levels(8)], ["Rabbit hide, ink and gold make the assassin armor."]),
        ("contract", "The Contract", "minecraft:crossbow", 5, 6, ["assassin"],
         [kill("minecraft:pillager", 15)], [give("minecraft:emerald", 16)],
         ["Clear a pillager outpost without a sound."]),
        ("rogue_master", "Shadow Master", "rogues:netherite_dagger", 6, 6, ["assassin"],
         [item("rogues:netherite_dagger"), item("rogues:netherite_assassin_armor_chest")],
         [levels(12)], []),
        # Warrior
        ("warrior", "Warrior", "rogues:iron_double_axe", 2, 7, ["path"],
         [item("rogues:iron_double_axe")], [give("minecraft:cooked_beef", 16), levels(3)],
         ["A double axe hits hard. Warrior spells shout and charge."]),
        ("warrior_armor", "Iron Wall", "rogues:warrior_armor_chest", 3, 7, ["warrior"],
         [item("rogues:warrior_armor_head"), item("rogues:warrior_armor_chest"),
          item("rogues:warrior_armor_legs"), item("rogues:warrior_armor_feet")],
         [levels(5)], ["Iron, leather and string make the warrior armor."]),
        ("glaive", "Long Reach", "rogues:iron_glaive", 4, 7, ["warrior_armor"],
         [item("rogues:iron_glaive")], [levels(5)],
         ["A glaive hits from farther away. Better Combat gives each weapon its own combo."]),
        ("berserker", "Berserker", "rogues:berserker_armor_chest", 5, 7, ["glaive"],
         [item("rogues:berserker_armor_head"), item("rogues:berserker_armor_chest"),
          item("rogues:berserker_armor_legs"), item("rogues:berserker_armor_feet")],
         [levels(8)], ["The berserker armor needs netherite scrap."]),
        ("ravager", "Beast Slayer", "minecraft:saddle", 6, 7, ["glaive"],
         [kill("minecraft:ravager")], [give("minecraft:golden_apple", 2)],
         ["Kill a ravager. Ravagers come with raids."]),
        ("warrior_master", "Warlord", "rogues:netherite_double_axe", 6, 8, ["berserker"],
         [item("rogues:netherite_double_axe"), item("rogues:netherite_berserker_armor_chest")],
         [levels(12)], []),
        # Archer
        ("archer", "Archer", "archers:composite_longbow", 2, 9, ["path"],
         [item("archers:composite_longbow")], [give("minecraft:arrow", 64), levels(3)],
         ["Bone, sticks and string make the Composite Longbow."]),
        ("archer_armor", "Hunter's Garb", "archers:archer_armor_chest", 3, 9, ["archer"],
         [item("archers:archer_armor_head"), item("archers:archer_armor_chest"),
          item("archers:archer_armor_legs"), item("archers:archer_armor_feet"),
          item("archers:small_quiver")],
         [give("minecraft:arrow", 64), levels(5)],
         ["Leather and chains make the archer armor. A quiver holds your arrows."]),
        ("ranger", "Ranger", "archers:ranger_armor_chest", 4, 9, ["archer_armor"],
         [item("archers:ranger_armor_chest"), item("archers:royal_longbow")],
         [give("minecraft:spectral_arrow", 32), levels(8)],
         ["The ranger armor needs turtle scutes. The Royal Longbow needs diamonds."]),
        ("sky_hunter", "Sky Hunter", "minecraft:phantom_membrane", 5, 9, ["ranger"],
         [kill("minecraft:phantom", 10)], [give("minecraft:experience_bottle", 16)],
         ["Shoot down phantoms at night."]),
        ("archer_master", "Deadeye", "archers:netherite_longbow", 6, 9, ["ranger"],
         [item("archers:netherite_longbow"), item("archers:netherite_ranger_armor_chest")],
         [levels(12)], []),
        # Weapons, combat and jewelry
        ("roll", "Dodge Roll", "minecraft:feather", 1, 11, ["path"], [check()], [levels(2)],
         ["Press R to roll out of danger. A roll uses one charge, and charges refill over time.",
          "Hold attack to keep a Better Combat combo going."]),
        ("blade", "Sharp Collection", "simplyswords:iron_longsword", 2, 11, ["path"],
         [item("simplyswords:iron_longsword")], [levels(3)],
         ["Simply Swords has about 100 weapons. Rare unique weapons with special powers are in chests."]),
        ("jeweler", "Jeweler", "jewelry:jewelers_kit", 2, 12, ["path"],
         [item("jewelry:jewelers_kit")], [levels(3)],
         ["Rings and necklaces add stats. Look for gems in the layers and in chests."]),
        ("ring", "Bling", "jewelry:gold_ring", 3, 12, ["jeweler"],
         [item("jewelry:gold_ring")], [levels(3)], []),
        ("gem_ring", "Set in Stone", "jewelry:ruby_ring", 4, 12, ["ring"],
         [item("jewelry:ruby_ring")], [levels(5)],
         ["A ruby ring adds attack damage. Each gem gives a different stat."]),
        ("netherite_ring", "Heavy Bling", "jewelry:netherite_ruby_ring", 5, 12, ["gem_ring"],
         [item("jewelry:netherite_ruby_ring")], [levels(10)], []),
    ],
}


def quest_json(chapter, quest):
    (_, title, icon, x, y, deps, tasks, rewards, text) = quest
    right = max(q[3] for q in CHAPTERS[chapter])
    bottom = max(q[4] for q in CHAPTERS[chapter])
    shift = -MARGIN - HALF
    position = [(x - right) * STEP + shift, (y - bottom) * STEP + shift]
    return {
        "display": {
            "icon": {"type": "heracles:item", "item": {"id": icon}},
            "title": json.dumps(title),
            "description": text,
            "groups": {chapter: {"position": position}},
        },
        "settings": {"unlockNotification": True},
        "dependencies": deps,
        "tasks": {f"task{i}": t for i, t in enumerate(tasks)},
        "rewards": {f"reward{i}": r for i, r in enumerate(rewards)},
    }


def quest_files():
    """Return {path under config/heracles: bytes}."""
    files = {"groups.txt": ("\n".join(CHAPTERS) + "\n").encode()}
    ids = set()
    for chapter, quests in CHAPTERS.items():
        folder = "".join(c for c in chapter.lower() if c.isalnum())
        for quest in quests:
            if quest[0] in ids:
                raise SystemExit(f"Two quests have the ID {quest[0]}")
            ids.add(quest[0])
            files[f"quests/{folder}/{quest[0]}.json"] = (
                json.dumps(quest_json(chapter, quest), indent=2) + "\n").encode()
    for chapter, quests in CHAPTERS.items():
        cells = [(q[3], q[4]) for q in quests]
        if len(cells) != len(set(cells)):
            raise SystemExit(f"Two quests in {chapter} have the same position")
        for quest in quests:
            for line in quest[8]:
                # Heracles reads "--" as italic and "__" as underline. A line
                # of "---" alone is a rule.
                if line.strip() != "---" and ("--" in line or "__" in line):
                    raise SystemExit(f"{quest[0]}: '--' or '__' in {line!r}")
    for quests in CHAPTERS.values():
        for quest in quests:
            for dep in quest[5]:
                if dep not in ids:
                    raise SystemExit(f"{quest[0]} needs {dep}, which is not a quest")
    return files
