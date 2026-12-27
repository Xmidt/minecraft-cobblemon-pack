#!/usr/bin/env python3
"""Keyboard and controller maps for this pack.

Usage (from the repo root): python3 -I controls/build.py
Writes controls/cobble-crew-controls.svg and controls/cobble-crew-controller.svg, plus a PDF of each
when ImageMagick (`magick`) is installed. Keep the entries below in step with
prism/keybinds.json (keyboard) and controller-pack/ (controller), and rerun after a keymap change.
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from keyboard import keyboard, b  # noqa: E402
from controller import controller  # noqa: E402

GAMES = {}
MAPS = {}

# Keyboard (from prism/keybinds.json)
GAMES['cobble-crew'] = (
    {'W': ('Forward', 'move'), 'A': ('Left', 'move'), 'S': ('Back', 'move'), 'D': ('Right', 'move'),
     'Space': ('Jump', 'move'), 'LShift': ('Sneak', 'move'), 'LCtrl': ('Sprint', 'move'),
     'E': ('Inventory', 'action'), 'Q': ('Drop', 'action'), 'F': ('Off-hand', 'action'), 'T': ('Chat', 'action'),
     '/': ('Command', 'action'), 'Tab': ('Players\n(hold)', 'action'), **{str(i): (f'Hotbar {i}', 'action') for i in range(1, 10)},
     'R': ('Send out\nPokémon', 'item'), 'Z': ('Party ▲', 'item'), 'X': ('Party ▼', 'item'), 'C': ('Summary', 'item'),
     'V': ('PokéNav', 'item'), 'O': ('Hide\nparty', 'item'), 'LAlt': ('Ride look', 'item'), 'G': ('Ball\nodds', 'item'),
     'J': ('Battle\nlog', 'item'), 'K': ('Cobblebase\nsettings', 'item'), 'Y': ('Raid yes', 'item'), 'N': ('Raid no', 'item'),
     '`': ('Raid\nmouse', 'item'), ',': ('Follow\nme', 'item'),
     'M': ('World\nmap', 'view'), 'I': ('Big\nminimap', 'view'), 'B': ('New\nwaypoint', 'view'), 'U': ('Waypoint\nlist', 'view'),
     '[': ('Minimap\nsettings', 'view'), ']': ('Map\nsettings', 'view'), 'RShift': ('Map menus: confirm', 'view'),
     'P': ('Social', 'system'), "'": ('Claims', 'system'), ';': ('Party\nscreen', 'system'), 'H': ('Acces-\nsories', 'system'),
     'L': ('Trainer\nprogress', 'system'), 'Esc': ('Pause', 'system'), 'F1': ('Hide\nHUD', 'system'), 'F2': ('Screen-\nshot', 'system'),
     'F3': ('Debug', 'system'), 'F5': ('Camera', 'system'), 'F6': ('Shaders\non/off', 'system'), 'F7': ('Shader\npacks', 'system'),
     'F8': ('Catch\nHUD', 'system'), 'F9': ('Tweaks\nsettings', 'system'), 'F11': ('Full-\nscreen', 'system')},
    'Cobble Crew (Minecraft 1.21.1 Cobblemon pack)', 'Keymap from prism/keybinds.json, shipped in the Prism import zip. Every key does one thing.',
    [f'{b("Mouse:")} left attack / mine · right use / throw Poké Ball · middle pick block · wheel hotbar.',
     f'{b("Danish keyboard:")} ` = ½ · [ = Å · ] = ¨ · ; = Æ · \' = Ø · / = - (same physical keys).',
     f'{b("Numpad (Jade):")} 0 settings · 1 tooltip on/off · 2 fluids · 3 recipes · 4 uses. {b("Inventory (JEI):")} hover + R recipe, U uses, A bookmark.',
     f'{b("Unbound on purpose:")} voice chat keys, Cobblemon debug keys, creative hotbar save/load.'],
    {'move': 'Move', 'action': 'Minecraft', 'item': 'Pokémon', 'view': 'Map and waypoints', 'system': 'Friends, screen and settings'})

# Controller (Controlify defaults + controller-pack/)
MAPS['cobble-crew'] = (
    {'LS': ('Move · click: sprint', 'move'), 'RS': ('Look · click: sneak', 'move'), 'A': ('Jump', 'move'),
     'Y': ('Inventory', 'action'), 'X': ('Swap off-hand', 'action'), 'LT': ('Use / throw Poké Ball', 'action'),
     'RT': ('Attack / mine', 'action'), 'LB': ('Hotbar left', 'action'), 'RB': ('Hotbar right', 'action'),
     'DLeft': ('Drop item', 'action'),
     'B': ('Send out / call back Pokémon', 'item'), 'DUp': ('Previous party Pokémon', 'item'), 'DDown': ('Next party Pokémon', 'item'),
     'View': ('World map', 'view'),
     'DRight': ('Radial menu', 'system'), 'Menu': ('Pause', 'system')},
    'Cobble Crew (Controlify)', 'Controlify defaults + the cobble-crew-controller resource pack (switched on in the Prism import zip).',
    [f'{b("Radial menu")} (D-pad ▶, pick with the right stick): Summary · PokéNav · new waypoint · ball odds · battle log · chat · camera view · pick block.',
     f'{b("Battles:")} Battle Extras makes moves and Pokémon selectable with the stick and A. {b("Menus:")} A select, B back.',
     f'{b("Change buttons:")} Options → Controls → Controlify. A controller set up before the pack: Reset All Binds there.'],
    {'move': 'Move', 'action': 'Minecraft', 'item': 'Pokémon', 'view': 'Map', 'system': 'Menus'})

made = []
for slug, (binds, title, sub, notes, *rest) in GAMES.items():
    if slug != 'cobble-crew':
        continue
    p = os.path.join(HERE, f'{slug}-controls.svg')
    with open(p, 'w') as f:
        f.write(keyboard(binds, title, sub, notes, rest[0] if rest else None))
    made.append(p)
for slug, (binds, title, sub, notes, *rest) in MAPS.items():
    if slug != 'cobble-crew':
        continue
    p = os.path.join(HERE, f'{slug}-controller.svg')
    with open(p, 'w') as f:
        f.write(controller(binds, title, sub, notes, rest[0] if rest else None))
    made.append(p)
magick = shutil.which('magick')
for p in made:
    print(os.path.relpath(p))
    if magick:
        pdf = p[:-4] + '.pdf'
        subprocess.run([magick, '-density', '150', p, '-compress', 'zip', pdf], check=True)
        print(os.path.relpath(pdf))
if not magick:
    print('magick not found: SVGs only, PDFs not updated')
