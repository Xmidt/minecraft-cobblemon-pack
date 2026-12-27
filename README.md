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

### Quick way: import the ready-made instance (recommended)
1. In Prism, click **Add Instance** → **Import**.
2. Paste this link and click **OK**:
   ```
   https://raw.githubusercontent.com/Xmidt/minecraft-cobblemon-pack/main/prism/Cobble-Crew.zip
   ```
   (Or download the file and pick it with **Browse**.)
3. Double-click **Cobble Crew** to launch. The first launch downloads Java 21 and about 50 mods, so give it a few minutes.
4. **Multiplayer** → *Cobble Crew* is already in the server list. Join.

The import sets everything up: Minecraft 1.21.1 + Fabric, 6 GB of memory (lower it under *Edit Instance → Settings → Java* on an 8 GB PC), auto-updates, and the server entry. The zip doesn't contain any mods. They're downloaded on every launch, so you never need to import again when the pack changes.

Skip to [First-time settings](#5-first-time-settings-optional).

### Manual way

#### 1. Create the instance
1. Prism → **Add Instance** → **Custom**.
2. Name it `Cobble Crew`, pick Minecraft **1.21.1** (tick *Releases*).
3. Under **Mod loader**, pick **Fabric** and version **0.20.1**. Click **OK**.

#### 2. Memory and Java
**Edit Instance → Settings → Java**:
- Tick **Memory** and set *Maximum memory allocation* to **6144 MiB** (4096 MiB works on an 8 GB PC; don't go above half your RAM).
- Java must be **21**. Prism usually downloads it automatically. If it complains, use **Java → Auto-detect / Download Java** and pick 21.

#### 3. Hook up auto-updates
1. Download [`packwiz-installer-bootstrap.jar`](https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest).
2. Right-click the instance → **Folder**, and open the `minecraft` (or `.minecraft`) folder, the one with `options.txt` after the first launch. Put the jar there.
3. **Edit Instance → Settings → Custom Commands**: tick **Custom Commands** and set the **Pre-launch command** to:
   ```
   "$INST_JAVA" -jar packwiz-installer-bootstrap.jar https://raw.githubusercontent.com/Xmidt/minecraft-cobblemon-pack/main/pack.toml
   ```
4. Launch. The first launch downloads about 50 mods (a small window shows progress), so give it a minute.

From then on, every launch checks this repo and pulls whatever changed.

#### 4. Join
**Multiplayer → Add Server** → `mining-rack.ts.passwd.dk` (port 25565 is the default). If it doesn't connect: is Tailscale running, and is the Cobblemon server the one currently running? (See *For the server*.)

### 5. First-time settings (optional)
- **Shaders:** the import zip selects *Complementary Reimagined* and switches it on with the *Medium* profile (Complementary's own default is High). **F6** turns shaders on/off, **F7** opens the shader pack screen (profiles: pick *Low* there on weaker PCs, *High* on strong ones). On older GPUs (GTX 970-class), keep shaders off.
- **Voice chat:** no keys are bound (the pack's keymap leaves it out). Set your own under Options → Controls → Key Binds → Voice Chat if you want it. It works only on the server, not in single-player.
- **Map:** **M** opens Xaero's World Map. The minimap is in the top-left corner.
- **Starter settings:** the import zip starts the game in **fullscreen** (F11 for a window, 1600×900), render distance 10, simulation distance 8, max 120 FPS, VSync off, auto GUI scale, toggle sprint (tap Ctrl), auto-jump, narrator, entity blob shadows and the Realms advert off, and skips the first-launch screens. Change anything in Options as usual; these are only the starting values.
- **Keys:** the import zip comes with the Cobble Crew keymap: every mod key has its own key, nothing is bound twice. Pokémon: **R** send out, **Z/X** previous/next party Pokémon, **C** summary, **V** PokéNav, **G** ball odds, **J** battle log, **,** Follow Me on/off, **K** Cobblebase settings (jobs are assigned by right-clicking a Pasture Block → Cobblebase). Map: **M** map, **I** big minimap, **B** new waypoint, **U** waypoints. **H** accessories, **L** trainer progress (advancements), **F6/F7** shaders. Full list: `prism/keybinds.json`. It only seeds a new instance; change keys freely afterwards (Options → Controls → Key Binds, Controlling adds search). Already imported before the keymap existed? Re-import the zip, or set the keys by hand.
- **Controller:** plug in an Xbox/PlayStation/Switch controller and Controlify picks it up. The first time, it asks to download a small controller library (SDL); say yes. Settings: *Options → Controls → Controlify*. In Cobblemon battles, Battle Extras makes moves and Pokémon selectable with the controller too.
- **Controller buttons (Cobble Crew layout):** **B** send out / call back Pokémon · **D-pad ↑/↓** previous / next party Pokémon · **D-pad ←** drop item · **View/Back** world map · **D-pad →** radial menu with Summary, PokéNav, new waypoint, ball odds, battle log, chat, camera view and pick block. The rest is Controlify's default (A jump, Y inventory, X off-hand, LT/RT use/attack, LB/RB hotbar, sticks move/look, click sprint/sneak). It comes from the small resource pack *cobble-crew-controller* (switched on in the import zip), which only changes Controlify's defaults: re-bind anything under *Options → Controls → Controlify*. Controllers you already set up keep their own buttons; use *Reset All Binds* there to get the Cobble Crew layout.
- **Cheat sheets:** keyboard and controller maps to print or keep open: [keyboard](https://github.com/Xmidt/minecraft-cobblemon-pack/blob/main/controls/cobble-crew-controls.pdf) · [controller](https://github.com/Xmidt/minecraft-cobblemon-pack/blob/main/controls/cobble-crew-controller.pdf) (SVG versions in [`controls/`](https://github.com/Xmidt/minecraft-cobblemon-pack/blob/main/controls)).
- **Recipes:** JEI on the right side of your inventory. Click an item to see its recipe, press **U** to see what it's used in.

---

## What's in the pack

### Pokémon gameplay
| Mod | What it adds |
|---|---|
| **Cobblemon** 1.8.4 | The Pokémon themselves: catching, battles, PCs, healing machines, riding, TMs, berries, apricorns |
| **Mega Showdown** | Mega Evolution, Z-Moves, Terastallization, Dynamax/Gigantamax |
| **Radical Cobblemon Trainers** (+ API) | 1,500+ NPC trainers spawn around the world, with a progression series and gym-style leaders. All optional here: no level cap, and trainers don't force you into a battle |
| **CobbleDollars** | Money from battles, and merchants that sell Poké Balls, potions and evolution items |
| **Cobbreeding** | Pokémon eggs and breeding at a pasture |
| **Cobblemon Incubator** | A machine that hatches eggs faster and can take them straight from a pasture |
| **Raid Dens** | Co-op raid battles against powerful Pokémon (good with friends). The Raid Scanner finds raid crystals, the Raid Flare calls in an NPC helper |
| **Raid Dens Icons** | Shows raid dens on Xaero's map |
| **Cobblemon Outbreaks** *(server)* | Every now and then, waves of one species appear near a player, with better shiny odds the more you defeat |
| **Follow Me** | Your sent-out Pokémon walk behind you. Toggle with **,** |
| **Legendary Monuments** | Structures and quests to find and summon legendaries |
| **Cobblemon Additions** | Pokémon-themed village variants |
| **PokéNav** | A Poké Navigator item to track and find specific Pokémon nearby |
| **Pasture Loot** | Pokémon in a pasture now and then drop items |
| **Cobblebase** | Palworld-style base: give your Pokémon jobs (mining, harvesting, fishing, crafting helpers) and they gather resources for you |
| **Battle Extras** | Battle UI improvements and keyboard/controller navigation in battles |
| **Capture XP** *(server)* | Your team gets XP when you catch a wild Pokémon |
| **Spawn Notification** *(server)* | Chat message when a shiny or legendary spawns near someone |
| **SafePastures** *(server)* | Pastured Pokémon don't wander off or get hurt |
| **Controlify** *(client)* | Controller support (Xbox, PlayStation, Switch, Steam Deck): menus, inventory, on-screen keyboard |
| **Catch Indicator, Catch Rate Display, MoreCobblemonTweaks** *(client)* | Shows whether you've caught a species before, your live catch chance, and small UI improvements |

### Survival and multiplayer
| Mod | What it adds |
|---|---|
| **CobbleFurnies** | Pokémon-flavoured furniture for your base |
| **Waystones** | Fast travel between waystones you've found |
| **Open Parties and Claims** | Claim chunks so friends can't (accidentally) wreck your base, and form parties |
| **Simple Voice Chat** | Proximity voice chat in game |
| **AntiXray** *(server)* | Hides ores from x-ray cheats |
| **Universal Graves** *(server)* | When you die, your items go into a grave instead of scattering |
| **Xaero's Minimap + World Map** | Minimap, full-screen map, waypoints |
| **JEI, Jade, AppleSkin** | Recipes, block/Pokémon info on hover, hunger/saturation preview |

### Performance and comfort
Sodium, Lithium, FerriteCore, ModernFix, ImmediatelyFast, Entity Culling, Iris + Complementary Reimagined (shaders), Mod Menu, Mouse Tweaks, Controlling.

### Libraries (pulled in automatically)
Fabric API, Fabric Language Kotlin, Accessories, Architectury API, Asymmetric Battles API, Athena, Balm, Chipped, Cloth Config API, Forge Config API Port, GeckoLib, Lithostitched, MezzConfig, OS Cobblemon Library, owo-lib, Polymer, Resourceful Lib, Searchables, Text Placeholder API, YetAnotherConfigLib.

`packwiz list -s client` / `packwiz list -s server` is the authoritative list. This README is the human summary.

---

## For the server

The server is itzg's [`docker-minecraft-server`](https://docker-minecraft-server.readthedocs.io/) as a rootless Podman Quadlet on mining-rack, and it pulls this pack from `PACKWIZ_URL`. It shares port 25565 with The Brass Line, The Brass Workshop and Cobbleverse Crew ([Xmidt/minecraft-cobbleverse-crew](https://github.com/Xmidt/minecraft-cobbleverse-crew)), so **only one of the four runs at a time**.

Files in [`server/`](server/) (they cover all four Minecraft servers on mining-rack):
- `minecraft-cobblemon.container`: the quadlet. Copy it to `~/.config/containers/systemd/`. No `[Install]`: nothing starts a Minecraft server at boot except `mc-boot.service`.
- `mc-swap`: switches between `brass-line`, `brass-workshop`, `cobblemon` and `cobbleverse`, refuses while anyone is online, and remembers the last server it started (`~/.local/state/mc-swap/active`).
- `mc-boot.service`: user unit that runs `mc-swap boot` at boot, which starts the last active server.
- `mc-control.py` + `mc-control.service`: status and switch API on port 8098 for Home Assistant (`GET /api/status`, `POST /api/switch` with a bearer token from `~/.config/mc-control/token`).

```bash
# one-time install on mining-rack (as the quadlet user)
mkdir -p ~/Podman/minecraft-cobblemon
cp server/minecraft-cobblemon.container ~/.config/containers/systemd/
install -m 755 server/mc-swap ~/.local/bin/mc-swap
install -m 755 server/mc-control.py ~/.local/bin/mc-control
cp server/mc-boot.service server/mc-control.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable mc-boot.service
systemctl --user enable --now mc-control.service

# switch servers
mc-swap cobblemon       # stops the running one (only with 0 players), starts Cobblemon
mc-swap brass-line
mc-swap brass-workshop
mc-swap status          # also shows which one starts at boot
```

The first start downloads Minecraft, Fabric and all the mods (a few minutes). Check with `podman logs -f minecraft-cobblemon` and wait for `Done (…)! For help, type "help"`.

---

## The Prism import zip

`prism/Cobble-Crew.zip` is built by `prism/build-instance.py` (instance.cfg, mmc-pack.json with Minecraft + Fabric from `pack.toml`, the packwiz bootstrap jar pinned by SHA-256, and servers.dat). `prism/` is in `.packwizignore`, so it is not part of the pack itself. **Rebuild and commit it** after changing the Fabric/Minecraft version in `pack.toml`, the server address or the memory default:

```bash
python3 prism/build-instance.py
```

Players who already imported keep their instance. Only the Fabric/Minecraft version would need changing by hand (Edit Instance → Version), or they re-import.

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
- **Side tags.** packwiz guesses `both` for many mods. Client-only mods (Sodium, Iris, UI mods, **Controlify** and its YACL) → `client`. Controlify tagged `both` crashed the Brass Line server. Mods whose Modrinth page says *client: unsupported* → `server`. Everything with blocks, items, Pokémon or worldgen → `both`.
- **Chipped needs Athena on both sides.** Athena looks client-only on Modrinth, but Chipped (pulled in by Legendary Monuments) hard-depends on it in `fabric.mod.json`, and Fabric enforces that on the server. Keep Athena on `both`.
- **Betas on purpose:** Radical Cobblemon Trainers, its API, CobbleDollars and Open Parties and Claims have only beta builds for 1.21.1. They were picked anyway because they're in the most-played Cobblemon packs (e.g. COBBLEVERSE).
- **Legendary Monuments 8.2 logs 4 loot-table errors** at startup (it refers to Cobblemon items that were renamed in 1.8). Those few dojo/tower chests have no loot. Harmless.
- **TMs are built into Cobblemon 1.8.** Don't add TMCraft or SimpleTMs.
