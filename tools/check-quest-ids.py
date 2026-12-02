"""Check that each ID in the questline exists in the pack.

Usage: python3 tools/check-quest-ids.py <pack.mrpack> <cache folder>

The script downloads each mod jar of the pack and the vanilla client jar
into the cache folder. It collects the item, entity, structure, biome and
dimension IDs from them, and the dimension and advancement IDs from the
data packs in the overrides of the pack. Then it checks each ID that
pack/quests.py uses.
It exits with status 1 if an ID is missing.
"""
import io
import json
import pathlib
import re
import sys
import urllib.request
import zipfile

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "pack"))
import quests  # noqa: E402

UA = {"User-Agent": "tismcraft-skyfall/1.0"}
VANILLA = "1.21.1"


def fetch(url, target):
    if not target.exists():
        target.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300).read())
    return target


def vanilla_jar(cache):
    manifest = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json", headers=UA)).read())
    url = next(v["url"] for v in manifest["versions"] if v["id"] == VANILLA)
    client = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read())
    return fetch(client["downloads"]["client"]["url"], cache / f"minecraft-{VANILLA}.jar")


def collect(jar, ids):
    """Add the IDs in `jar` (and in the jars inside it) to `ids`."""
    zf = zipfile.ZipFile(jar) if not isinstance(jar, zipfile.ZipFile) else jar
    for name in zf.namelist():
        if name.endswith(".jar"):
            try:
                collect(zipfile.ZipFile(io.BytesIO(zf.read(name))), ids)
            except zipfile.BadZipFile:
                pass
            continue
        m = re.match(r"assets/([^/]+)/models/item/(.+)\.json$", name)
        if m:
            ids["item"].add(f"{m[1]}:{m[2]}")
        m = re.match(r"assets/([^/]+)/lang/en_us\.json$", name)
        if m:
            try:
                lang = json.loads(zf.read(name))
            except ValueError:
                continue
            for key in lang:
                k = re.match(r"(item|block|entity)\.([a-z0-9_.-]+)\.([a-z0-9_/]+)$", key)
                if k:
                    ids["entity" if k[1] == "entity" else "item"].add(f"{k[2]}:{k[3]}")
        m = re.match(r"data/([^/]+)/(worldgen/structure|worldgen/biome|dimension|advancement)/(.+)\.json$", name)
        if m:
            kind = {"worldgen/structure": "structure", "worldgen/biome": "biome",
                    "dimension": "dimension", "advancement": "advancement"}[m[2]]
            ids[kind].add(f"{m[1]}:{m[3]}")
        m = re.match(r"data/([^/]+)/tags/(item|items|worldgen/structure|worldgen/biome)/(.+)\.json$", name)
        if m:
            kind = {"item": "item", "items": "item", "worldgen/structure": "structure",
                    "worldgen/biome": "biome"}[m[2]]
            ids[kind].add(f"#{m[1]}:{m[3]}")


def wanted():
    """Yield (kind, id, quest) for each ID in the questline."""
    for chapter, entries in quests.CHAPTERS.items():
        for q in entries:
            qid, icon, tasks, rewards = q[0], q[2], q[6], q[7]
            yield "item", icon, qid
            for t in tasks:
                kind = t["type"].split(":")[1]
                if kind == "item":
                    yield "item", t["item"], qid
                elif kind == "kill_entity":
                    yield "entity", t["entity"]["type"], qid
                elif kind == "changed_dimension":
                    yield "dimension", t["to"], qid
                elif kind == "structure":
                    yield "structure", t["structures"], qid
                elif kind == "biome":
                    yield "biome", t["biomes"], qid
                elif kind == "advancement":
                    for advancement in t["advancements"]:
                        yield "advancement", advancement, qid
            for r in rewards:
                if r["type"] == "heracles:item":
                    yield "item", r["item"]["id"], qid


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cache = pathlib.Path(sys.argv[2])
    cache.mkdir(parents=True, exist_ok=True)
    pack = zipfile.ZipFile(sys.argv[1])
    ids = {k: set() for k in ("item", "entity", "structure", "biome", "dimension", "advancement")}
    # The vanilla dimensions are not data files.
    ids["dimension"] |= {"minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"}
    for f in json.loads(pack.read("modrinth.index.json"))["files"]:
        if f["path"].startswith("mods/"):
            collect(fetch(f["downloads"][0], cache / f["path"].split("/")[-1]), ids)
    for name in pack.namelist():
        if name.startswith("overrides/") and name.endswith(".zip"):
            collect(zipfile.ZipFile(io.BytesIO(pack.read(name))), ids)
    collect(vanilla_jar(cache), ids)
    missing = [(k, i, q) for k, i, q in wanted() if i not in ids[k]]
    for kind, i, q in missing:
        print(f"{q}: no {kind} {i}")
    print(f"{sum(1 for _ in wanted())} IDs checked, {len(missing)} missing")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
