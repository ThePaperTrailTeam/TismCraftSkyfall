"""Install the server files of a Modrinth pack into a server folder.

Usage: python3 install-mrpack-server.py <server.json> <pack.mrpack> <folder>

server.json comes from a pack script (for example
pack/build-pack.py server). This script downloads each
mod, checks its SHA-512, and copies the override paths from the .mrpack.
It does not install the mod loader.
"""
import concurrent.futures
import hashlib
import json
import pathlib
import sys
import urllib.request
import zipfile


def download(entry, folder):
    target = folder / entry["path"]
    if target.exists() and hashlib.sha512(target.read_bytes()).hexdigest() == entry["sha512"]:
        return False
    request = urllib.request.Request(entry["url"], headers={"User-Agent": "tismcraft/1.0"})
    data = urllib.request.urlopen(request, timeout=120).read()
    if hashlib.sha512(data).hexdigest() != entry["sha512"]:
        raise SystemExit(f"SHA-512 does not agree for {entry['url']}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return True


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    spec = json.loads(pathlib.Path(sys.argv[1]).read_text())
    pack = zipfile.ZipFile(sys.argv[2])
    folder = pathlib.Path(sys.argv[3])
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        new = sum(pool.map(lambda e: download(e, folder), spec["files"]))
    copied = 0
    for item in pack.infolist():
        if item.is_dir() or not any(item.filename.startswith(p) for p in spec["overrides"]):
            continue
        target = folder / item.filename.removeprefix("overrides/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(pack.read(item))
        copied += 1
    print(f"{len(spec['files'])} mods ({new} downloaded), {copied} override files")


if __name__ == "__main__":
    main()
