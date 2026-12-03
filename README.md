# Cobble Crew

A Pokémon-first [Cobblemon](https://cobblemon.com/) survival pack for **Minecraft 1.21.1 (Fabric)**, built for a small family/friends server. It's managed with [packwiz](https://packwiz.infra.link/), so the server and every player stay in sync automatically.

This repo **is** the pack. The dedicated server and every Prism Launcher instance read `pack.toml` from this repo, so one `git push` updates everybody on their next launch.

| | |
|---|---|
| Minecraft | 1.21.1 |
| Mod loader | Fabric Loader 0.20.1 |
| Java | 21 |
| Cobblemon | 1.8.4 |
| Pack URL | `https://raw.githubusercontent.com/Xmidt/minecraft-cobblemon-pack/main/pack.toml` |
| Server | `mining-rack.ts.passwd.dk:25565` (tailnet only, same address as Brass Line, one server runs at a time) |

---

## For players: Prism Launcher setup

You need [Prism Launcher](https://prismlauncher.org/) and a Minecraft account. To reach the server, you also need to be on the tailnet (ask the server owner).

### 1. Create the instance
1. Prism → **Add Instance** → **Custom**.
2. Name it `Cobble Crew`, pick Minecraft **1.21.1** (tick *Releases*).
3. Under **Mod loader**, pick **Fabric** and version **0.20.1**. Click **OK**.

### 2. Memory and Java
**Edit Instance → Settings → Java**:
- Tick **Memory** and set *Maximum memory allocation* to **6144 MiB** (4096 MiB works on an 8 GB PC; don't go above half your RAM).
- Java must be **21**. Prism usually downloads it automatically. If it complains, use **Java → Auto-detect / Download Java** and pick 21.

### 3. Hook up auto-updates
1. Download [`packwiz-installer-bootstrap.jar`](https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest).
2. Right-click the instance → **Folder**, and open the `minecraft` (or `.minecraft`) folder, the one with `options.txt` after the first launch. Put the jar there.
3. **Edit Instance → Settings → Custom Commands**: tick **Custom Commands** and set the **Pre-launch command** to:
   ```
   "$INST_JAVA" -jar packwiz-installer-bootstrap.jar https://raw.githubusercontent.com/Xmidt/minecraft-cobblemon-pack/main/pack.toml
   ```
4. Launch. The first launch downloads about 50 mods (a small window shows progress), so give it a minute.

From then on, every launch checks this repo and pulls whatever changed.

### 4. Join
**Multiplayer → Add Server** → `mining-rack.ts.passwd.dk` (port 25565 is the default). If it doesn't connect: is Tailscale running, and is the Cobblemon server the one currently running? (See *For the server*.)

### 5. First-time settings (optional)
- **Shaders:** Options → Video Settings → Shader Packs → *Complementary Reimagined*. On older GPUs (GTX 970-class), keep shaders off or use the *Low* profile.
- **Voice chat:** press **V** for the voice chat menu. Default is push-to-talk on **Caps Lock**. It works only on the server, not in single-player.
- **Map:** **M** opens Xaero's World Map. The minimap is in the top-left corner.
- **Recipes:** JEI on the right side of your inventory. Click an item to see its recipe, press **U** to see what it's used in.

---

## What's in the pack

### Pokémon gameplay
| Mod | What it adds |
|---|---|
| **Cobblemon** 1.8.4 | The Pokémon themselves: catching, battles, PCs, healing machines, riding, TMs, berries, apricorns |
| **Mega Showdown** | Mega Evolution, Z-Moves, Terastallization, Dynamax/Gigantamax |
| **Radical Cobblemon Trainers** (+ API) | 1,500+ NPC trainers spawn around the world, with a progression series and gym-style leaders. Defeat them to unlock the next tier |
| **CobbleDollars** | Money from battles, and merchants that sell Poké Balls, potions and evolution items |
| **Cobbreeding** | Pokémon eggs and breeding at a pasture |
| **Raid Dens** | Co-op raid battles against powerful Pokémon (good with friends) |
| **Legendary Monuments** | Structures and quests to find and summon legendaries |
| **Cobblemon Additions** | Pokémon-themed village variants |
| **PokéNav** | A Poké Navigator item to track and find specific Pokémon nearby |
| **Pasture Loot** | Pokémon in a pasture now and then drop items |
| **Battle Extras** | Battle UI improvements and keyboard/controller navigation in battles |
| **Capture XP** *(server)* | Your team gets XP when you catch a wild Pokémon |
| **Spawn Notification** *(server)* | Chat message when a shiny or legendary spawns near someone |
| **SafePastures** *(server)* | Pastured Pokémon don't wander off or get hurt |
| **Catch Indicator, Catch Rate Display, MoreCobblemonTweaks** *(client)* | Shows whether you've caught a species before, your live catch chance, and small UI improvements |

### Survival and multiplayer
| Mod | What it adds |
|---|---|
| **Waystones** | Fast travel between waystones you've found |
| **Open Parties and Claims** | Claim chunks so friends can't (accidentally) wreck your base, and form parties |
| **Simple Voice Chat** | Proximity voice chat in game |
| **Universal Graves** *(server)* | When you die, your items go into a grave instead of scattering |
| **Xaero's Minimap + World Map** | Minimap, full-screen map, waypoints |
| **JEI, Jade, AppleSkin** | Recipes, block/Pokémon info on hover, hunger/saturation preview |

### Performance and comfort
Sodium, Lithium, FerriteCore, ModernFix, ImmediatelyFast, Entity Culling, Iris + Complementary Reimagined (shaders), Mod Menu, Mouse Tweaks, Controlling.

### Libraries (pulled in automatically)
Fabric API, Fabric Language Kotlin, Accessories, Architectury API, Asymmetric Battles API, Athena, Balm, Chipped, Cloth Config API, Forge Config API Port, GeckoLib, Lithostitched, MezzConfig, OS Cobblemon Library, owo-lib, Polymer, Resourceful Lib, Searchables, Text Placeholder API.

`packwiz list -s client` / `packwiz list -s server` is the authoritative list. This README is the human summary.

---

## For the server

The server is itzg's [`docker-minecraft-server`](https://docker-minecraft-server.readthedocs.io/) as a rootless Podman Quadlet on mining-rack, and it pulls this pack from `PACKWIZ_URL`. It shares port 25565 with The Brass Line, so **only one of the two runs at a time**.

Files in [`server/`](server/):
- `minecraft-cobblemon.container`: the quadlet. Copy it to `~/.config/containers/systemd/` on mining-rack.
- `mc-swap`: switches between Brass Line and Cobblemon, and refuses while anyone is online.

```bash
# one-time install on mining-rack (as the quadlet user)
mkdir -p ~/Podman/minecraft-cobblemon
cp server/minecraft-cobblemon.container ~/.config/containers/systemd/
install -m 755 server/mc-swap ~/.local/bin/mc-swap
systemctl --user daemon-reload

# switch servers
mc-swap cobblemon     # stops Brass Line (only with 0 players), starts Cobblemon
mc-swap brass-line    # and back
mc-swap status
```

The first start downloads Minecraft, Fabric and all the mods (a few minutes). Check with `podman logs -f minecraft-cobblemon` and wait for `Done (…)! For help, type "help"`.

---

## Updating the pack

```bash
cd ~/Projects/minecraft-cobblemon-pack

packwiz update <slug>       # one mod
packwiz update --all        # everything: read `git diff` afterwards (see gotchas)
packwiz mr add https://modrinth.com/mod/<slug>/version/<version-id>   # add, pinned
packwiz refresh
git add -A && git commit -m "…" && git push
```

Then switch the server off and on (0 players) and relaunch Prism.

## Known gotchas

- **Cobblemon addons are tied to the Cobblemon version.** Many addons (Mega Showdown, Capture XP, Spawn Notification, Tim Core, TMCraft) have the Cobblemon version in their file name (`…+1.8.4…`). When Cobblemon updates, update those together and check every addon has a build for the new version **before** pushing.
- **Side tags.** packwiz guesses `both` for many mods. Client-only mods (Sodium, Iris, UI mods) → `client`. Mods whose Modrinth page says *client: unsupported* → `server`. Everything with blocks, items, Pokémon or worldgen → `both`.
- **Chipped needs Athena on both sides.** Athena looks client-only on Modrinth, but Chipped (pulled in by Legendary Monuments) hard-depends on it in `fabric.mod.json`, and Fabric enforces that on the server. Keep Athena on `both`.
- **Betas on purpose:** Radical Cobblemon Trainers, its API, CobbleDollars and Open Parties and Claims have only beta builds for 1.21.1. They were picked anyway because they're in the most-played Cobblemon packs (e.g. COBBLEVERSE).
- **Legendary Monuments 8.2 logs 4 loot-table errors** at startup (it refers to Cobblemon items that were renamed in 1.8). Those few dojo/tower chests have no loot. Harmless.
- **TMs are built into Cobblemon 1.8.** Don't add TMCraft or SimpleTMs.
