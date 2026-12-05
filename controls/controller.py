"""Draws an Xbox controller map as SVG. Used by build.py; no pack-specific data here."""
import html, os, sys

W, H = 1100, 640
BG = '#18181b'
CAT = {'move': '#2f5d8a', 'action': '#b8642a', 'item': '#3d7a45', 'view': '#6a4c93', 'system': '#a33a3a'}
CAT_NAME = {'move': 'Move', 'action': 'Buttons', 'item': 'Extra', 'view': 'View / display', 'system': 'Menu / pause / quit'}
OFF = '#3a3a40'
BODY, BODY_EDGE = '#26262b', '#46464f'


def esc(s):
    return html.escape(s, quote=True)


def b(s):
    return f'<tspan font-weight="700" fill="#fbbf24">{esc(s)}</tspan>'


# Controller element positions (centre x, y, shape, size, cap). DY shifts the controller down below the top labels.
CX, DY = W / 2, 40
EL = {
    'LT':    (CX - 175, 128 + DY, 'trig', 0, 'LT'),
    'RT':    (CX + 175, 128 + DY, 'trig', 0, 'RT'),
    'LB':    (CX - 165, 160 + DY, 'bump', 0, 'LB'),
    'RB':    (CX + 165, 160 + DY, 'bump', 0, 'RB'),
    'LS':    (CX - 140, 245 + DY, 'stick', 30, 'L'),
    'RS':    (CX + 70, 335 + DY, 'stick', 30, 'R'),
    'DUp':   (CX - 70, 312 + DY, 'pad', 0, '▲'),
    'DDown': (CX - 70, 358 + DY, 'pad', 0, '▼'),
    'DLeft': (CX - 93, 335 + DY, 'pad', 0, '◀'),
    'DRight':(CX - 47, 335 + DY, 'pad', 0, '▶'),
    'View':  (CX - 42, 245 + DY, 'small', 11, '⧉'),
    'Menu':  (CX + 42, 245 + DY, 'small', 11, '≡'),
    'Guide': (CX, 195 + DY, 'guide', 18, 'X'),
    'Y':     (CX + 140, 210 + DY, 'face', 17, 'Y'),
    'B':     (CX + 175, 245 + DY, 'face', 17, 'B'),
    'A':     (CX + 140, 280 + DY, 'face', 17, 'A'),
    'X':     (CX + 105, 245 + DY, 'face', 17, 'X'),
}
FACE_COLOUR = {'A': '#3f9b4b', 'B': '#c0392b', 'X': '#2e6fbf', 'Y': '#d4a017'}
# label slots: ('L'|'R', label y) on the sides, ('T', label x) above the controller centre
SLOT = {
    'LT': ('L', 126), 'LB': ('L', 176), 'LS': ('L', 236), 'DUp': ('L', 330), 'DLeft': ('L', 375),
    'DRight': ('L', 420), 'DDown': ('L', 465),
    'RT': ('R', 126), 'RB': ('R', 176), 'Y': ('R', 230), 'B': ('R', 276), 'A': ('R', 322), 'X': ('R', 368), 'RS': ('R', 420),
    'View': ('T', CX - 160), 'Guide': ('T', CX), 'Menu': ('T', CX + 160),
}
# extra waypoints so a line goes around neighbouring buttons (element -> points after leaving the element)
ROUTE = {
    'X': [(CX + 105, 302 + DY)],
    'DRight': [(CX - 47, 376 + DY)],
    'DDown': [(CX - 70, 384 + DY)],
}
NAME = {'LT': 'LT', 'RT': 'RT', 'LB': 'LB', 'RB': 'RB', 'LS': 'Left stick', 'RS': 'Right stick',
        'DUp': 'D-pad ▲', 'DDown': 'D-pad ▼', 'DLeft': 'D-pad ◀', 'DRight': 'D-pad ▶',
        'View': 'View (Back)', 'Menu': 'Menu (Start)', 'Guide': 'Guide (Xbox)', 'A': 'A', 'B': 'B', 'X': 'X', 'Y': 'Y'}


def body():
    # stylised Xbox controller outline
    p = (f'M {CX-210} 170 C {CX-250} 175 {CX-285} 240 {CX-300} 330 C {CX-318} 430 {CX-305} 505 {CX-250} 515 '
         f'C {CX-205} 522 {CX-180} 470 {CX-150} 420 C {CX-120} 385 {CX-60} 380 {CX} 380 '
         f'C {CX+60} 380 {CX+120} 385 {CX+150} 420 C {CX+180} 470 {CX+205} 522 {CX+250} 515 '
         f'C {CX+305} 505 {CX+318} 430 {CX+300} 330 C {CX+285} 240 {CX+250} 175 {CX+210} 170 '
         f'C {CX+120} 160 {CX-120} 160 {CX-210} 170 Z')
    return f'<path d="{p}" transform="translate(0 {DY})" fill="{BODY}" stroke="{BODY_EDGE}" stroke-width="3"/>'


def element(k, colour):
    x, y, shape, r, cap = EL[k]
    fill = colour or OFF
    if shape == 'trig':
        return (f'<rect x="{x-48}" y="{y-14}" width="96" height="26" rx="10" fill="{fill}"/>'
                f'<text x="{x}" y="{y+5}" font-size="13" font-weight="700" fill="#fff" text-anchor="middle">{cap}</text>')
    if shape == 'bump':
        return (f'<rect x="{x-60}" y="{y-10}" width="120" height="20" rx="9" fill="{fill}"/>'
                f'<text x="{x}" y="{y+5}" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">{cap}</text>')
    if shape == 'stick':
        return (f'<circle cx="{x}" cy="{y}" r="{r+8}" fill="#1c1c20" stroke="{BODY_EDGE}" stroke-width="2"/>'
                f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'
                f'<text x="{x}" y="{y+5}" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">{cap}</text>')
    if shape == 'pad':
        return (f'<rect x="{x-12}" y="{y-12}" width="24" height="24" rx="4" fill="{fill}"/>'
                f'<text x="{x}" y="{y+5}" font-size="12" fill="#fff" text-anchor="middle">{cap}</text>')
    if shape == 'face':
        ring = FACE_COLOUR[k]
        return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{ring}" stroke-width="3"/>'
                f'<text x="{x}" y="{y+6}" font-size="16" font-weight="800" fill="{ring if not colour else "#fff"}" text-anchor="middle">{cap}</text>')
    if shape == 'guide':
        return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="#e4e4e7" stroke-width="2"/>'
                f'<text x="{x}" y="{y+6}" font-size="16" font-weight="800" fill="#fff" text-anchor="middle">{cap}</text>')
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'
            f'<text x="{x}" y="{y+4}" font-size="11" fill="#fff" text-anchor="middle">{cap}</text>')


def controller(binds, title, subtitle, notes, names=None):
    names = {**CAT_NAME, **(names or {})}
    parts = [body()]
    lines, labels = [], []
    LX, RX = 30, W - 30
    for k, (side, pos) in SLOT.items():
        bnd = binds.get(k)
        x, y = EL[k][0], EL[k][1]
        tc = '#e4e4e7' if bnd else '#6b6b73'
        lc = '#71717a' if bnd else '#3f3f46'
        label = bnd[0] if bnd else '—'
        pts = [(x, y)] + ROUTE.get(k, [])
        if side == 'L':
            ax = LX + 250
            pts += [(ax + 22, pos - 4), (ax + 6, pos - 4)]
            labels.append(f'<text x="{ax}" y="{pos}" font-size="14" font-weight="600" fill="{tc}" text-anchor="end">{esc(label)}</text>'
                          f'<text x="{ax}" y="{pos+15}" font-size="11" fill="#71717a" text-anchor="end">{esc(NAME[k])}</text>')
        elif side == 'R':
            ax = RX - 250
            pts += [(ax - 22, pos - 4), (ax - 6, pos - 4)]
            labels.append(f'<text x="{ax}" y="{pos}" font-size="14" font-weight="600" fill="{tc}">{esc(label)}</text>'
                          f'<text x="{ax}" y="{pos+15}" font-size="11" fill="#71717a">{esc(NAME[k])}</text>')
        else:  # top
            ty = 98
            pts += [(pos, ty + 28), (pos, ty + 20)]
            labels.append(f'<text x="{pos}" y="{ty}" font-size="14" font-weight="600" fill="{tc}" text-anchor="middle">{esc(label)}</text>'
                          f'<text x="{pos}" y="{ty+15}" font-size="11" fill="#71717a" text-anchor="middle">{esc(NAME[k])}</text>')
        lines.append(f'<polyline points="{" ".join(f"{a:.0f},{c:.0f}" for a, c in pts)}" fill="none" stroke="{lc}" stroke-width="1.3"/>')
    parts += lines
    for k in EL:
        bnd = binds.get(k)
        parts.append(element(k, CAT[bnd[1]] if bnd else None))
    parts += labels
    # legend
    used = []
    for _, (_, c) in binds.items():
        if c not in used:
            used.append(c)
    ly, lx = 548 + DY + 10, 30
    for c in [k for k in CAT if k in used]:
        parts.append(f'<rect x="{lx}" y="{ly}" width="14" height="14" rx="3" fill="{CAT[c]}"/>')
        parts.append(f'<text x="{lx+20}" y="{ly+12}" font-size="13" fill="#d4d4d8">{esc(names[c])}</text>')
        lx += 34 + len(names[c]) * 7.2
    ny = ly + 36
    for n in notes:
        parts.append(f'<text x="30" y="{ny}" font-size="13.5" fill="#e4e4e7">{n}</text>')
        ny += 22
    height = ny + 12
    head = (f'<text x="30" y="44" font-size="24" font-weight="700" fill="#fafafa">{esc(title)}</text>'
            f'<text x="30" y="66" font-size="13.5" fill="#a1a1aa">{esc(subtitle)}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" '
            f'font-family="Inter, Noto Sans, DejaVu Sans, Helvetica, Arial, sans-serif">'
            f'<rect width="100%" height="100%" rx="12" fill="{BG}"/>{head}{"".join(parts)}</svg>')
