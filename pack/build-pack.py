"""Build TC's Skyfall, our oneblock pack on top of Fabulously Optimized.

The build starts from the Fabulously Optimized .mrpack, adds the mods in
MODS with their required libraries and the configs in config/.

Usage:
  python3 build-pack.py mrpack   writes dist/skyfall.tismcraft.<release>.mrpack
  python3 build-pack.py server   writes dist/skyfall.server.json

tools/install-mrpack-server.py reads server.json and installs the server
mods.
"""
import json
import pathlib
import re
import sys
import urllib.parse
import zipfile
import io

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import datapack  # noqa: E402
import packbuild  # noqa: E402
import quests  # noqa: E402

# Change RELEASE for each change to the pack that players must download.
# Add 0.1 for new content, and 1 for a new world or a large change.
RELEASE = "1.1"

GAME_VERSION = "1.21.1"
# Some mods need Fabric Loader 0.20.1 or later. Fabulously Optimized 6.5.0
# sets 0.19.3.
FABRIC_LOADER = "0.20.1"
SOURCE = ("https://cdn.modrinth.com/data/1KVo5zza/versions/N276l2ON/"
          "Fabulously.Optimized-v6.5.0.mrpack")

# Modrinth projects. The build takes the newest Fabric version for
# GAME_VERSION and adds its required libraries.
MODS = [
    # 1. The Skyfall world. Paxi loads the Skyfall data pack (datapack.py)
    # in each world. Sky Void Additions makes all vanilla items
    # obtainable without terrain.
    "paxi", "sky-void-additions",
    "odyssey-quests",  # quests: the questline is in quests.py
    "smuc",  # update checker: see VERSION_URL
    "hailwall",  # kicks a client with another release: see release_marker()
    # 2. Progression and combat
    "bosses-of-mass-destruction", "artifacts", "simply-swords",
    "farmers-delight-refabricated", "travelersbackpack", "waystones",
    # Weapons and playstyles: Better Combat animations, a dodge roll, and
    # four classes (magic, holy, stealth and melee, archery) with gear and
    # spells. Jewelry adds rings and necklaces with stats.
    "better-combat", "combat-roll", "wizards", "paladins-and-priests",
    "rogues-and-warriors", "archers", "jewelry",
    "structure-pool-api",  # the RPG series needs it, but Modrinth does not list it
    # Vanilla+ and quality of life
    "veinminer", "tree-harvester",
    "xaeros-minimap", "xaeros-world-map", "jade", "emi", "appleskin",
    "mouse-tweaks", "universal-graves", "simple-voice-chat",
    # Lootr protects loot chests. Shared Lootr gives all players one
    # inventory in each chest.
    "lootr", "shared-lootr",
    "toms-storage",
    "just-zoom",  # replaces Zoomify, see FO_REMOVE
    # The game turns off chat for some accounts, for example accounts in the
    # UK without age verification. This client mod turns chat on again.
    "no-chat-restrictions",
    # 3. Optimization (Fabulously Optimized has the client side)
    "servercore", "noisium", "vmp-fabric", "scalablelux", "alternate-current",
    # Shaders and resource packs
    "complementary-reimagined", "complementary-unbound", "bsl-shaders",
    "fresh-animations", "fresh-animations-extensions", "better-leaves",
]

FOLDERS = {"mod": "mods", "shader": "shaderpacks", "resourcepack": "resourcepacks"}

# Fabulously Optimized is a client pack. Its files allow the server side,
# but most of them are for the client only. Only these FO files go on the
# server (file name prefixes).
FO_SERVER = ["fabric-api-", "fabric-language-kotlin-", "lithium-fabric-",
             "modernfix-fabric-", "ferritecore-", "cloth-config-",
             "yet_another_config_lib_v3-", "NoChatReports-"]

# Fabulously Optimized files that are not in the pack (file name prefixes).
# Simply Swords 1.70 cancels GameRenderer#getFov on each frame
# (Sweenus/SimplySwords#324). The Zoomify zoom then slows the mouse, but
# the FOV does not change. Just Zoom wraps the full method, so its zoom
# works.
FO_REMOVE = ["zoomify-"]

# Exact versions for some projects (slug: version number), instead of the
# newest one. No mod in the pack needs Moonlight now. If a mod adds it, pin
# "moonlight": "1.21.1-3.8.5": version 3.9.0 has a mixin into a client
# screen, and the dedicated server does not start with it.
PINNED = {}

# Mods that do not go on the server. Konkrete is a library for Just Zoom,
# which is a client mod.
SERVER_EXCLUDE = ["konkrete_"]

# Mods that must be on both sides, whatever Modrinth says. Simply Swords
# needs Simply Tooltips on the server. The RPG series needs Structure Pool
# API on the client.
SERVER_TOO = ["SimplyTooltips-", "structure_pool_api-"]

# Simple Modpack Update Checker reads `version = "..."` from this file. If
# it is not the RELEASE of the pack, the title screen tells the player to
# update. Change version.toml in the same commit as RELEASE.
VERSION_FILE = HERE.parent / "version.toml"
VERSION_URL = ("https://raw.githubusercontent.com/ThePaperTrailTeam/"
               "TismCraftSkyfall/main/version.toml")

NAME = "TC's Skyfall"
RELEASES_URL = "https://github.com/ThePaperTrailTeam/TismCraftSkyfall/releases"
UPDATE_MESSAGE = (f"Your {NAME} pack does not match the server. The server runs "
                  f"release {RELEASE}. Download it from {RELEASES_URL}")
SUMMARY = ("One block in the void. Fall down and climb up through eight "
           "layers, and feed the block to grow it.")

API = "https://api.modrinth.com/v2"


def api(path, **query):
    url = f"{API}/{path}"
    if query:
        url += "?" + urllib.parse.urlencode(query)
    return json.loads(packbuild.get(url))


def newest_version(project, slug, project_type="mod"):
    query = {"game_versions": json.dumps([GAME_VERSION])}
    if project_type == "mod":
        query["loaders"] = '["fabric"]'
    versions = api(f"project/{project}/version", **query)
    if not versions:
        sys.exit(f"{project} has no Fabric version for {GAME_VERSION}")
    if slug in PINNED:
        for version in versions:
            if version["version_number"] == PINNED[slug]:
                return version
        sys.exit(f"{slug} {PINNED[slug]} is not on Modrinth")
    return versions[0]


def project_id(url):
    """Return the Modrinth project ID in a cdn.modrinth.com URL, or None."""
    match = re.match(r"https://cdn\.modrinth\.com/data/([A-Za-z0-9]+)/", url)
    return match.group(1) if match else None


def env_of(project):
    side = {"required": "required", "optional": "optional", "unsupported": "unsupported"}
    return {"client": side.get(project["client_side"], "required"),
            "server": side.get(project["server_side"], "required")}


def add_mods(index):
    """Add MODS and their required libraries. Return the names added."""
    present = {project_id(u) for f in index["files"] for u in f["downloads"]}
    queue = list(MODS)
    added = []
    while queue:
        name = queue.pop(0)
        project = api(f"project/{name}")
        if project["id"] in present:
            continue
        version = newest_version(project["id"], project["slug"], project["project_type"])
        f = [x for x in version["files"] if x["primary"]] or version["files"]
        f = f[0]
        index["files"].append({
            "path": f"{FOLDERS[project['project_type']]}/{f['filename']}",
            "hashes": {"sha1": f["hashes"]["sha1"], "sha512": f["hashes"]["sha512"]},
            "env": ({"client": "required", "server": "unsupported"}
                    if project["project_type"] != "mod"
                    else env_of(project) if name in MODS
                    else {"client": "required", "server": "required"}),
            "downloads": [f["url"]],
            "fileSize": f["size"],
        })
        present.add(project["id"])
        added.append(f"{project['slug']} {version['version_number']}")
        for dep in version["dependencies"]:
            if dep["dependency_type"] == "required" and dep["project_id"] not in present:
                queue.append(dep["project_id"])
    return added


def release_marker():
    """Return (mod ID, jar bytes) of an empty mod that names the release.

    HailWall checks only mod IDs, so the ID holds the release. The server
    requires this ID and kicks a client of another release."""
    mod_id = "tcskyfall_" + RELEASE.replace(".", "_")
    meta = {"schemaVersion": 1, "id": mod_id, "version": RELEASE,
            "name": f"{NAME} {RELEASE}", "environment": "client",
            "description": "Marks the release of the pack for the server check."}
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as jar:
        jar.writestr("fabric.mod.json", json.dumps(meta, indent=2))
    return mod_id, data.getvalue()


def hailwall_config(mod_id):
    """The HailWall config: block the usual cheat mods, require the marker."""
    return json.dumps({
        "mode": "blacklist", "enforce": True, "operatorsBypass": False,
        "requireCompanionMod": True, "verifySignature": True,
        "logModLists": True, "enableAccessLog": True, "accessLogRetentionDays": 5,
        "whitelist": [],
        "blacklist": ["meteor-client", "wurst", "baritone", "xray", "xrayultimate", "freecam"],
        "requiredMods": [mod_id],
        "messageMissingRequired": UPDATE_MESSAGE + ". Missing:",
        "messageNoCompanion": UPDATE_MESSAGE + ".",
    }, indent=2).encode()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("mrpack", "server"):
        sys.exit("Usage: python3 build-pack.py <mrpack | server>")
    original = zipfile.ZipFile(io.BytesIO(packbuild.get(SOURCE)))
    index = json.loads(original.read("modrinth.index.json"))
    index["files"] = [f for f in index["files"]
                      if not any(f["path"].startswith("mods/" + p) for p in FO_REMOVE)]
    fo_files = {f["path"] for f in index["files"]}
    added = add_mods(index)
    index["dependencies"]["fabric-loader"] = FABRIC_LOADER
    for f in index["files"]:
        if any(f["path"].startswith("mods/" + p) for p in SERVER_TOO):
            f["env"] = {"client": "required", "server": "required"}
    packbuild.DIST.mkdir(exist_ok=True)

    if sys.argv[1] == "server":
        files = [{"path": f["path"], "sha512": f["hashes"]["sha512"], "url": f["downloads"][0]}
                 for f in index["files"]
                 if f["path"].startswith("mods/")
                 and f.get("env", {}).get("server", "required") != "unsupported"
                 and not any(f["path"].startswith("mods/" + p) for p in SERVER_EXCLUDE)
                 and (f["path"] not in fo_files
                      or any(f["path"].startswith("mods/" + p) for p in FO_SERVER))]
        output = packbuild.DIST / "skyfall.server.json"
        output.write_text(json.dumps({"dependencies": index["dependencies"],
                                      "files": files,
                                      "overrides": ["overrides/config/"]}, indent=2))
        print(f"{output}: {len(files)} server mods")
        return

    version = f"skyfall.tismcraft.{RELEASE}"
    index.update(versionId=version, name=NAME, summary=SUMMARY)
    replaced = {}
    configs = HERE / "config"
    for p in (sorted(configs.rglob("*")) if configs.is_dir() else []):
        if p.is_file():
            replaced[f"overrides/config/{p.relative_to(configs).as_posix()}"] = p.read_bytes()
    # Paxi loads the data packs in config/paxi/datapacks/ in each world.
    replaced["overrides/config/paxi/datapacks/skyfall.zip"] = datapack.zip_bytes()
    for path, data in quests.quest_files().items():
        replaced[f"overrides/config/heracles/{path}"] = data
    latest = VERSION_FILE.read_text().strip()
    if latest != f'version = "{RELEASE}"':
        sys.exit(f"{VERSION_FILE.name} says {latest!r}, but RELEASE is {RELEASE}")
    replaced["overrides/config/simple-modpack-update-checker.json"] = json.dumps(
        {"configVersion": 2, "localVersion": RELEASE, "identifier": VERSION_URL},
        indent=2).encode()
    mod_id, marker = release_marker()
    replaced[f"overrides/mods/{mod_id}.jar"] = marker
    replaced["overrides/config/hailwall.json"] = hailwall_config(mod_id)
    # The Modrinth App and Prism Launcher use overrides/icon.png as the
    # instance icon.
    replaced["overrides/icon.png"] = (HERE / "pack-icon.png").read_bytes()
    output = packbuild.DIST / f"{version}.mrpack"
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as zipped:
        zipped.writestr("modrinth.index.json", json.dumps(index, indent=2))
        for item in original.infolist():
            if item.filename.startswith("overrides/") and item.filename not in replaced:
                zipped.writestr(item, original.read(item))
        for path, data in replaced.items():
            zipped.writestr(path, data)
    print(f"{output}: {len(index['files'])} files, {len(added)} added:")
    print("  " + "\n  ".join(added))


if __name__ == "__main__":
    main()
