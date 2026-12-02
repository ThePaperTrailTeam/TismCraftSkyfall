<div align="center">

<img src="assets/brand/banner.png" alt="TC's Skyfall, a pixel art hourglass: a grass block in a bright sky at the top, and its bits that fall into a dark sky with a small island at the bottom" width="760">

### One block. Eight layers. Fall down, climb up.

_A Fabric modpack for Minecraft 1.21.1, built on Fabulously Optimized_

**A oneblock world for friends, with a world below and above the block.**
All players share one block in the void. Break it, and it grows again.
Fall off the island into the layers below, climb into the layers above,
and bring back the key of each layer. Feed the key to the block, and the
block grows into the next era.

| 104 | 146 | 1 | 8 | 9 | 4 | 3 |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| mods | quests | block | layers | eras | classes | shaders |

![Minecraft](https://img.shields.io/badge/minecraft-1.21.1-5b8c32?style=for-the-badge)
![Fabric](https://img.shields.io/badge/fabric-0.20.1-dbd0b4?style=for-the-badge)
![Java](https://img.shields.io/badge/java-21-e76f00?style=for-the-badge&logo=openjdk&logoColor=ffffff)
![Fabulously Optimized](https://img.shields.io/badge/base-fabulously_optimized_6.5.0-3c8de6?style=for-the-badge)
[![Release](https://img.shields.io/github/v/release/ThePaperTrailTeam/TismCraftSkyfall?style=for-the-badge&label=release&color=16181c)](https://github.com/ThePaperTrailTeam/TismCraftSkyfall/releases/latest)
[![All rights reserved](https://img.shields.io/badge/all_rights_reserved-3a3f47?style=for-the-badge)](LICENSE)

<p align="center">
  <a href="#overview"><b>Overview</b></a> |
  <a href="#install"><b>Install</b></a> |
  <a href="#the-layers"><b>Layers</b></a> |
  <a href="#quests"><b>Quests</b></a> |
  <a href="#mods"><b>Mods</b></a> |
  <a href="#keys"><b>Keys</b></a> |
  <a href="#server"><b>Server</b></a> |
  <a href="#build"><b>Build</b></a>
</p>

</div>

---

## Overview

TC's Skyfall has three parts:

1. **The block.** You start on one grass block at x 0, y 100, z 0, in an
   empty world. When a player breaks the block, it grows again on the next
   tick. All players share it. The current era sets what it grows into:
   blocks, ores, loot and mobs.
2. **The layers.** Four layers are below the island and four are above
   it. Each layer is a world of floating islands with its own blocks,
   biome and mobs. Fall out of the bottom of a layer to come into the
   layer below. Climb past the top to come into the layer above.
3. **The eras.** Each layer has a vault with a key. Throw the key onto the
   block. The block grows into the next era, a new layer opens, and a
   helper block comes next to the block.

The pack keeps the classes, weapons and quality of life of TC's Farlands.
Fabulously Optimized keeps it fast.

## Install

1. Download `skyfall.tismcraft.<release>.mrpack` from the
   [latest release](https://github.com/ThePaperTrailTeam/TismCraftSkyfall/releases/latest).
2. Open it in the [Modrinth App](https://modrinth.com/app) (+, Open file)
   or in [Prism Launcher](https://prismlauncher.org) (Add Instance, Import).
3. Give the instance 6 GB of memory.
4. Start the game, and make a new world. Each new world is a Skyfall world.

The shaders are in the pack but off. Turn one on in Options, Video
Settings, Shader Packs.

## The layers

| Level | Layer | What is there | Vault guards | Key |
|:---:|---|---|---|---|
| 4 | The Expanse | End islands, chorus trees, endermen | The Obsidilith (boss) | Void Star |
| 3 | Stormreach | Windswept islands high in the sky | Breezes | Storm Core |
| 2 | Cloudsea | Islands of snow and calcite | Strays | Updraft Feather |
| 1 | Canopy | Jungle islands | Skeletons | Heartwood |
| 0 | The Island | The block | | |
| -1 | The Hollows | Dark islands of stone and moss, with ores | Cave spiders | Deep Ore |
| -2 | Sunken Reach | A sea with no floor | Drowned | Tide Pearl |
| -3 | Ashfall | Nether islands with crimson forests | Blazes | Ember Heart |
| -4 | The Abyss | Islands of sculk and deepslate | Sculk shriekers and the Warden | Echo of the Abyss |

- **Fall:** a player who falls below y -8 comes into the top of the layer
  below, at the same x and z, with Slow Falling.
- **Climb:** a player who climbs above y 220 on the island, or above y 280
  in a layer, comes onto the landing pad of the layer above, at x 0, z 0.
- **The island:** a player who comes into the island lands on the block.
- **Closed layers:** a closed layer sends the player back.

The layers open in this order, one for each era: the Hollows (after 150
breaks of the block), Canopy, Sunken Reach, Cloudsea, Ashfall, Stormreach,
the Abyss and the Expanse. Each vault is 240 blocks from the landing pad,
at y 120, under a pillar of light. Type `/trigger sf_info` in game to see
the era, the next key and the place of its vault.

| Era | Name | The block gives | Helper block |
|:---:|---|---|---|
| 1 | Dawn | Grass, dirt, oak, stone, coal, iron, farm animals | |
| 2 | Verdant | Many woods, moss, ores, melons, the first monsters | Logs |
| 3 | Tidal | Sand, prismarine, sponges, drowned, sea loot | Water cauldron |
| 4 | Windswept | Snow, ice, stones, emeralds, strays, goats | Sand, gravel and clay |
| 5 | Infernal | Nether blocks and ores, piglins, Nether loot | Lava cauldron |
| 6 | Tempest | Tuff, deepslate ores, amethyst, breezes, trial loot | Ores |
| 7 | Sculk | Sculk, ancient debris, crying obsidian, ancient city loot | Nether blocks |
| 8 | Void | End stone, purpur, chorus, shulkers, End city loot | End blocks |
| 9 | Skyfall | A bit of each era, with diamond blocks | Rare blocks |

## Quests

Press U, or use the Odyssey Quests button in the inventory, to open the
quest book. The questline has 146 quests in 13 chapters. It tells the
story of the fall: the world fell apart, and only the block stayed. Each
layer holds a lost part of the world.

| Chapter | What you do |
|---|---|
| Guide | 15 pages about the story, the block, the layers, the keys, the helper blocks, updates and the systems of the pack |
| Dawn | Wood, a floor, the first night, stone tools, a farm, iron, a bed, and the first fall into the Hollows |
| Island Life | The helper blocks, a storage network, a backpack, water and lava wells, a cobblestone generator, cooking, waystones and enchanting |
| The Hollows, Canopy, Sunken Reach, Cloudsea, Ashfall, Stormreach, The Abyss, The Expanse | One chapter for each layer: go into it and read its part of the story, do its tasks, fight the guards of its vault, and feed its key to the block |
| After the Fall | The Wither, a beacon, netherite gear and a hoard of diamond blocks |
| Arms and Classes | Runes, spell binding, class traders, and a line for each class from the first weapon to netherite gear; dodge roll, Simply Swords and jewelry |

`pack/quests.py` holds the questline. The quests of the keys use the
advancements `skyfall:era/<number>` of the data pack, so all players see
the progress of the shared block. `tools/check-quest-ids.py` checks that
each item, mob, dimension and advancement in the questline exists in the
pack.

## Mods

### The Skyfall world

| Mod | What it does |
|---|---|
| The Skyfall data pack | The block, the eras, the eight layers, the vaults and the keys. `pack/datapack.py` makes it |
| Paxi | Loads the Skyfall data pack in each world |
| Sky Void Additions | Makes all vanilla items obtainable without terrain |
| Odyssey Quests | The quest book with the questline |
| Simple Modpack Update Checker | Tells you on the title screen when a new release is out |
| HailWall | The server kicks a client with another release of the pack, or with a cheat mod |

### Optimization

| Mod | What it does |
|---|---|
| Fabulously Optimized 6.5.0 | The base pack: Sodium, Lithium, ModernFix, FerriteCore, Entity Culling, More Culling, ImmediatelyFast, Iris, Dynamic FPS |
| ServerCore | Lowers the view distance and mob caps when the server is under load |
| Noisium | Faster terrain generation |
| VMP | Better performance with many players |
| ScalableLux | Faster lighting |
| Alternate Current | Faster redstone |

### Progression

| Mod | What it does |
|---|---|
| Bosses of Mass Destruction | The Obsidilith guards the last vault |
| Artifacts | Rare items with effects |
| Farmer's Delight | Cooking and crops |
| Waystones | Fast travel between stones |
| Travelers Backpack | A backpack with tanks and tools |

### Weapons and playstyles

| Mod | What it does |
|---|---|
| Better Combat | Weapon swing animations and combos |
| Combat Roll | A dodge roll |
| Simply Swords | About 100 weapons |
| Wizards | Fire, frost and arcane magic |
| Paladins and Priests | A holy tank and a healer |
| Rogues and Warriors | Stealth, daggers, double axes |
| Archers | Bows and crossbows with skills |
| Jewelry | Rings and necklaces with stats |

### Vanilla+ and multiplayer

| Mod | What it does |
|---|---|
| Tom's Simple Storage | A storage network in vanilla style |
| Lootr and Shared Lootr | All players share one inventory in each loot barrel |
| VeinMiner | Mine a whole ore vein at once |
| Tree Harvester | Cut a whole tree at once |
| Xaero's Minimap and World Map | Maps and waypoints |
| Jade, EMI, AppleSkin | What you look at, recipes, food values |
| Just Zoom | Zoom with C |
| No Chat Restrictions | Turns chat on for restricted accounts |
| Universal Graves | Your items stay in a grave when you die |
| Mouse Tweaks | Faster inventory work |
| Simple Voice Chat | Talk to players near you |

### Shaders and resource packs

| Pack | Notes |
|---|---|
| Complementary Reimagined | Shader |
| Complementary Unbound | Shader |
| BSL | Shader |
| Fresh Animations and its extensions | On by default. Mobs move with more life |
| Better Leaves | On by default. Bushy leaves |

### Not in the pack

| Mod | Why |
|---|---|
| Terrain and structure mods | The world is empty, so they have nothing to do |
| Distant Horizons | The layers have no far terrain to show |
| Ex Nihilo, Botania | They have no Fabric version for 1.21.1 |

## Keys

The pack moves the keys that two mods share. These are the defaults on
the first start. Change them in Options, Controls.

| Key | Action |
|---|---|
| U | Quest book |
| C | Zoom |
| B | Travelers Backpack |
| K | Tom's Storage terminal |
| J | New Xaero waypoint |
| ; | Xaero waypoint list |
| M | Xaero world map |
| I | Mute voice chat |
| V | Voice chat menu (set push to talk there) |
| R | Combat roll |
| \ | Enlarge the minimap |

## Server

- Voice chat uses UDP port 24454.
- `pack/server-icon.png` is the server icon. Copy it into the server folder.
- The server gets the data pack from `config/paxi/datapacks/skyfall.zip`.
  Install the pack before the first start of the world, because the data
  pack makes the Overworld empty.
- The vault of the Expanse keeps one chunk loaded until the Obsidilith is
  dead.
- The pack has Just Zoom, not the Zoomify of Fabulously Optimized.
  Simply Swords 1.70 cancels the FOV method of the game on each frame
  (Sweenus/SimplySwords#324). Zoomify then slows the mouse, but the view
  does not zoom.

## Updates

The pack has Simple Modpack Update Checker. The title screen tells a
player to update when `version.toml` in this repository is not the
release of the pack. The build stops if `version.toml` and `RELEASE` in
`pack/build-pack.py` do not agree. Change them in the same commit.

HailWall checks the mods of each player who joins. The pack has an empty
mod with the ID `tcskyfall_<release>` (for example `tcskyfall_1_2`). The
server requires this ID, so a player with another release cannot join. The
kick message tells the player to download the release of the server.
`config/hailwall.json` comes from the pack, so install the same release on
the server.

## Build

The pack is a script, not a list of files. It starts from Fabulously
Optimized, adds the mods in `MODS` with their libraries from Modrinth,
makes the data pack and the questline, and writes the pack:

```bash
python3 pack/build-pack.py mrpack
```

The server file list, and the install of it in a server folder:

```bash
python3 pack/build-pack.py server
```

```bash
python3 tools/install-mrpack-server.py dist/skyfall.server.json dist/skyfall.tismcraft.<release>.mrpack <server folder>
```

The test starts a dedicated server with the pack in a new world. It checks
the block, the layers, the moves, the vaults and each era:

```bash
python3 tools/test-server.py dist/skyfall.server.json dist/skyfall.tismcraft.<release>.mrpack dist/test/server
```

The art:

```bash
python3 tools/draw-art.py dist/art
```
