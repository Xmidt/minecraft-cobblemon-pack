#!/usr/bin/env python3
"""Build prism/Cobble-Crew.zip: a Prism Launcher instance players import in one step.

Prism: Add Instance -> Import -> paste the raw URL of the zip (or pick the file).
The zip holds instance.cfg (memory, pre-launch packwiz command), mmc-pack.json
(Minecraft 1.21.1 + Fabric loader), the packwiz bootstrap jar and a servers.dat
with the server already in the multiplayer list. Mods are NOT in the zip: the
bootstrap pulls them from pack.toml on every launch, so the zip rarely changes.

Rebuild after changing the loader version, memory, server address or pack URL:
    python3 prism/build-instance.py
"""
import hashlib
import io
import json
import pathlib
import struct
import tomllib
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "prism" / "Cobble-Crew.zip"

NAME = "Cobble Crew"
PACK_URL = "https://raw.githubusercontent.com/Xmidt/minecraft-cobblemon-pack/main/pack.toml"
SERVER_NAME = "Cobble Crew"
SERVER_ADDRESS = "mining-rack.ts.passwd.dk"
MAX_MEM_MB = 6144
MIN_MEM_MB = 2048
LWJGL = "3.3.3"  # what Prism's meta suggests for Minecraft 1.21.1

BOOTSTRAP_URL = ("https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/"
                 "v0.0.3/packwiz-installer-bootstrap.jar")
BOOTSTRAP_SHA256 = "a8fbb24dc604278e97f4688e82d3d91a318b98efc08d5dbfcbcbcab6443d116c"

versions = tomllib.loads((ROOT / "pack.toml").read_text())["versions"]
MC, FABRIC = versions["minecraft"], versions["fabric"]


def instance_cfg() -> str:
    cmd = f'"$INST_JAVA" -jar packwiz-installer-bootstrap.jar {PACK_URL}'
    # Prism stores values Qt-INI style: quotes inside a value are backslash-escaped.
    cmd = cmd.replace('"', '\\"')
    return "\n".join([
        "[General]",
        "AutomaticJava=true",
        "ConfigVersion=1.3",
        "InstanceType=OneSix",
        f"name={NAME}",
        "OverrideCommands=true",
        f"PreLaunchCommand={cmd}",
        "OverrideMemory=true",
        f"MaxMemAlloc={MAX_MEM_MB}",
        f"MinMemAlloc={MIN_MEM_MB}",
        "",
    ])


def mmc_pack() -> str:
    return json.dumps({
        "components": [
            {"uid": "org.lwjgl3", "version": LWJGL, "dependencyOnly": True},
            {"uid": "net.minecraft", "version": MC, "important": True},
            {"uid": "net.fabricmc.intermediary", "version": MC, "dependencyOnly": True},
            {"uid": "net.fabricmc.fabric-loader", "version": FABRIC},
        ],
        "formatVersion": 1,
    }, indent=4) + "\n"


def nbt_string(s: str) -> bytes:
    b = s.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def servers_dat() -> bytes:
    """Uncompressed NBT: {servers: [ {name, ip, acceptTextures: 1b} ]}."""
    entry = (
        b"\x08" + nbt_string("name") + nbt_string(SERVER_NAME)
        + b"\x08" + nbt_string("ip") + nbt_string(SERVER_ADDRESS)
        + b"\x01" + nbt_string("acceptTextures") + b"\x01"
        + b"\x00"
    )
    servers = b"\x09" + nbt_string("servers") + b"\x0a" + struct.pack(">i", 1) + entry
    return b"\x0a" + nbt_string("") + servers + b"\x00"


def bootstrap() -> bytes:
    req = urllib.request.Request(BOOTSTRAP_URL, headers={"User-Agent": "cobble-crew-build"})
    data = urllib.request.urlopen(req).read()
    digest = hashlib.sha256(data).hexdigest()
    if BOOTSTRAP_SHA256 and digest != BOOTSTRAP_SHA256:
        raise SystemExit(f"bootstrap jar checksum mismatch: {digest}")
    print(f"bootstrap sha256 {digest}")
    return data


def main() -> None:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("instance.cfg", instance_cfg())
        z.writestr("mmc-pack.json", mmc_pack())
        z.writestr("minecraft/packwiz-installer-bootstrap.jar", bootstrap())
        z.writestr("minecraft/servers.dat", servers_dat())
    OUT.write_bytes(buf.getvalue())
    print(f"wrote {OUT} ({len(buf.getvalue())} bytes): Minecraft {MC}, Fabric {FABRIC}")


if __name__ == "__main__":
    main()
