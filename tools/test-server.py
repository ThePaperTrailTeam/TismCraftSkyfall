"""Start a dedicated server with the pack and test the Skyfall data pack.

Usage: python3 tools/test-server.py <server.json> <pack.mrpack> <folder> [java]

The script installs the Fabric server and the server mods into <folder>,
makes a new world, and starts the server. Then it sends commands to the
server console and checks the answers: the block grows again, the layers
open, players move between the layers, and each key starts the next era.
It writes the server output to <folder>/test.log. It exits with status 1
if a check fails.
"""
import json
import pathlib
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "pack"))
import datapack  # noqa: E402

GAME = "1.21.1"
INSTALLER = "1.1.2"
UA = {"User-Agent": "tismcraft-skyfall/1.0"}
FAILED = []


class Server:
    def __init__(self, folder, java):
        self.log = open(folder / "test.log", "w")
        self.lines = queue.Queue()
        self.process = subprocess.Popen(
            [java, "-Xmx4G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=folder,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, bufsize=1)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for line in self.process.stdout:
            self.log.write(line)
            self.log.flush()
            self.lines.put(line)
        self.lines.put(None)

    def wait_for(self, pattern, timeout):
        """Return the first new line that matches `pattern`, or None."""
        end = time.time() + timeout
        while time.time() < end:
            try:
                line = self.lines.get(timeout=max(0.1, end - time.time()))
            except queue.Empty:
                return None
            if line is None:
                return None
            if re.search(pattern, line):
                return line
        return None

    def send(self, command):
        while not self.lines.empty():
            self.lines.get_nowait()
        self.process.stdin.write(command + "\n")
        self.process.stdin.flush()


def check(server, name, command, pattern, timeout=5, tries=1):
    """Send `command` until an answer matches `pattern`. Record the result."""
    for _ in range(tries):
        server.send(command)
        if server.wait_for(pattern, timeout):
            print(f"  ok    {name}")
            return True
    print(f"  FAIL  {name}: `{command}` did not answer /{pattern}/")
    FAILED.append(name)
    return False


def passed(server, name, condition, tries=1):
    return check(server, name, f"execute {condition}", r"Test passed", 3, tries)


def run(server, command, wait=0.5):
    server.send(command)
    time.sleep(wait)


def keep_loaded(server, layer_id, x=0, z=0):
    """Load a chunk of a layer again after the pack built in it and unloaded it."""
    run(server, f"execute in skyfall:{layer_id} run forceload add {x} {z}")


def key(layer_id):
    return ('summon minecraft:item 0.5 101.3 0.5 {PickupDelay:32767s,Item:{id:"minecraft:stone",'
            f'count:1,components:{{"minecraft:custom_data":{{skyfall_key:"{layer_id}"}}}}}}}}')


def free_port():
    """Return a TCP port that no program uses now."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def install(folder, spec, pack):
    folder.mkdir(parents=True, exist_ok=True)
    launcher = folder / "fabric-server-launch.jar"
    loader = json.loads(pathlib.Path(spec).read_text())["dependencies"]["fabric-loader"]
    if not launcher.exists():
        url = f"https://meta.fabricmc.net/v2/versions/loader/{GAME}/{loader}/{INSTALLER}/server/jar"
        launcher.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read())
    subprocess.run([sys.executable, str(HERE / "install-mrpack-server.py"), spec, pack, str(folder)],
                   check=True)
    (folder / "eula.txt").write_text("eula=true\n")
    (folder / "server.properties").write_text(
        f"online-mode=false\nserver-port={free_port()}\nlevel-seed=skyfall\nspawn-protection=0\n"
        "view-distance=6\nsimulation-distance=6\nenable-rcon=false\n")
    # Voice chat uses the port of the server (on UDP), so two tests do not
    # use the same port.
    voice = folder / "config/voicechat/voicechat-server.properties"
    voice.parent.mkdir(parents=True, exist_ok=True)
    voice.write_text("port=-1\n")
    # Each test starts with a new world.
    world = folder / "world"
    if world.is_dir():
        shutil.rmtree(world)


def test(server):
    print("Start")
    check(server, "the data pack is on", "datapack list enabled", r"skyfall")
    check(server, "era 1 at the start", "scoreboard players get #era sf", r"#era has 1 \[sf\]",
          tries=5)
    passed(server, "the block is grass", "in minecraft:overworld if block 0 100 0 minecraft:grass_block")

    print("The block")
    run(server, "execute in minecraft:overworld run setblock 0 100 0 minecraft:air", 1)
    passed(server, "the block grows again", "in minecraft:overworld unless block 0 100 0 minecraft:air")
    check(server, "the break counts", "scoreboard players get #breaks sf", r"#breaks has 1 \[sf\]")
    passed(server, "the Hollows are closed", "if score #open_hollows sf matches 0")

    print("Moves while the Hollows are closed")
    run(server, 'execute in minecraft:overworld run summon minecraft:armor_stand 5 -20 5 '
                '{Tags:["t"],NoGravity:1b}')
    run(server, "execute as @e[tag=t] at @s run function skyfall:move/check")
    passed(server, "a fall goes back to the block",
           "in minecraft:overworld positioned 0.5 101 0.5 if entity @e[tag=t,distance=..2]")

    print("The first layer")
    run(server, "scoreboard players set #breaks sf 149")
    run(server, "execute in minecraft:overworld run setblock 0 100 0 minecraft:air", 1)
    passed(server, "150 breaks open the Hollows", "if score #open_hollows sf matches 1")
    time.sleep(10)
    keep_loaded(server, "hollows")
    keep_loaded(server, "hollows", 240, 0)
    passed(server, "the Hollows pad", "in skyfall:hollows if block 0 150 0 minecraft:lodestone", tries=20)
    passed(server, "the Hollows vault", "in skyfall:hollows if block 240 121 0 minecraft:chest", tries=20)
    passed(server, "the key is in the vault",
           'in skyfall:hollows if items block 240 121 0 container.13 '
           '*[minecraft:custom_data~{skyfall_key:"hollows"}]')

    print("Moves")
    run(server, "execute in minecraft:overworld run tp @e[tag=t] 5 -20 5")
    run(server, "execute as @e[tag=t] at @s run function skyfall:move/check")
    passed(server, "a fall from the island goes into the Hollows",
           f"in skyfall:hollows positioned 5 {datapack.LAYER_TOP - 12} 5 if entity @e[tag=t,distance=..2]")
    run(server, "execute in skyfall:hollows run tp @e[tag=t] 5 290 5")
    passed(server, "the stand is in the Hollows", "in skyfall:hollows positioned 5 290 5 if entity @e[tag=t,distance=..2]")
    run(server, "execute as @e[tag=t] at @s run function skyfall:move/check")
    passed(server, "a climb from the Hollows goes to the block",
           "in minecraft:overworld positioned 0.5 101 0.5 if entity @e[tag=t,distance=..2]")
    run(server, "execute in minecraft:overworld run tp @e[tag=t] 5 230 5")
    run(server, "execute as @e[tag=t] at @s run function skyfall:move/check")
    passed(server, "a climb into a closed layer goes back down",
           f"in minecraft:overworld positioned 5 {datapack.ISLAND_TOP - 16} 5 if entity @e[tag=t,distance=..2]")

    print("Keys")
    run(server, 'execute in minecraft:overworld run summon minecraft:item 0.5 101.3 0.5 '
                '{PickupDelay:32767s,Item:{id:"minecraft:raw_gold",count:1}}', 1)
    passed(server, "a normal item is not a key", "if score #era sf matches 1")
    run(server, "execute in minecraft:overworld run kill @e[type=item]")
    for era, layer_id in enumerate(datapack.OPEN_ORDER, 1):
        run(server, f"execute in minecraft:overworld run {key(layer_id)}", 1)
        passed(server, f"the {layer_id} key starts era {era + 1}", f"if score #era sf matches {era + 1}")
        if era < len(datapack.OPEN_ORDER):
            nxt = datapack.OPEN_ORDER[era]
            vx, vy, vz = datapack.vault_position(nxt)
            time.sleep(10)
            keep_loaded(server, nxt)
            keep_loaded(server, nxt, vx, vz)
            passed(server, f"the {nxt} pad", f"in skyfall:{nxt} if block 0 150 0 minecraft:lodestone",
                   tries=30)
            if nxt == "expanse":
                passed(server, "the Obsidilith guards the Expanse vault",
                       f"in skyfall:expanse positioned {vx} {vy} {vz} if entity @e[tag=sf_boss,distance=..10]",
                       tries=30)
            else:
                passed(server, f"the {nxt} vault", f"in skyfall:{nxt} if block {vx} {vy + 1} {vz} minecraft:chest",
                       tries=30)
        for _ in range(5):
            run(server, "execute in minecraft:overworld run setblock 0 100 0 minecraft:air", 0.2)
        passed(server, f"the block grows in era {era + 1}",
               "in minecraft:overworld unless block 0 100 0 minecraft:air")
    passed(server, "the log helper", "in minecraft:overworld unless block 3 100 0 minecraft:air")
    passed(server, "the water helper",
           "in minecraft:overworld if block -3 100 0 minecraft:water_cauldron")
    run(server, "execute in minecraft:overworld run setblock -3 100 0 minecraft:cauldron", 1)
    passed(server, "the water helper fills again",
           "in minecraft:overworld if block -3 100 0 minecraft:water_cauldron")

    print("The Expanse boss")
    vx, vy, vz = datapack.vault_position("expanse")
    run(server, "kill @e[tag=sf_boss]", 3)
    passed(server, f"the boss counts as dead after {datapack.BOSS_GONE} checks",
           "if score #boss sf matches 2", tries=10)
    # The pack unloads the chunk of the vault after it puts the key there.
    keep_loaded(server, "expanse", vx, vz)
    passed(server, "the Void Star comes when the boss dies",
           f"in skyfall:expanse if block {vx} {vy + 1} {vz} minecraft:chest", tries=10)


def main():
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    spec, pack, folder = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
    java = sys.argv[4] if len(sys.argv) == 5 else "java"
    install(folder, spec, pack)
    server = Server(folder, java)
    started = time.time()
    if not server.wait_for(r"Done \(", 900):
        server.process.kill()
        sys.exit(f"The server did not start. See {folder / 'test.log'}")
    print(f"The server started in {time.time() - started:.0f} s")
    try:
        test(server)
    finally:
        server.send("stop")
        try:
            server.process.wait(120)
        except subprocess.TimeoutExpired:
            server.process.kill()
    log = (folder / "test.log").read_text(errors="replace")
    errors = [line for line in log.splitlines()
              if "Failed to load function" in line or "skyfall" in line and "ERROR" in line]
    for line in errors:
        print(f"  log: {line}")
    if errors:
        FAILED.append("log errors")
    print(f"{len(FAILED)} checks failed" if FAILED else "All checks passed")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
