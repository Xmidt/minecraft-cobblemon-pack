# Cobble Crew – modpack repo

Pokémon-first Cobblemon pack for **Minecraft 1.21.1 / Fabric Loader 0.20.1 / Cobblemon 1.8.4**, managed
with packwiz. Sister repo of `~/Projects/minecraft-brass-line-pack` (same workflow, read its CLAUDE.md
for the general packwiz rules). `README.md` is player-facing; this file is for working on the pack.

Audience: the owner, his son and a few friends. Keep it **light and kid-friendly**: Pokémon content first,
no tech/magic packs, no hostile-Pokémon mods (e.g. Fight or Flight), PvP off on the server.

## How it is consumed
`https://raw.githubusercontent.com/Xmidt/minecraft-cobblemon-pack/main/pack.toml`. Whatever is on `main`
goes live on the next server start / client launch. Never push a half-finished change.
- Clients: Prism instance (Fabric 0.20.1) with packwiz-installer-bootstrap as pre-launch command.
- Server: quadlet `server/minecraft-cobblemon.container` on mining-rack (itzg image, `PACKWIZ_URL`).
  Shares port 25565 with The Brass Line and The Brass Workshop; `server/mc-swap` switches, refuses while
  players are online and remembers the last server (`mc-boot.service` starts it at boot). `server/mc-control.py`
  is the Home Assistant API (:8098). The Home Assistant config itself is not kept in this repo.
  The deployed copies live in `~/.local/bin` and `~/.config/systemd/user` on mining-rack: keep both in step.

## Rules
- Pin every mod by exact Modrinth version URL: `packwiz -y mr add https://modrinth.com/mod/<slug>/version/<id>`.
- **Cobblemon version lock-step:** Mega Showdown, Capture XP, Spawn Notification, Tim Core carry the
  Cobblemon version in their filename. Update Cobblemon only when all of them have a matching build.
  COBBLEVERSE's mrpack (Modrinth) is a good reference for a tested combination.
- **Sides:** Modrinth "client: unsupported" → `server` (Capture XP, Spawn Notification, SafePastures,
  Tim Core, Universal Graves, Polymer). Rendering/UI → `client`. Content → `both`.
  packwiz marks unknown env values (`client_only_server_optional` etc.) as `both`, so check every new file.
- **Athena stays `both`:** Chipped (dep of Legendary Monuments) hard-depends on it in fabric.mod.json.
- Don't add TMCraft/SimpleTMs: Cobblemon 1.8 has TMs.
- After changes: `packwiz refresh`, update README mod tables, commit (what/version/side/why). Push only when asked.

## Gameplay tweaks
- `config/rctmod-server.toml`: only our overrides, the mod fills in the rest. Level cap = max(`initialLevelCap`, next
  series trainer), so 100 removes it; `forceBattleOnSight = false`. Trainers and gyms stay optional.
- **Raid Dens and Asymmetric Battles API go together:** Raid Dens 0.14.11 needs the API >= 1.5.6.
- `config/antixray.toml` (the mod reads this name, not the `antixray-fabric.toml` in its jar): defaults plus ores missing
  from `#c:ores`. Add the ores of new mods here; a wrong id logs `Unknown block id` at startup.
- Follow Me defaults to the grave key, which clashes with the Raid Dens mouse key: `prism/keybinds.json` puts it on comma.

## Controller layout
`controller-pack/` is a resource pack that layers Controlify defaults (`default_bind/default.json`: modded
keybinds are `fabric-key-binding-api-v1:<keybind name>`; `default_config/default.json`: radial menu actions).
`prism/build-instance.py` zips it to `resourcepacks/cobble-crew-controller.zip` (deterministic) and switches it
on in options.txt `resourcePacks`. After editing it: run the build, then `packwiz refresh`.

## Verifying a change (what was done for 1.0.0)
1. Dependency/side check against Modrinth metadata (every required dep present on the dependant's sides).
2. Jar-level check: download client-side jars, read `fabric.mod.json` `depends` (incl. nested `jars`).
3. Throwaway server: `packwiz serve --port 8899` + `podman run --network host -e TYPE=FABRIC -e VERSION=1.21.1
   -e FABRIC_LOADER_VERSION=0.20.1 -e PACKWIZ_URL=http://127.0.0.1:8899/pack.toml -e EULA=TRUE
   -e SERVER_PORT=25599 itzg/minecraft-server:java21` and wait for `Done`.
   Expected noise: 4 `Couldn't parse element … legendarymonuments` loot-table errors, "No data fixer" errors,
   ClassNotFound warnings from optional compat mixins.

## Controls cheat sheets
`controls/` holds the keyboard and controller maps for players (`cobble-crew-controls.svg/.pdf`, `cobble-crew-controller.svg/.pdf`). The entries in `controls/build.py` are written by hand: keep them in step with `prism/keybinds.json` and `controller-pack/`, then run `python3 -I controls/build.py` (PDFs need ImageMagick `magick`). `keyboard.py`/`controller.py` only draw. `controls/` is in `.packwizignore`.
