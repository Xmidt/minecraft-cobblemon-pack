"""Draws a keyboard cheat sheet as SVG. Used by build.py; no pack-specific data here."""
import html, os, sys

U = 58          # key unit in px
G = 5           # gap
PAD = 20

CAT = {  # fill, text
    'move':   ('#2f5d8a', '#ffffff'),
    'action': ('#b8642a', '#ffffff'),
    'item':   ('#3d7a45', '#ffffff'),
    'view':   ('#6a4c93', '#ffffff'),
    'system': ('#a33a3a', '#ffffff'),
}
CAT_NAME = {'move': 'Move', 'action': 'Action', 'item': 'Weapons / items / skills',
            'view': 'View / camera', 'system': 'Save / pause / menu'}
OFF_FILL, OFF_STROKE, OFF_TEXT = '#2a2a2e', '#3a3a40', '#6b6b73'
BG = '#18181b'

# layout: rows of (id, cap, width) ; None = gap of width
F = lambda n: (f'F{n}', f'F{n}', 1)
ROWS = [
    [('Esc', 'Esc', 1), (None, 0.6)] + [F(i) for i in range(1, 5)] + [(None, 0.4)] + [F(i) for i in range(5, 9)]
    + [(None, 0.4)] + [F(i) for i in range(9, 13)] + [(None, 0.4), ('PrtSc', 'PrtSc', 1), ('ScrLk', 'ScrLk', 1), ('Pause', 'Pause', 1)],
    [('`', '`', 1)] + [(c, c, 1) for c in '1234567890-='] + [('Bksp', 'Backspace', 2), (None, 0.4),
     ('Ins', 'Insert', 1), ('Home', 'Home', 1), ('PgUp', 'PgUp', 1)],
    [('Tab', 'Tab', 1.5)] + [(c, c, 1) for c in 'QWERTYUIOP[]'] + [('\\', '\\', 1.5), (None, 0.4),
     ('Del', 'Delete', 1), ('End', 'End', 1), ('PgDn', 'PgDn', 1)],
    [('Caps', 'Caps Lock', 1.75)] + [(c, c, 1) for c in "ASDFGHJKL;'"] + [('Enter', 'Enter', 2.25)],
    [('LShift', 'Shift', 2.25)] + [(c, c, 1) for c in 'ZXCVBNM,./'] + [('RShift', 'Shift', 2.75), (None, 1.4),
     ('Up', '↑', 1)],
    [('LCtrl', 'Ctrl', 1.25), ('LWin', 'Super', 1.25), ('LAlt', 'Alt', 1.25), ('Space', 'Space', 6.25),
     ('RAlt', 'AltGr', 1.25), ('RWin', 'Super', 1.25), ('Menu', 'Menu', 1.25), ('RCtrl', 'Ctrl', 1.25), (None, 0.4),
     ('Left', '←', 1), ('Down', '↓', 1), ('Right', '→', 1)],
]


def esc(s):
    return html.escape(s, quote=True)


def keyboard(binds, title, subtitle, notes, names=None):
    names = {**CAT_NAME, **(names or {})}
    parts = []
    y0 = PAD + 62
    maxx = 0
    for r, row in enumerate(ROWS):
        x = PAD
        y = y0 + r * (U + G) + (12 if r > 0 else 0)
        for item in row:
            if item[0] is None:
                x += item[1] * U
                continue
            kid, cap, w = item
            wpx = w * U - G
            b = binds.get(kid)
            if b:
                label, cat = b
                fill, tc = CAT[cat]
                parts.append(f'<rect x="{x}" y="{y}" width="{wpx}" height="{U-G}" rx="7" fill="{fill}"/>')
                parts.append(f'<text x="{x+6}" y="{y+14}" font-size="11" font-weight="700" fill="{tc}" opacity="0.75">{esc(cap)}</text>')
                lines = label.split('\n')
                fs = 11.5 if max(len(l) for l in lines) * 6.4 < wpx - 6 else 10
                cy = y + (U - G) / 2 + 9 - (len(lines) - 1) * (fs + 1) / 2
                for i, l in enumerate(lines):
                    parts.append(f'<text x="{x + wpx/2}" y="{cy + i*(fs+1)}" font-size="{fs}" font-weight="600" fill="{tc}" text-anchor="middle">{esc(l)}</text>')
            else:
                parts.append(f'<rect x="{x}" y="{y}" width="{wpx}" height="{U-G}" rx="7" fill="{OFF_FILL}" stroke="{OFF_STROKE}"/>')
                parts.append(f'<text x="{x+6}" y="{y+16}" font-size="11" fill="{OFF_TEXT}">{esc(cap)}</text>')
            x += w * U
        maxx = max(maxx, x)
    width = maxx + PAD
    ybot = y0 + len(ROWS) * (U + G) + 12 + 14
    # legend
    used = []
    for _, (_, c) in binds.items():
        if c not in used:
            used.append(c)
    lx = PAD
    for c in [k for k in CAT if k in used]:
        parts.append(f'<rect x="{lx}" y="{ybot}" width="14" height="14" rx="3" fill="{CAT[c][0]}"/>')
        parts.append(f'<text x="{lx+20}" y="{ybot+12}" font-size="13" fill="#d4d4d8">{esc(names[c])}</text>')
        lx += 34 + len(names[c]) * 7.2
    ny = ybot + 36
    for n in notes:
        parts.append(f'<text x="{PAD}" y="{ny}" font-size="13.5" fill="#e4e4e7">{n}</text>')
        ny += 22
    height = ny + PAD - 8
    head = (f'<text x="{PAD}" y="{PAD+24}" font-size="24" font-weight="700" fill="#fafafa">{esc(title)}</text>'
            f'<text x="{PAD}" y="{PAD+46}" font-size="13.5" fill="#a1a1aa">{esc(subtitle)}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" width="{width:.0f}" height="{height:.0f}" '
            f'font-family="Inter, Noto Sans, DejaVu Sans, Helvetica, Arial, sans-serif">'
            f'<rect width="100%" height="100%" rx="12" fill="{BG}"/>{head}{"".join(parts)}</svg>')


def b(s):  # bold span for notes
    return f'<tspan font-weight="700" fill="#fbbf24">{esc(s)}</tspan>'
