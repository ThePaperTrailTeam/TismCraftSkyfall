"""Helpers for build-pack.py: downloads and the output folder."""
import pathlib
import urllib.request

DIST = pathlib.Path(__file__).parent.parent / "dist"


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "tismcraft-skyfall/1.0"})
    return urllib.request.urlopen(request).read()


CACHE = DIST / "cache"
VANILLA = "1.21.1"


def cached(url, name):
    """Download `url` into the cache folder one time. Return the bytes."""
    target = CACHE / name
    if not target.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        target.write_bytes(get(url))
    return target.read_bytes()


def vanilla_data(path):
    """Return the file `path` (for example data/minecraft/...) of the vanilla server."""
    import io
    import json
    import zipfile
    manifest = json.loads(get("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
    url = next(v["url"] for v in manifest["versions"] if v["id"] == VANILLA)
    server = json.loads(get(url))["downloads"]["server"]["url"]
    bundle = zipfile.ZipFile(io.BytesIO(cached(server, f"server-{VANILLA}.jar")))
    inner = zipfile.ZipFile(io.BytesIO(bundle.read(f"META-INF/versions/{VANILLA}/server-{VANILLA}.jar")))
    return inner.read(path)
