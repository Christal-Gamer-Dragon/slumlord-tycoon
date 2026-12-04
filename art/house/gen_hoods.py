"""Slumlord Tycoon: house art for Silver Hills, Diamond Hills and Starlight District.
Each house: 800x600 scene + 256x256 icon, in four condition tiers. Flat cartoon, bold outlines.
Matches the look of gen_house.py (Rock Bottom ranch)."""
import math
import random
import sys
from pathlib import Path

INK = "#2B2420"
K = 1.0  # stroke multiplier (raised for icons, which are drawn scaled down)
TIERS = ["pristine", "worn", "shabby", "condemned"]

ENV = {
    0: dict(sky1="#BFE3F5", sky2="#EAF6FB", grass="#8CC35B", grass2="#7DB34E", leaf="#5FA24A", leaf2="#4C8A3C", trim="#F6F1E6"),
    1: dict(sky1="#C9DFE8", sky2="#EEF3F2", grass="#A4B95E", grass2="#93A851", leaf="#7FA04A", leaf2="#6A8B3E", trim="#E6DFCF"),
    2: dict(sky1="#D3D8CC", sky2="#ECECE2", grass="#B5AA5E", grass2="#A39752", leaf="#A39A4A", leaf2="#8E7F3C", trim="#D4CBB8"),
    3: dict(sky1="#BDBBAE", sky2="#DAD7C8", grass="#A0925E", grass2="#8E8152", leaf="#7A6A4A", leaf2="#665840", trim="#BDB4A2"),
}


def O(w=4):
    return f'stroke="{INK}" stroke-width="{w*K:.2f}" stroke-linejoin="round" stroke-linecap="round"'


def sw(w):
    return f"{w*K:.2f}"


def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def fade(c, lvl):
    return mix(c, "#8B8272", (0, .12, .25, .4)[lvl])


# ---------------------------------------------------------------- damage helpers
def boards(x, y, w, h, wood="#B08A5C"):
    out, n = [], 3 if h > 40 else 2
    for i in range(n):
        bh = (h - 8) / n
        by = y + 4 + i * bh
        ang = (-6, 4, -3)[i]
        cx, cy = x + w / 2, by + bh / 2
        out.append(f'<rect x="{x-7}" y="{by:.1f}" width="{w+14}" height="{bh-3:.1f}" rx="2" fill="{wood}" {O(3)} '
                   f'transform="rotate({ang} {cx:.1f} {cy:.1f})"/>')
    return "".join(out)


def tape_x(x, y, w, h):
    t = f'fill="#A9ADB0" stroke="#7D8286" stroke-width="{sw(2)}"'
    cx, cy = x + w / 2, y + h / 2
    L = math.hypot(w, h) + 8
    a = math.degrees(math.atan2(h, w))
    tw = max(8, min(w, h) * 0.16)
    return "".join(f'<rect x="{cx-L/2:.1f}" y="{cy-tw/2:.1f}" width="{L:.1f}" height="{tw:.1f}" {t} '
                   f'transform="rotate({s*a:.1f} {cx} {cy})"/>' for s in (1, -1))


def crack(x, y, s=1.0):
    return (f'<path d="M{x} {y} l{8*s} {10*s} l{-6*s} {9*s} l{10*s} {14*s}" stroke="{INK}" '
            f'stroke-width="{sw(2.5)}" fill="none"/>')


def notice(x, y, rot=-4):
    return (f'<g transform="rotate({rot} {x+20} {y+16})"><rect x="{x}" y="{y}" width="40" height="32" fill="#F2E15A" {O(3)}/>'
            f'<text x="{x+20}" y="{y+12}" font-family="Arial, Helvetica, sans-serif" font-size="6" font-weight="bold" '
            f'text-anchor="middle" fill="#B3261E">CONDEMNED</text>'
            f'<line x1="{x+5}" y1="{y+19}" x2="{x+35}" y2="{y+19}" stroke="{INK}" stroke-width="1.5"/>'
            f'<line x1="{x+5}" y1="{y+25}" x2="{x+29}" y2="{y+25}" stroke="{INK}" stroke-width="1.5"/></g>')


def tarp(pts, rope=True):
    d = " ".join(f"{x},{y}" for x, y in pts)
    out = f'<polygon points="{d}" fill="#3D7CC9" {O(3)}/>'
    if rope:
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
        out += (f'<path d="M{(x0*2+x3)/3:.0f} {(y0*2+y3)/3:.0f} L{(x1*2+x2)/3:.0f} {(y1*2+y2)/3:.0f} '
                f'M{(x0+x3*2)/3:.0f} {(y0+y3*2)/3:.0f} L{(x1+x2*2)/3:.0f} {(y1+y2*2)/3:.0f}" stroke="#2D5E9C" '
                f'stroke-width="{sw(3)}" fill="none"/>')
    return out


def streaks(x0, x1, y, lvl, n=None):
    out = []
    n = n if n is not None else lvl * 2
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / max(n, 1)
        out.append(f'<path d="M{x:.0f} {y} q4 {20+lvl*10} -2 {36+lvl*14}" stroke="#6E5E40" stroke-opacity=".25" '
                   f'stroke-width="{sw(6)}" fill="none" stroke-linecap="round"/>')
    return "".join(out)


def window_states(n, lvl, seed):
    r = random.Random(seed)
    if lvl == 0:
        return ["ok"] * n
    if lvl == 1:
        s = ["ok"] * n
        s[r.randrange(n)] = "broken"
        return s
    if lvl == 2:
        pool = ["boarded", "taped", "broken"] + ["ok"] * max(0, n - 3) + ["boarded"] * (n // 4)
        r.shuffle(pool)
        return pool[:n]
    pool = ["boarded"] * n
    for i in r.sample(range(n), max(1, n // 4)):
        pool[i] = "broken"
    return pool


def win(x, y, w, h, env, lvl, state="ok", arch=False, shutters=None, frame=None, mull=True, curtains=True):
    """A window; shutters is a colour or None. Damage set by state."""
    s = []
    frame = frame or env["trim"]
    if shutters:
        sw_ = max(12, w * 0.28)
        hang = {"broken": (-10, 0), "boarded": (0, 24), "taped": (-6, 0)}.get(state, (0, 0)) if lvl >= 1 else (0, 0)
        s.append(f'<rect x="{x-sw_-5:.1f}" y="{y}" width="{sw_:.1f}" height="{h}" fill="{shutters}" {O(3)} '
                 f'transform="rotate({hang[1]} {x-sw_-5:.1f} {y})"/>')
        s.append(f'<rect x="{x+w+5}" y="{y}" width="{sw_:.1f}" height="{h}" fill="{shutters}" {O(3)} '
                 f'transform="rotate({hang[0]} {x+w+5+sw_:.1f} {y})"/>')
    r = w / 2
    if arch:
        shape = lambda dx, dy, ww, hh: (f'M{dx} {dy+hh} L{dx} {dy+ww/2} A{ww/2} {ww/2} 0 0 1 {dx+ww} {dy+ww/2} '
                                        f'L{dx+ww} {dy+hh} Z')
        s.append(f'<path d="{shape(x-4, y-4, w+8, h+8)}" fill="{frame}" {O(3)}/>')
        s.append(f'<path d="{shape(x, y, w, h)}" fill="{"#9FD0E6" if lvl < 2 else "#7FA3B0"}" {O(3)}/>')
    else:
        s.append(f'<rect x="{x-4}" y="{y-4}" width="{w+8}" height="{h+8}" fill="{frame}" {O(3)}/>')
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{"#9FD0E6" if lvl < 2 else "#7FA3B0"}" {O(3)}/>')
    if lvl == 0 and curtains and not arch:
        s.append(f'<path d="M{x} {y} q{w*0.16:.1f} {h*0.5:.1f} {w*0.05:.1f} {h} h{-w*0.05:.1f} z" fill="#F3E7C9"/>')
        s.append(f'<path d="M{x+w} {y} q{-w*0.16:.1f} {h*0.5:.1f} {-w*0.05:.1f} {h} h{w*0.05:.1f} z" fill="#F3E7C9"/>')
    gy = y + (w / 2 if arch else 0)
    s.append(f'<path d="M{x+w*0.15:.1f} {y+h-8} L{x+w*0.3:.1f} {gy+8:.1f}" stroke="#fff" stroke-opacity=".55" '
             f'stroke-width="{sw(4)}" stroke-linecap="round"/>')
    if mull:
        s.append(f'<line x1="{x+w/2}" y1="{y}" x2="{x+w/2}" y2="{y+h}" stroke="{frame}" stroke-width="{sw(4)}"/>')
        my = gy + (h - (gy - y)) / 2 if arch else y + h / 2
        s.append(f'<line x1="{x}" y1="{my:.1f}" x2="{x+w}" y2="{my:.1f}" stroke="{frame}" stroke-width="{sw(4)}"/>')
        if arch:
            s.append(f'<line x1="{x}" y1="{gy:.1f}" x2="{x+w}" y2="{gy:.1f}" stroke="{frame}" stroke-width="{sw(4)}"/>')
    if state == "broken":
        cx, cy = x + w * 0.35, y + h * 0.4
        s.append(f'<path d="M{cx} {cy} l12 -9 M{cx} {cy} l-9 10 M{cx} {cy} l15 7 M{cx} {cy} l-5 -12" stroke="{INK}" '
                 f'stroke-width="{sw(2)}" fill="none"/>')
    if state == "taped":
        s.append(tape_x(x, y, w, h))
    if state == "boarded":
        s.append(boards(x, y + (w * 0.3 if arch else 0), w, h - (w * 0.3 if arch else 0)))
    return "".join(s)


def bush(cx, cy, r, env, dead=False):
    if dead:
        return (f'<path d="M{cx-r} {cy} L{cx-r*0.6} {cy-r*1.1} M{cx-r*0.3} {cy} L{cx-r*0.2} {cy-r*1.4} '
                f'M{cx+r*0.2} {cy} L{cx+r*0.5} {cy-r*1.2} M{cx+r*0.6} {cy} L{cx+r*1.0} {cy-r*0.8}" '
                f'stroke="#7A5A3A" stroke-width="{sw(3)}" fill="none" stroke-linecap="round"/>')
    return (f'<path d="M{cx-r*1.2} {cy} a{r*0.6} {r*0.6} 0 0 1 {r*0.3} {-r*0.9} a{r*0.7} {r*0.7} 0 0 1 {r*1.1} {-r*0.4} '
            f'a{r*0.6} {r*0.6} 0 0 1 {r*0.9} {r*0.4} a{r*0.5} {r*0.5} 0 0 1 {r*0.1} {r*0.9} z" fill="{env["leaf"]}" {O(3)}/>')


def topiary(cx, base, h, env, lvl):
    """Cone topiary in a planter; goes shaggy then dead."""
    pot = f'<path d="M{cx-14} {base-22} h28 l-4 22 h-20 z" fill="#C9C3B6" {O(3)}/>'
    if lvl == 3:
        return pot + (f'<path d="M{cx} {base-22} l0 {-h*0.6:.0f} M{cx} {base-40} l-12 -14 M{cx} {base-50} l10 -16" '
                      f'stroke="#7A5A3A" stroke-width="{sw(3)}" fill="none" stroke-linecap="round"/>')
    shag = (0, 3, 8, 0)[lvl]
    pts = [f"{cx},{base-22-h}"]
    for i in range(1, 6):
        t = i / 6
        pts.append(f"{cx + (h*0.32)*t + (shag if i % 2 else -shag*0.3):.0f},{base-22-h+h*t:.0f}")
    pts += [f"{cx + h*0.32:.0f},{base-22}", f"{cx - h*0.32:.0f},{base-22}"]
    for i in range(5, 0, -1):
        t = i / 6
        pts.append(f"{cx - (h*0.32)*t - (shag if i % 2 else -shag*0.3):.0f},{base-22-h+h*t:.0f}")
    return f'<polygon points="{" ".join(pts)}" fill="{env["leaf"]}" {O(3)}/>' + pot


# ---------------------------------------------------------------- environment
def defs_common(uid, p):
    return (f'<linearGradient id="sky{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["sky1"]}"/>'
            f'<stop offset="1" stop-color="{p["sky2"]}"/></linearGradient>')


def brick_pattern(pid, brick, mortar, w=40, h=20):
    return (f'<pattern id="{pid}" width="{w}" height="{h}" patternUnits="userSpaceOnUse">'
            f'<rect width="{w}" height="{h}" fill="{mortar}"/>'
            f'<rect x="1" y="1" width="{w-2}" height="{h/2-2}" rx="1" fill="{brick}"/>'
            f'<rect x="{-w/2+1}" y="{h/2+1}" width="{w-2}" height="{h/2-2}" rx="1" fill="{brick}"/>'
            f'<rect x="{w/2+1}" y="{h/2+1}" width="{w-2}" height="{h/2-2}" rx="1" fill="{brick}"/></pattern>')


def sky_and_lawn(env, lvl, rnd, W=800, H=600, ground=440):
    s = [f'<rect width="{W}" height="{H}" fill="url(#skyS)"/>']
    if lvl == 0:
        s.append('<circle cx="700" cy="70" r="34" fill="#FFE28A"/><circle cx="700" cy="70" r="48" fill="#FFE28A" opacity=".3"/>')
    clouds = [(560, 60, 1.0), (150, 50, 0.7)] if lvl < 2 else [(560, 60, 1.3), (300, 50, 1.2), (760, 100, 1.0), (90, 40, 1.0)]
    cc = "#FFFFFF" if lvl < 2 else "#A9A79C"
    for cx, cy, k in clouds:
        s.append(f'<g transform="translate({cx} {cy}) scale({k})" fill="{cc}" opacity=".9">'
                 '<ellipse cx="0" cy="10" rx="50" ry="16"/><circle cx="-18" cy="2" r="18"/><circle cx="12" cy="-4" r="24"/></g>')
    s.append(f'<rect x="0" y="{ground-14}" width="{W}" height="{H-ground+14}" fill="{env["grass"]}"/>')
    if lvl == 0:
        for i in range(0, W, 80):
            s.append(f'<polygon points="{i},{ground+4} {i+40},{ground+4} {i+40+(i-400)*0.25},{H} {i+(i-400)*0.25},{H}" '
                     f'fill="{env["grass2"]}" opacity=".5"/>')
    if lvl == 3:
        for _ in range(7):
            x, y = rnd.randint(20, 780), rnd.randint(ground + 40, 590)
            s.append(f'<ellipse cx="{x}" cy="{y}" rx="{rnd.randint(30,60)}" ry="{rnd.randint(8,14)}" fill="#8A7350" opacity=".7"/>')
    return "".join(s)


def walkway(x0, x1, ground, lvl, W=800, H=600):
    spread = 60
    s = [f'<polygon points="{x0},{ground} {x1},{ground} {x1+spread},{H} {x0-spread},{H}" fill="#CFCAC0" {O()}/>']
    for t in (0.3, 0.6, 0.9):
        y = ground + (H - ground) * t
        s.append(f'<line x1="{x0-spread*t:.0f}" y1="{y:.0f}" x2="{x1+spread*t:.0f}" y2="{y:.0f}" stroke="{INK}" '
                 f'stroke-opacity=".4" stroke-width="{sw(3)}"/>')
    mid = (x0 + x1) / 2
    if lvl >= 1:
        s.append(crack(mid - 10, ground + 30))
    if lvl >= 2:
        s.append(crack(mid + 14, ground + 100, -1))
        for dx, y in ((-20, ground + 70), (30, H - 14), (-40, H - 40)):
            s.append(f'<path d="M{mid+dx} {y} l-4 -14 M{mid+dx} {y} l2 -16 M{mid+dx} {y} l7 -11" stroke="#6E7A36" '
                     f'stroke-width="{sw(3)}" stroke-linecap="round"/>')
    return "".join(s)


def yard_junk(lvl, rnd, ground, avoid, couch_x=600, bags_x=40, W=800, H=600):
    """Leaves, weeds, trash bags, couch, tire, crow-free. avoid=(x0,x1) keeps the walkway clear."""
    s = []
    if lvl >= 1:
        for _ in range([0, 25, 45, 60][lvl]):
            x, y = rnd.randint(10, W - 10), rnd.randint(ground + 10, H - 5)
            if avoid[0] - 40 < x < avoid[1] + 40:
                continue
            c = rnd.choice(["#B36B2C", "#C98A3A", "#8A5A2C"])
            s.append(f'<ellipse cx="{x}" cy="{y}" rx="6" ry="3" fill="{c}" transform="rotate({rnd.randint(0,180)} {x} {y})"/>')
    if lvl >= 2:
        for _ in range(14 if lvl == 2 else 22):
            x, y = rnd.randint(10, W - 10), rnd.randint(ground + 15, H - 5)
            if avoid[0] - 50 < x < avoid[1] + 50:
                continue
            s.append(f'<path d="M{x} {y} l-6 -18 M{x} {y} l1 -24 M{x} {y} l8 -16" stroke="#6E7A36" stroke-width="{sw(3)}" '
                     f'stroke-linecap="round"/>')
        bags = [bags_x, bags_x + 34] if lvl == 2 else [bags_x, bags_x + 34, bags_x + 68]
        for i, x in enumerate(bags):
            c = ("#2E2E30", "#3A3A3C")[i % 2]
            s.append(f'<path d="M{x-18} {H-15} q-4 -34 18 -40 q22 6 18 40 z" fill="{c}" {O(3)}/>'
                     f'<path d="M{x-4} {H-55} l4 -8 l4 8" stroke="{INK}" stroke-width="{sw(3)}" fill="none"/>')
    if lvl == 3:
        s.append(f'<g transform="translate({couch_x} {H-82}) rotate(-4) scale(0.8)">'
                 f'<rect x="0" y="0" width="150" height="40" rx="10" fill="#8C6A8A" {O(3)}/>'
                 f'<rect x="-10" y="26" width="170" height="34" rx="10" fill="#7A5878" {O(3)}/>'
                 f'<rect x="-16" y="14" width="26" height="46" rx="8" fill="#8C6A8A" {O(3)}/>'
                 f'<rect x="140" y="14" width="26" height="46" rx="8" fill="#8C6A8A" {O(3)}/>'
                 f'<path d="M50 36 q8 -10 20 -2 q-4 10 -20 2 z" fill="#E8DDC0" {O(3)}/></g>')
        tx = bags_x + 150
        s.append(f'<ellipse cx="{tx}" cy="{H-22}" rx="30" ry="12" fill="#2A2A2C" {O(3)}/>'
                 f'<ellipse cx="{tx}" cy="{H-24}" rx="14" ry="5" fill="#A0925E"/>')
    return "".join(s)


def crow(x, y):
    return (f'<g transform="translate({x} {y})"><path d="M0 0 q10 -16 26 -10 l10 -4 l-6 8 q4 10 -10 14 l-4 8 l-3 -8 '
            f'q-12 2 -13 -8 z" fill="#1E1C22"/><circle cx="23" cy="-8" r="1.8" fill="#F2E15A"/></g>')


# ---------------------------------------------------------------- SILVER HILLS
# Two-storey house with a double-height porch, four big columns, an upstairs balcony
# with iron railing and a centre gable with a round window.
def silver(lvl, rnd):
    env = ENV[lvl]
    up, low = fade("#C9DAE6", lvl), fade("#EFE3C6", lvl)
    roof, roof2 = fade("#56606E", lvl), fade("#47505D", lvl)
    col = fade("#FBF8F0", lvl)
    door = fade("#2F7A78", lvl)
    sh = fade("#2F4058", lvl)
    s = []
    # walls
    s.append(f'<rect x="140" y="196" width="520" height="244" fill="{up}" {O()}/>')
    for y in range(208, 300, 12):
        s.append(f'<line x1="142" y1="{y}" x2="658" y2="{y}" stroke="{mix(up, INK, .15)}" stroke-width="{sw(2)}"/>')
    s.append(f'<rect x="140" y="300" width="520" height="140" fill="{low}" {O()}/>')
    s.append(f'<rect x="142" y="198" width="516" height="22" fill="#000" opacity=".12"/>')
    s.append(f'<rect x="142" y="308" width="516" height="20" fill="#000" opacity=".12"/>')
    if lvl:
        s.append(streaks(160, 640, 222, lvl))
        s.append(streaks(170, 630, 330, lvl, n=lvl))
    st = window_states(7, lvl, 11)
    # upstairs windows + centre french door
    s.append(win(180, 216, 56, 62, env, lvl, st[0], shutters=sh))
    s.append(win(564, 216, 56, 62, env, lvl, st[1], shutters=sh))
    s.append(win(372, 214, 56, 78, env, lvl, st[2]))
    # downstairs big windows
    s.append(win(176, 340, 84, 72, env, lvl, st[3], shutters=sh))
    s.append(win(540, 340, 84, 72, env, lvl, st[4], shutters=sh))
    # door with fanlight and sidelights
    s.append(f'<path d="M362 440 L362 352 A38 38 0 0 1 438 352 L438 440 Z" fill="{env["trim"]}" {O(3)}/>')
    s.append(f'<path d="M376 352 A24 24 0 0 1 424 352 Z" fill="#9FD0E6" {O(3)}/>')
    s.append(f'<rect x="368" y="358" width="8" height="78" fill="#9FD0E6" {O(2)}/><rect x="424" y="358" width="8" height="78" fill="#9FD0E6" {O(2)}/>')
    s.append(f'<rect x="380" y="356" width="40" height="84" fill="{door}" {O(3)}/>')
    s.append(f'<line x1="400" y1="356" x2="400" y2="440" stroke="{INK}" stroke-width="{sw(2)}"/>')
    s.append(f'<circle cx="394" cy="400" r="3" fill="#E8C25A"/><circle cx="406" cy="400" r="3" fill="#E8C25A"/>')
    if lvl == 3:
        s.append(notice(381, 380))
    # roof (hip) + centre gable
    sag = (0, 0, 5, 14)[lvl]
    s.append(f'<path d="M100 200 L700 200 L590 132 Q400 {132+sag} 210 132 Z" fill="{roof}" {O()}/>')
    for y in (150, 168, 186):
        t = (200 - y) / 68
        s.append(f'<line x1="{100+110*t:.0f}" y1="{y}" x2="{700-110*t:.0f}" y2="{y}" stroke="{roof2}" stroke-width="{sw(3)}"/>')
    for k in range([0, 2, 5, 8][lvl]):
        x, y = rnd.randint(170, 620), rnd.choice((152, 170, 188))
        if 300 < x < 500:
            continue
        s.append(f'<rect x="{x}" y="{y-1}" width="26" height="13" fill="#2A2530"/>')
    s.append(f'<path d="M286 202 L400 116 L514 202 Z" fill="{fade("#F3EEE2", lvl)}" {O()}/>')
    s.append(f'<path d="M272 206 L400 108 L528 206" fill="none" stroke="{roof}" stroke-width="{sw(14)}" stroke-linejoin="round"/>')
    s.append(f'<path d="M272 206 L400 108 L528 206" fill="none" {O()}/>')
    # round gable window
    s.append(f'<circle cx="400" cy="162" r="22" fill="{env["trim"]}" {O(3)}/><circle cx="400" cy="162" r="16" fill="#9FD0E6" {O(3)}/>')
    s.append(f'<path d="M384 162 h32 M400 146 v32" stroke="{env["trim"]}" stroke-width="{sw(3)}"/>')
    if lvl >= 2:
        s.append(boards(386, 150, 28, 24) if lvl == 3 else tape_x(386, 148, 28, 28))
    if lvl >= 2:
        tw = 120 if lvl == 2 else 170
        s.append(tarp([(540, 140), (540 + tw * 0.6, 146), (540 + tw * 0.75, 196), (530, 192)]))
    # fascia
    s.append(f'<rect x="96" y="196" width="608" height="10" fill="{env["trim"]}" {O(3)}/>')
    # balcony floor / beam
    s.append(f'<rect x="110" y="294" width="580" height="16" fill="{env["trim"]}" {O(3)}/>')
    # balcony railing between the columns
    gaps = {0: [], 1: [(600, 640)], 2: [(200, 260), (580, 650)], 3: [(140, 280), (440, 520), (560, 660)]}[lvl]
    s.append(f'<line x1="120" y1="252" x2="680" y2="252" stroke="{INK}" stroke-width="{sw(5)}"/>')
    for x in range(126, 680, 12):
        if any(a < x < b for a, b in gaps):
            continue
        s.append(f'<line x1="{x}" y1="252" x2="{x}" y2="294" stroke="{INK}" stroke-width="{sw(2.5)}"/>')
    for a, b in gaps:
        s.append(f'<rect x="{a}" y="248" width="{b-a}" height="8" fill="{up}"/>')
        s.append(f'<path d="M{a} 252 l6 8 M{b} 252 l-5 10" stroke="{INK}" stroke-width="{sw(4)}"/>')
    if lvl == 3:
        # mattress dumped on the balcony
        s.append(f'<rect x="452" y="266" width="70" height="26" rx="6" fill="#E8DCC0" {O(3)} transform="rotate(-8 487 279)"/>')
        s.append(f'<circle cx="474" cy="276" r="5" fill="#C9A86A" opacity=".8"/>')
    # columns (two-storey)
    cols = [(120, 0), (300, 0), (482, 0), (662, 0)]
    if lvl == 1:
        cols[3] = (662, 1.5)
    if lvl == 2:
        cols[0] = (120, 4)
    for x, lean in cols:
        if lvl == 3 and x == 482:
            # snapped column: stump + fallen piece
            s.append(f'<rect x="{x}" y="380" width="18" height="60" fill="{col}" {O(3)}/>')
            s.append(f'<path d="M{x} 380 l5 -8 l4 6 l5 -9 l4 11 z" fill="{col}" {O(3)}/>')
            s.append(f'<rect x="{x}" y="206" width="18" height="70" fill="{col}" {O(3)}/>')
            s.append(f'<path d="M{x} 276 l6 8 l5 -6 l7 7 l0 -9 z" fill="{col}" {O(3)}/>')
            continue
        s.append(f'<g transform="rotate({lean} {x+9} 440)"><rect x="{x}" y="206" width="18" height="234" fill="{col}" {O(3)}/>'
                 f'<rect x="{x-4}" y="204" width="26" height="8" fill="{col}" {O(3)}/>'
                 f'<rect x="{x-4}" y="430" width="26" height="10" fill="{col}" {O(3)}/>'
                 f'<line x1="{x+6}" y1="216" x2="{x+6}" y2="428" stroke="{INK}" stroke-opacity=".2" stroke-width="{sw(2)}"/></g>')
    if lvl >= 2:
        s.append(crack(150, 360))
    # porch step
    s.append(f'<rect x="350" y="438" width="100" height="10" fill="#C9C3B6" {O(3)}/>')
    # shrubs
    if lvl < 3:
        for cx in (180, 250, 560, 630):
            s.append(bush(cx, 444, 22, env, dead=(lvl == 2 and cx in (250, 560))))
    return "".join(s), (370, 430), dict(crow=(520, 102), bbox=(96, 100, 704, 448))


def silver_scene_extra(lvl, rnd):
    """Lamp post beside the walk (instead of a mailbox)."""
    env = ENV[lvl]
    rot = (0, 0, 6, -40)[lvl]
    lamp = "#FFE9A8" if lvl < 2 else "#8E8A7C"
    return (f'<g transform="rotate({rot} 560 570)"><rect x="555" y="470" width="10" height="100" fill="#3A3A3E" {O(3)}/>'
            f'<path d="M544 470 h32 l-6 -28 h-20 z" fill="{lamp}" {O(3)}/><path d="M548 442 h24 l-12 -10 z" fill="#3A3A3E" {O(3)}/></g>')


# ---------------------------------------------------------------- DIAMOND HILLS
# One-and-a-half storey brick house: a tall front gable wing with a big arched window,
# a long porch and two roof dormers with little iron balconies.
def diamond(lvl, rnd):
    env = ENV[lvl]
    brick, mortar = fade("#C98B57", lvl), fade("#EADBC4", lvl)
    roof, roof2 = fade("#5A6478", lvl), fade("#4A5366", lvl)
    dorm = fade("#EFE4CF", lvl)
    door = fade("#7A2E3A", lvl)
    s = []
    # main brick body
    s.append(f'<rect x="300" y="300" width="400" height="140" fill="url(#brickD)" {O()}/>')
    if lvl:
        s.append(streaks(320, 690, 320, lvl, n=lvl + 1))
    # main roof
    sag = (0, 0, 5, 14)[lvl]
    s.append(f'<path d="M280 306 L730 306 L650 170 Q500 {170+sag} 360 170 Z" fill="{roof}" {O()}/>')
    for y in (194, 222, 250, 278):
        t = (306 - y) / 136
        s.append(f'<line x1="{280+80*t:.0f}" y1="{y}" x2="{730-80*t:.0f}" y2="{y}" stroke="{roof2}" stroke-width="{sw(3)}"/>')
    for k in range([0, 2, 5, 8][lvl]):
        x, y = rnd.randint(330, 690), rnd.choice((196, 224, 252, 280))
        s.append(f'<rect x="{x}" y="{y}" width="26" height="14" fill="#2A2530"/>')
    if lvl >= 2:
        tw = 110 if lvl == 2 else 160
        s.append(tarp([(560, 236), (560 + tw * 0.7, 240), (560 + tw * 0.8, 296), (548, 292)]))
    # chimney
    s.append(f'<rect x="620" y="128" width="34" height="60" fill="url(#brickD)" {O(3)}/><rect x="614" y="122" width="46" height="10" fill="{mortar}" {O(3)}/>')
    if lvl == 3:
        s.append(f'<path d="M620 128 l8 -10 l6 8 l10 -12 l10 14 z" fill="url(#brickD)" {O(3)}/>')
    # dormers with balconies
    st = window_states(6, lvl, 23)
    for i, dx in enumerate((410, 540)):
        s.append(f'<rect x="{dx}" y="196" width="80" height="78" fill="{dorm}" {O(3)}/>')
        s.append(f'<path d="M{dx-10} 200 L{dx+40} 158 L{dx+90} 200 Z" fill="{roof}" {O(3)}/>')
        s.append(win(dx + 20, 206, 40, 60, env, lvl, st[i], arch=True))
        rail_ok = not (lvl >= 2 and i == 1) and not (lvl == 3)
        s.append(f'<rect x="{dx-6}" y="272" width="92" height="8" fill="{env["trim"]}" {O(2.5)}/>')
        if rail_ok or lvl == 2:
            s.append(f'<line x1="{dx-4}" y1="244" x2="{dx+84}" y2="{244 if rail_ok else 256}" stroke="{INK}" stroke-width="{sw(4)}"/>')
            for x in range(dx, dx + 84, 10):
                if not rail_ok and x > dx + 40:
                    continue
                s.append(f'<line x1="{x}" y1="246" x2="{x}" y2="272" stroke="{INK}" stroke-width="{sw(2)}"/>')
    if lvl == 3:
        s.append(crow(560, 150))
    # porch roof line + posts
    s.append(f'<rect x="290" y="300" width="430" height="10" fill="{env["trim"]}" {O(3)}/>')
    s.append(f'<rect x="302" y="310" width="396" height="18" fill="#000" opacity=".13"/>')
    # windows + door on main body
    s.append(win(330, 346, 76, 62, env, lvl, st[2]))
    s.append(win(596, 346, 76, 62, env, lvl, st[3]))
    s.append(f'<rect x="466" y="330" width="68" height="110" fill="{env["trim"]}" {O(3)}/>')
    s.append(f'<rect x="476" y="340" width="48" height="100" fill="{door}" {O(3)}/>')
    s.append(f'<path d="M484 352 h32 v26 h-32 z M484 390 h32 v38 h-32 z" fill="none" stroke="{INK}" stroke-opacity=".35" stroke-width="{sw(2.5)}"/>')
    s.append(f'<circle cx="516" cy="392" r="3.5" fill="#E8C25A"/>')
    if lvl == 3:
        s.append(notice(480, 360))
    posts = [(432, 0), (562, 0), (688, 0)]
    if lvl == 2:
        posts[1] = (562, 5)
    for x, lean in posts if lvl < 3 else [(432, 0), (688, 10)]:
        s.append(f'<rect x="{x}" y="310" width="10" height="130" fill="{env["trim"]}" {O(3)}/>'.replace(
            "/>", f' transform="rotate({lean} {x+5} 440)"/>'))
    # front gable wing (left)
    s.append(f'<rect x="80" y="250" width="220" height="190" fill="url(#brickD)" {O()}/>')
    s.append(f'<path d="M80 254 L190 {150+sag} L300 254 Z" fill="url(#brickD)" {O()}/>')
    s.append(f'<path d="M62 262 L190 {140+sag} L318 262" fill="none" stroke="{roof}" stroke-width="{sw(16)}" stroke-linejoin="round"/>')
    s.append(f'<path d="M62 262 L190 {140+sag} L318 262" fill="none" {O()}/>')
    s.append(win(128, 290, 124, 130, env, lvl, st[4], arch=True))
    s.append(f'<rect x="118" y="422" width="144" height="10" fill="{mortar}" {O(3)}/>')
    if lvl >= 2:
        s.append(crack(100, 300, 1.2))
    if lvl:
        s.append(streaks(100, 280, 270, lvl, n=lvl))
    # foundation planting
    if lvl < 3:
        for cx in (110, 290, 360, 640):
            s.append(bush(cx, 444, 22, env, dead=(lvl == 2 and cx in (290, 640))))
    s.append(f'<rect x="460" y="438" width="80" height="10" fill="#C9C3B6" {O(3)}/>')
    return "".join(s), (474, 526), dict(bbox=(56, 118, 734, 448))


def diamond_scene_extra(lvl, rnd):
    """Tall cypress on the right."""
    env = ENV[lvl]
    if lvl == 3:
        return (f'<path d="M760 470 L760 250 M760 330 l-24 -30 M760 300 l20 -36 M760 380 l-26 -18" stroke="#5E4A3C" '
                f'stroke-width="{sw(7)}" fill="none" stroke-linecap="round"/>')
    out = f'<rect x="752" y="420" width="16" height="50" fill="#5E4A3C" {O(3)}/>'
    for i, (w, y) in enumerate(((64, 300), (54, 250), (40, 200))):
        if lvl == 2 and i == 2:
            continue
        out += f'<path d="M{760-w} {y+140} Q760 {y-40} {760+w} {y+140} Z" fill="{env["leaf2"] if i % 2 else env["leaf"]}" {O(3)}/>'
    return out


# ---------------------------------------------------------------- STARLIGHT DISTRICT
# Fictional grand estate: champagne-pink stucco, a gold-tipped dome, six slim columns under
# a pediment, round-window wings with balustrades, a fountain and a sweeping stair.
def starlight(lvl, rnd):
    env = ENV[lvl]
    wall = fade("#F2DCD0", lvl)
    wall2 = fade("#E6C9BA", lvl)
    stone = fade("#FBF4EA", lvl)
    gold = fade("#D9A93E", lvl)
    roof = fade("#6A7A8C", lvl)
    s = []
    # dome (behind)
    if lvl < 3:
        s.append(f'<rect x="364" y="86" width="72" height="40" fill="{stone}" {O(3)}/>')
        for x in range(372, 436, 14):
            s.append(f'<rect x="{x}" y="96" width="6" height="22" rx="3" fill="#7FA3B0" {O(2)}/>')
        s.append(f'<path d="M356 88 A44 44 0 0 1 444 88 Z" fill="{roof}" {O(3)}/>')
        s.append(f'<path d="M378 70 a28 28 0 0 1 16 -14" stroke="#fff" stroke-opacity=".3" stroke-width="{sw(5)}" fill="none"/>')
        s.append(f'<line x1="400" y1="44" x2="400" y2="22" stroke="{gold}" stroke-width="{sw(4)}"/><circle cx="400" cy="20" r="7" fill="{gold}" {O(2.5)}/>')
        if lvl == 2:
            s.append(tarp([(372, 62), (420, 52), (436, 86), (366, 88)], rope=False))
    else:
        # caved-in dome: broken ribs
        s.append(f'<rect x="364" y="96" width="72" height="30" fill="{stone}" {O(3)}/>')
        s.append(f'<path d="M356 98 L372 70 L384 86 L396 60 L410 84 L424 66 L444 98 Z" fill="{roof}" {O(3)}/>')
        s.append(f'<line x1="430" y1="60" x2="452" y2="30" stroke="{gold}" stroke-width="{sw(4)}"/>')
        s.append(crow(410, 64))
    # wings
    for wx in (90, 510):
        s.append(f'<rect x="{wx}" y="226" width="200" height="214" fill="{wall}" {O()}/>')
        s.append(f'<rect x="{wx-6}" y="214" width="212" height="14" fill="{stone}" {O(3)}/>')
        # balustrade
        missing = {0: [], 1: [3], 2: [2, 5, 9], 3: [1, 2, 3, 6, 7, 10, 11]}[lvl]
        s.append(f'<rect x="{wx-4}" y="190" width="208" height="8" fill="{stone}" {O(3)}/>')
        for i, x in enumerate(range(wx + 4, wx + 200, 16)):
            if i in missing:
                continue
            s.append(f'<path d="M{x} 198 h8 q-4 8 0 16 h-8 q4 -8 0 -16 z" fill="{stone}" {O(2)}/>')
        if lvl == 3:
            s.append(f'<rect x="{wx+30}" y="186" width="60" height="8" fill="{stone}" {O(3)}/>')  # sagging rail piece
        s.append(f'<rect x="{wx}" y="316" width="200" height="8" fill="{wall2}"/>')
    if lvl:
        s.append(streaks(100, 280, 232, lvl, n=lvl))
        s.append(streaks(520, 700, 232, lvl, n=lvl))
    st = window_states(12, lvl, 37)
    k = 0
    for wx in (90, 510):
        for j, x in enumerate((wx + 20, wx + 80, wx + 140)):
            # upper: round windows; lower: tall arched windows with hood
            s.append(f'<circle cx="{x+20}" cy="272" r="22" fill="{stone}" {O(3)}/>')
            s.append(f'<circle cx="{x+20}" cy="272" r="16" fill="{"#9FD0E6" if lvl < 2 else "#7FA3B0"}" {O(3)}/>')
            stt = st[k]; k += 1
            if stt == "boarded":
                s.append(boards(x + 4, 258, 32, 28))
            elif stt == "taped":
                s.append(tape_x(x + 6, 258, 28, 28))
            elif stt == "broken":
                s.append(f'<path d="M{x+14} 266 l10 -6 M{x+14} 266 l-6 9 M{x+14} 266 l12 6" stroke="{INK}" stroke-width="{sw(2)}"/>')
            s.append(win(x, 342, 40, 74, env, lvl, st[k], arch=True, frame=stone)); k += 1
            s.append(f'<path d="M{x-8} 340 L{x+20} 326 L{x+48} 340 Z" fill="{stone}" {O(2.5)}/>')
    # centre block
    s.append(f'<rect x="290" y="196" width="220" height="244" fill="{wall2}" {O()}/>')
    s.append(f'<path d="M386 440 L386 350 A26 26 0 0 1 414 350 L414 440 Z" fill="{env["trim"]}" {O(3)}/>')
    s.append(f'<path d="M372 440 L372 356 A28 28 0 0 1 428 356 L428 440 Z" fill="{fade("#2D3B5A", lvl)}" {O(3)}/>')
    s.append(f'<path d="M380 356 A20 20 0 0 1 420 356 Z" fill="#9FD0E6" {O(2.5)}/>')
    s.append(f'<line x1="400" y1="360" x2="400" y2="440" stroke="{gold}" stroke-width="{sw(2.5)}"/>')
    s.append(f'<circle cx="393" cy="402" r="3" fill="{gold}"/><circle cx="407" cy="402" r="3" fill="{gold}"/>')
    s.append(win(312, 236, 34, 56, env, lvl, st[0] if lvl < 3 else "boarded", arch=True, frame=stone))
    s.append(win(454, 236, 34, 56, env, lvl, st[1], arch=True, frame=stone))
    if lvl == 3:
        s.append(notice(380, 386, 3))
    # lantern
    s.append(f'<line x1="400" y1="222" x2="400" y2="300" stroke="{INK}" stroke-width="{sw(2)}"/>')
    s.append(f'<path d="M392 300 h16 l-3 18 h-10 z" fill="{"#FFE9A8" if lvl < 2 else "#8E8A7C"}" {O(2.5)}/>')
    # pediment + entablature
    s.append(f'<rect x="276" y="186" width="248" height="18" fill="{stone}" {O(3)}/>')
    s.append(f'<path d="M270 188 L400 116 L530 188 Z" fill="{stone}" {O()}/>')
    s.append(f'<path d="M298 180 L400 128 L502 180 Z" fill="{wall2}" {O(2.5)}/>')
    s.append(f'<path d="M386 168 l14 -22 l14 22 l-14 -6 z" fill="{gold}" {O(2)}/>')  # star ornament
    if lvl >= 2:
        s.append(crack(330, 166))
    # six slim columns
    xs = [300, 336, 372, 414, 450, 486]
    for i, x in enumerate(xs):
        if lvl == 3 and i in (1, 4):
            s.append(f'<rect x="{x}" y="396" width="14" height="44" fill="{stone}" {O(3)}/>')
            s.append(f'<path d="M{x} 396 l4 -7 l3 5 l4 -8 l3 10 z" fill="{stone}" {O(2.5)}/>')
            s.append(f'<rect x="{x}" y="206" width="14" height="40" fill="{stone}" {O(3)}/>')
            continue
        lean = 3 if (lvl == 2 and i == 5) else 0
        s.append(f'<g transform="rotate({lean} {x+7} 440)"><rect x="{x}" y="206" width="14" height="230" fill="{stone}" {O(3)}/>'
                 f'<rect x="{x-3}" y="204" width="20" height="7" fill="{stone}" {O(2.5)}/>'
                 f'<rect x="{x-3}" y="430" width="20" height="8" fill="{stone}" {O(2.5)}/></g>')
    if lvl == 3:
        # fallen column drum on the steps
        s.append(f'<rect x="330" y="446" width="90" height="16" rx="6" fill="{stone}" {O(3)} transform="rotate(-5 375 454)"/>')
    # stair
    for i, (x0, x1) in enumerate(((290, 510), (276, 524), (262, 538))):
        s.append(f'<rect x="{x0}" y="{438+i*8}" width="{x1-x0}" height="8" fill="{stone}" {O(2.5)}/>')
    # topiaries by the door
    for cx in (250, 550):
        s.append(topiary(cx, 452, 70, env, lvl))
    # hedges along wings
    if lvl < 3:
        for cx in (130, 200, 600, 670):
            s.append(bush(cx, 444, 20, env, dead=(lvl == 2 and cx in (200, 600))))
    return "".join(s), (372, 428), dict(bbox=(84, 12, 716, 462), ground=462)


def fountain(cx, cy, lvl):
    water = "#8CCFE8" if lvl < 2 else ("#7E9A6A" if lvl == 2 else None)
    stone = fade("#FBF4EA", lvl)
    s = [f'<ellipse cx="{cx}" cy="{cy}" rx="70" ry="18" fill="{stone}" {O(3)}/>']
    s.append(f'<ellipse cx="{cx}" cy="{cy-2}" rx="60" ry="12" fill="{water or "#8A7350"}"/>')
    s.append(f'<rect x="{cx-7}" y="{cy-50}" width="14" height="46" fill="{stone}" {O(3)}/>')
    s.append(f'<ellipse cx="{cx}" cy="{cy-50}" rx="26" ry="7" fill="{stone}" {O(3)}/>')
    if lvl == 0:
        s.append(f'<path d="M{cx} {cy-58} q-26 -10 -32 34 M{cx} {cy-58} q26 -10 32 34 M{cx} {cy-58} v-14" stroke="#8CCFE8" '
                 f'stroke-width="{sw(4)}" fill="none" stroke-linecap="round"/>')
    if lvl == 1:
        s.append(f'<path d="M{cx} {cy-58} q-14 -4 -18 18" stroke="#8CCFE8" stroke-width="{sw(3)}" fill="none"/>')
    if lvl == 3:
        s.append(f'<path d="M{cx-30} {cy-4} l12 -5 l8 4" stroke="{INK}" stroke-width="{sw(2)}" fill="none"/>')
        s.append(f'<ellipse cx="{cx+22}" cy="{cy-3}" rx="12" ry="5" fill="#2A2A2C"/>')  # tire in the basin
    return "".join(s)


def starlight_scene_extra(lvl, rnd):
    return fountain(140, 540, lvl) + gate_posts(lvl)


def gate_posts(lvl):
    stone = fade("#FBF4EA", lvl)
    gold = fade("#D9A93E", lvl)
    out = []
    for x in (262, 538):
        rot = -14 if (lvl == 3 and x == 538) else 0
        out.append(f'<g transform="rotate({rot} {x} 600)"><rect x="{x-14}" y="500" width="28" height="100" fill="{stone}" {O(3)}/>'
                   f'<rect x="{x-18}" y="494" width="36" height="10" fill="{stone}" {O(3)}/>'
                   f'<circle cx="{x}" cy="484" r="9" fill="{gold}" {O(2.5)}/></g>')
    return "".join(out)


HOUSES = {
    "silver": (silver, silver_scene_extra, "Silver Hills"),
    "diamond": (diamond, diamond_scene_extra, "Diamond Hills"),
    "starlight": (starlight, starlight_scene_extra, "Starlight District"),
}


def svg_open(w, h, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<title>{title}</title>')


def house_defs(hood, lvl):
    d = defs_common("S", ENV[lvl])
    if hood == "diamond":
        d += brick_pattern("brickD", fade("#C98B57", lvl), fade("#EADBC4", lvl))
    return d


def scene(hood, tier):
    global K
    K = 1.0
    lvl = TIERS.index(tier)
    fn, extra, name = HOUSES[hood]
    env = ENV[lvl]
    rnd = random.Random(len(hood) * 10 + lvl)
    body, (dx0, dx1), meta = fn(lvl, random.Random(5 + lvl))
    ground = meta.get("ground", 448)
    s = [svg_open(800, 600, f"Slumlord Tycoon {name} house - {tier}"), f"<defs>{house_defs(hood, lvl)}</defs>"]
    s.append(sky_and_lawn(env, lvl, rnd, ground=ground))
    if hood == "diamond":
        s.append(diamond_scene_extra(lvl, rnd))
    s.append(body)
    s.append(walkway(dx0 + 6, dx1 - 6, ground, lvl))
    if hood != "diamond":
        s.append(extra(lvl, rnd))
    s.append(yard_junk(lvl, rnd, ground, (dx0, dx1), couch_x=(560 if hood != "starlight" else 600), bags_x=(40 if hood != "starlight" else 680)))
    if lvl == 3 and "crow" in meta:
        s.append(crow(*meta["crow"]))
    s.append("</svg>")
    return "".join(s)


def icon(hood, tier):
    global K
    lvl = TIERS.index(tier)
    fn, extra, name = HOUSES[hood]
    env = ENV[lvl]
    x0, y0, x1, y1 = HOUSES_BBOX[hood]
    K = 2.4
    body, (dx0, dx1), meta = fn(lvl, random.Random(5 + lvl))
    ground = meta.get("ground", 448)
    sc = min(236 / (x1 - x0), 196 / (ground - y0))
    tx = 128 - (x0 + x1) / 2 * sc
    ty = 206 - ground * sc
    gy = 206
    s = [svg_open(256, 256, f"Slumlord Tycoon {name} house icon - {tier}"), "<defs>",
         house_defs(hood, lvl), '<clipPath id="ibg"><rect width="256" height="256" rx="44"/></clipPath></defs>',
         '<g clip-path="url(#ibg)">', '<rect width="256" height="256" fill="url(#skyS)"/>',
         f'<rect y="{gy-4}" width="256" height="{256-gy+4}" fill="{env["grass"]}"/>']
    if lvl == 3:
        s.append('<ellipse cx="60" cy="236" rx="40" ry="8" fill="#8A7350" opacity=".7"/>')
    s.append(f'<g transform="translate({tx:.1f} {ty:.1f}) scale({sc:.4f})">{body}</g>')
    wx0, wx1 = tx + dx0 * sc, tx + dx1 * sc
    s.append(f'<polygon points="{wx0:.0f},{gy} {wx1:.0f},{gy} {wx1+22:.0f},256 {wx0-22:.0f},256" fill="#CFCAC0" '
             f'stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    if lvl >= 2:
        for x in (30, 220, 196):
            s.append(f'<path d="M{x} 244 l-4 -12 M{x} 244 l1 -15 M{x} 244 l5 -10" stroke="#6E7A36" stroke-width="3" stroke-linecap="round"/>')
    if lvl == 3:
        s.append(f'<path d="M206 240 q-2 -20 12 -24 q14 4 12 24 z" fill="#2E2E30" stroke="{INK}" stroke-width="3"/>')
    s.append("</g>")
    s.append(f'<rect x="2" y="2" width="252" height="252" rx="43" fill="none" stroke="{INK}" stroke-width="4"/>')
    s.append("</svg>")
    K = 1.0
    return "".join(s)


HOUSES_BBOX = {"silver": (96, 100, 704, 448), "diamond": (56, 118, 734, 448), "starlight": (150, 12, 650, 462)}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for hood in HOUSES:
        for t in TIERS:
            (out / f"house_scene_{hood}_{t}.svg").write_text(scene(hood, t))
            (out / f"house_icon_{hood}_{t}.svg").write_text(icon(hood, t))
    print("ok")
