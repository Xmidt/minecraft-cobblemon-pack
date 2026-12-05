#!/usr/bin/env python3
"""Build prism/Cobble-Crew.zip: a Prism Launcher instance players import in one step.

Prism: Add Instance -> Import -> paste the raw URL of the zip (or pick the file).
The zip holds instance.cfg (memory, pre-launch packwiz command), mmc-pack.json
(Minecraft 1.21.1 + Fabric loader), the packwiz bootstrap jar and a servers.dat
with the server already in the multiplayer list, the instance icon
(prism/cobblecrew.png, 256x256 with transparency), config/iris.properties with the
pack's shaderpack selected, plus an options.txt with
starter settings (OPTIONS: fullscreen, render distance, no first-launch screens…)
and the Cobble Crew keymap (prism/keybinds.json, no double binds). Mods are NOT in the zip: the
bootstrap pulls them from pack.toml on every launch, so the zip rarely changes.

options.txt and iris.properties only seed NEW instances; players keep their own changes after that,
since packwiz never touches it.

Rebuild after changing the loader version, memory, server address, pack URL or keymap:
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
ICON_KEY = "cobblecrew"  # Prism installs <ICON_KEY>.png from the zip root on import
PACK_URL = "https://raw.githubusercontent.com/Xmidt/minecraft-cobblemon-pack/main/pack.toml"
SERVER_NAME = "Cobble Crew"
ICON_KEY = "cobblecrew"  # Prism installs <ICON_KEY>.png from the zip root on import
SERVER_ADDRESS = "mining-rack.ts.passwd.dk"
MAX_MEM_MB = 6144
WINDOW_W, WINDOW_H = 1600, 900  # window size when not fullscreen (Prism sets it at launch)
# Minecraft options seeded into options.txt next to the keymap (new instances only).
OPTIONS = {
    "fullscreen": "true",            # F11 toggles
    "renderDistance": "10",          # balanced with shaders on
    "simulationDistance": "8",       # the server caps it anyway
    "maxFps": "120",
    "enableVsync": "false",          # maxFps already caps; less input lag
    "guiScale": "0",                 # auto
    "autoJump": "false",
    "narrator": "0",                 # off: Ctrl+B turns it on by accident
    "onboardAccessibility": "false", # skip the first-launch accessibility screen
    "tutorialStep": "none",          # no tutorial toasts
    "skipMultiplayerWarnings": "true",
    "joinedFirstServer": "true",     # no 'online play' warning
    "toggleSprint": "true",          # tap Ctrl once instead of holding it
    "realmsNotifications": "false",  # no Realms advert on the title screen
    "entityShadows": "false",        # the shader draws real shadows
}
SHADERS_ON = True
# Complementary's Medium profile (copied from its shaders.properties, profile.MEDIUM).
# Its own default is High; Medium runs on more PCs. Iris reads <shaderpack>.txt next to the zip.
SHADER_OPTIONS = {
    "SHADOW_QUALITY": "2", "shadowDistance": "128.0", "WATER_REFLECT_QUALITY": "2",
    "BLOCK_REFLECT_QUALITY": "1", "LIGHTSHAFT_QUALI_DEFINE": "1", "SSAO_QUALI_DEFINE": "2",
    "FXAA_DEFINE": "1", "DETAIL_QUALITY": "2", "CLOUD_QUALITY": "2", "ANISOTROPIC_FILTER": "0",
    "COLORED_LIGHTING": "0", "WORLD_SPACE_REFLECTIONS": "-1", "ENTITY_SHADOW": "-1", "RAIN_PUDDLES": "0",
}
CONTROLLER_PACK = "cobble-crew-controller.zip"  # built from controller-pack/ into resourcepacks/, served by packwiz
# Resource packs switched on in options.txt (last = top). Cobblemon's default-on packs are
# listed so they stay on; ALWAYS_ENABLED mod packs are added by the game anyway.
RESOURCE_PACKS = ["vanilla", "fabric", "cobblemon:gyaradosjump", "cobblemon:regionbiasforms",
                  f"file/{CONTROLLER_PACK}"]  # Complementary Reimagined preselected and switched on (F6 toggles in game)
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
        f"iconKey={ICON_KEY}",
        "OverrideCommands=true",
        f"PreLaunchCommand={cmd}",
        "OverrideWindow=true",
        "LaunchMaximized=false",
        f"MinecraftWinWidth={WINDOW_W}",
        f"MinecraftWinHeight={WINDOW_H}",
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


def options_txt() -> str:
    """OPTIONS plus the keymap; Minecraft fills in every other option with its default."""
    km = json.loads((ROOT / "prism" / "keybinds.json").read_text())
    seen: dict[str, str] = {}
    lines = [f"version:{km['data_version']}"] + [f"{k}:{v}" for k, v in OPTIONS.items()]
    lines.append("resourcePacks:" + json.dumps(RESOURCE_PACKS, separators=(",", ":")))
    for group in km["groups"]:
        for b in group["binds"]:
            key = b["key"] or "key.keyboard.unknown"
            if b["key"]:
                if key in seen:
                    raise SystemExit(f"double bind: {key} -> {seen[key]} and {b['id']}")
                seen[key] = b["id"]
            lines.append(f"key_{b['id']}:{key}")
    ids = [l.split(":")[0] for l in lines]
    if len(ids) != len(set(ids)):
        raise SystemExit("keybind listed twice in keybinds.json")
    print(f"options.txt: {len(OPTIONS) + 1} settings, {len(lines) - 2 - len(OPTIONS)} keybinds, {len(seen)} bound, no double binds")
    return "\n".join(lines) + "\n"


def shaderpack_filename() -> str:
    tomls = sorted((ROOT / "shaderpacks").glob("*.pw.toml"))
    if len(tomls) != 1:
        raise SystemExit(f"expected exactly one shaderpack, found {len(tomls)}")
    return tomllib.loads(tomls[0].read_text())["filename"]


def shader_options() -> str:
    """Iris per-shaderpack settings: shaderpacks/<filename>.txt."""
    print(f"shader settings: Complementary Medium profile ({len(SHADER_OPTIONS)} options)")
    return "".join(f"{k}={v}\n" for k, v in SHADER_OPTIONS.items())


def iris_properties() -> str:
    """Select the pack's shaderpack in Iris. The filename comes from shaderpacks/*.pw.toml."""
    filename = shaderpack_filename()
    print(f"iris.properties: shaderPack={filename}, enableShaders={str(SHADERS_ON).lower()}")
    return f"shaderPack={filename}\nenableShaders={str(SHADERS_ON).lower()}\n"


def controller_pack() -> None:
    """Zip controller-pack/ (Controlify default binds + radial menu) into resourcepacks/.
    Fixed timestamps and order, so the zip (and its packwiz hash) only changes with its content."""
    src = ROOT / "controller-pack"
    out = ROOT / "resourcepacks" / CONTROLLER_PACK
    out.parent.mkdir(exist_ok=True)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(p for p in src.rglob("*") if p.is_file()):
            info = zipfile.ZipInfo(f.relative_to(src).as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, f.read_bytes())
    if not out.exists() or out.read_bytes() != buf.getvalue():
        out.write_bytes(buf.getvalue())
        print(f"wrote {out.relative_to(ROOT)}: run 'packwiz refresh' before committing")
    else:
        print(f"{out.relative_to(ROOT)} unchanged")


def bootstrap() -> bytes:
    req = urllib.request.Request(BOOTSTRAP_URL, headers={"User-Agent": "cobble-crew-build"})
    data = urllib.request.urlopen(req).read()
    digest = hashlib.sha256(data).hexdigest()
    if BOOTSTRAP_SHA256 and digest != BOOTSTRAP_SHA256:
        raise SystemExit(f"bootstrap jar checksum mismatch: {digest}")
    print(f"bootstrap sha256 {digest}")
    return data


def main() -> None:
    controller_pack()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("instance.cfg", instance_cfg())
        z.writestr("mmc-pack.json", mmc_pack())
        z.write(ROOT / "prism" / f"{ICON_KEY}.png", f"{ICON_KEY}.png")
        z.writestr("minecraft/packwiz-installer-bootstrap.jar", bootstrap())
        z.writestr("minecraft/servers.dat", servers_dat())
        z.writestr("minecraft/options.txt", options_txt())
        z.writestr("minecraft/config/iris.properties", iris_properties())
        z.writestr(f"minecraft/shaderpacks/{shaderpack_filename()}.txt", shader_options())
    OUT.write_bytes(buf.getvalue())
    print(f"wrote {OUT} ({len(buf.getvalue())} bytes): Minecraft {MC}, Fabric {FABRIC}")


if __name__ == "__main__":
    main()
