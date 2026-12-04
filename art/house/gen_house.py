"""Generate Slumlord Tycoon house art: a scene illustration and an app/list icon,
each in four condition tiers. Pure SVG, flat cartoon style with bold outlines."""
import random
import sys
from pathlib import Path

INK = "#2B2420"
O = f'stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'
O3 = f'stroke="{INK}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'

TIERS = ["pristine", "worn", "shabby", "condemned"]
LEVEL = {t: i for i, t in enumerate(TIERS)}

PAL = {
    "pristine":  dict(sky1="#BFE3F5", sky2="#EAF6FB", siding="#EFDDB2", line="#D9C394", shutter="#35514A",
                      brick="#B9614A", mortar="#E3C9B5", roof="#4B4558", roof2="#3D3849", post="#C08A52",
                      grass="#8CC35B", grass2="#7DB34E", trim="#F6F1E6", door="#C9473A", leaf="#5FA24A", leaf2="#4C8A3C"),
    "worn":      dict(sky1="#C9DFE8", sky2="#EEF3F2", siding="#E0CDA0", line="#C9B283", shutter="#4A5A52",
                      brick="#A95E4A", mortar="#D6BEAB", roof="#56505E", roof2="#46414F", post="#AD7E4E",
                      grass="#A4B95E", grass2="#93A851", trim="#E6DFCF", door="#B04A3E", leaf="#7FA04A", leaf2="#6A8B3E"),
    "shabby":    dict(sky1="#D3D8CC", sky2="#ECECE2", siding="#CDBB8E", line="#B29E72", shutter="#5A5E55",
                      brick="#985A4A", mortar="#C7B19F", roof="#5E5860", roof2="#4D4850", post="#97704A",
                      grass="#B5AA5E", grass2="#A39752", trim="#D4CBB8", door="#8F4A40", leaf="#A39A4A", leaf2="#8E7F3C"),
    "condemned": dict(sky1="#BDBBAE", sky2="#DAD7C8", siding="#B3A684", line="#998C6B", shutter="#55554F",
                      brick="#83584C", mortar="#B5A293", roof="#615B5E", roof2="#524D50", post="#7E6448",
                      grass="#A0925E", grass2="#8E8152", trim="#BDB4A2", door="#6E4A42", leaf="#7A6A4A", leaf2="#665840"),
}


def svg_open(w, h, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<title>{title}</title>')


def boards(x, y, w, h, wood="#B08A5C"):
    """Plywood planks nailed across an opening."""
    out = []
    n = 3
    for i in range(n):
        by = y + 6 + i * (h - 12) / n
        ang = (-6, 4, -3)[i]
        cx, cy = x + w / 2, by + (h - 12) / n / 2
        out.append(f'<rect x="{x-8}" y="{by:.1f}" width="{w+16}" height="{(h-12)/n-4:.1f}" rx="2" fill="{wood}" {O3} '
                   f'transform="rotate({ang} {cx:.1f} {cy:.1f})"/>')
        out.append(f'<circle cx="{x-2}" cy="{cy:.1f}" r="2" fill="{INK}" transform="rotate({ang} {cx:.1f} {cy:.1f})"/>')
        out.append(f'<circle cx="{x+w+2}" cy="{cy:.1f}" r="2" fill="{INK}" transform="rotate({ang} {cx:.1f} {cy:.1f})"/>')
    return "".join(out)


def tape_x(x, y, w, h):
    t = 'fill="#A9ADB0" stroke="#7D8286" stroke-width="2"'
    cx, cy = x + w / 2, y + h / 2
    import math
    L = math.hypot(w, h) + 10
    a = math.degrees(math.atan2(h, w))
    return (f'<rect x="{cx-L/2:.1f}" y="{cy-6}" width="{L:.1f}" height="12" {t} transform="rotate({a:.1f} {cx} {cy})"/>'
            f'<rect x="{cx-L/2:.1f}" y="{cy-6}" width="{L:.1f}" height="12" {t} transform="rotate({-a:.1f} {cx} {cy})"/>')


def window(x, y, w, h, p, lvl, broken=False, boarded=False, taped=False, shutter_hang=0, shutter_left_hang=0):
    s = []
    sw = 20
    # shutters
    def shutter(sx, hang, pivot_x):
        g = f'<g transform="rotate({hang} {pivot_x} {y})">' if hang else "<g>"
        g += f'<rect x="{sx}" y="{y}" width="{sw}" height="{h}" fill="{p["shutter"]}" {O3}/>'
        for k in range(1, 6):
            ly = y + k * h / 6
            g += f'<line x1="{sx+4}" y1="{ly:.1f}" x2="{sx+sw-4}" y2="{ly:.1f}" stroke="{INK}" stroke-opacity=".35" stroke-width="2"/>'
        return g + "</g>"
    s.append(shutter(x - sw - 6, shutter_left_hang, x - sw - 6))
    s.append(shutter(x + w + 6, shutter_hang, x + w + 6 + sw))
    # frame + glass
    glass = "#9FD0E6" if lvl < 2 else "#7FA3B0"
    s.append(f'<rect x="{x-4}" y="{y-4}" width="{w+8}" height="{h+8}" fill="{p["trim"]}" {O3}/>')
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{glass}" {O3}/>')
    if lvl == 0:
        # curtains
        s.append(f'<path d="M{x} {y} q14 {h*0.5} 4 {h} h-4 z" fill="#F3E7C9"/>')
        s.append(f'<path d="M{x+w} {y} q-14 {h*0.5} -4 {h} h4 z" fill="#F3E7C9"/>')
    s.append(f'<path d="M{x+6} {y+h-10} L{x+18} {y+8}" stroke="#fff" stroke-opacity=".6" stroke-width="4" stroke-linecap="round"/>')
    s.append(f'<line x1="{x+w/2}" y1="{y}" x2="{x+w/2}" y2="{y+h}" stroke="{p["trim"]}" stroke-width="5"/>')
    s.append(f'<line x1="{x}" y1="{y+h/2}" x2="{x+w}" y2="{y+h/2}" stroke="{p["trim"]}" stroke-width="5"/>')
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" {O3}/>')
    if broken:
        cx, cy = x + w * 0.3, y + h * 0.3
        s.append(f'<path d="M{cx} {cy} l14 -10 M{cx} {cy} l-10 12 M{cx} {cy} l18 8 M{cx} {cy} l-6 -14" stroke="{INK}" stroke-width="2" fill="none"/>')
    if taped:
        s.append(tape_x(x, y, w, h))
    if boarded:
        s.append(boards(x, y, w, h))
    # sill
    s.append(f'<rect x="{x-10}" y="{y+h+4}" width="{w+20}" height="8" fill="{p["trim"]}" {O3}/>')
    return "".join(s)


def bush(cx, cy, r, color, color2, dead=False):
    if dead:
        out = [f'<path d="M{cx-r} {cy} L{cx-r*0.6} {cy-r*1.1} M{cx-r*0.3} {cy} L{cx-r*0.2} {cy-r*1.4} '
               f'M{cx+r*0.2} {cy} L{cx+r*0.5} {cy-r*1.2} M{cx+r*0.6} {cy} L{cx+r*1.0} {cy-r*0.8} '
               f'M{cx-r*0.4} {cy-r*0.6} L{cx-r*0.8} {cy-r*0.9} M{cx+r*0.4} {cy-r*0.6} L{cx+r*0.8} {cy-r*0.95}" '
               f'stroke="#7A5A3A" stroke-width="3" fill="none" stroke-linecap="round"/>']
        return "".join(out)
    return (f'<path d="M{cx-r*1.2} {cy} a{r*0.6} {r*0.6} 0 0 1 {r*0.3} {-r*0.9} a{r*0.7} {r*0.7} 0 0 1 {r*1.1} {-r*0.4} '
            f'a{r*0.6} {r*0.6} 0 0 1 {r*0.9} {r*0.4} a{r*0.5} {r*0.5} 0 0 1 {r*0.1} {r*0.9} z" fill="{color}" {O3}/>'
            f'<path d="M{cx-r*0.5} {cy-r*0.5} a{r*0.3} {r*0.3} 0 0 1 {r*0.5} -{r*0.2}" stroke="{color2}" stroke-width="3" fill="none"/>')


def tree(p, lvl, scale=1.0, tx=0, ty=0):
    """Original gnarled shade tree; leafy when cared for, bare and broken when not."""
    bark, bark2 = "#5E4A3C", "#4A3A2F"
    g = [f'<g transform="translate({tx} {ty}) scale({scale})">']
    # canopy back layer
    if lvl <= 2:
        clumps = [(40, 170, 70), (130, 120, 80), (240, 150, 70), (300, 205, 55), (-10, 230, 55), (190, 205, 60), (80, 220, 60)]
        if lvl == 2:
            clumps = clumps[::2]
        for cx, cy, r in clumps:
            g.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{p["leaf2"]}" {O}/>')
    # trunk
    g.append(f'<path d="M58 505 C78 470 84 420 76 382 C68 344 44 304 18 272 L40 258 C64 288 88 322 98 348 '
             f'C104 300 100 252 90 200 L114 196 C126 248 126 300 120 346 C138 306 176 268 222 242 L232 262 '
             f'C186 290 148 330 134 380 C128 420 132 470 154 505 Z" fill="{bark}" {O}/>')
    # bark texture and a knot
    g.append(f'<path d="M92 470 C96 440 92 410 98 390 M118 480 C114 450 118 420 112 400 M80 360 C70 340 56 320 44 300" '
             f'stroke="{bark2}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    g.append(f'<ellipse cx="104" cy="420" rx="9" ry="13" fill="{bark2}" {O3}/>')
    # thinner branches
    br = [(28, 266, -8, 226, -30, 200), (102, 198, 96, 150, 80, 116), (226, 252, 282, 218, 330, 206),
          (40, 262, 60, 220, 50, 190), (110, 210, 140, 170, 170, 150)]
    if lvl == 3:
        br = br[:2] + br[3:]  # one limb snapped off
    for x1, y1, x2, y2, x3, y3 in br:
        g.append(f'<path d="M{x1} {y1} Q{x2} {y2} {x3} {y3}" stroke="{bark}" stroke-width="7" fill="none" stroke-linecap="round"/>')
    if lvl == 3:
        # jagged stump where the limb broke
        g.append(f'<path d="M222 242 l10 -4 l-2 8 l8 2 l-6 14 z" fill="#D9C39A" {O3}/>')
    # canopy front layer
    if lvl <= 2:
        front = [(90, 160, 55), (200, 125, 50), (150, 190, 45), (20, 200, 45), (270, 170, 45)]
        if lvl == 2:
            front = front[1::2]
        for cx, cy, r in front:
            g.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{p["leaf"]}" {O}/>')
            g.append(f'<path d="M{cx-r*0.5} {cy-r*0.3} a{r*0.45} {r*0.45} 0 0 1 {r*0.45} -{r*0.35}" stroke="#fff" '
                     f'stroke-opacity=".25" stroke-width="5" fill="none" stroke-linecap="round"/>')
    g.append("</g>")
    return "".join(g)


def scene(tier):
    p = PAL[tier]
    lvl = LEVEL[tier]
    rnd = random.Random(7 + lvl)
    W, H = 800, 600
    s = [svg_open(W, H, f"Slumlord Tycoon house - {tier}")]
    s.append('<defs>'
             f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["sky1"]}"/>'
             f'<stop offset="1" stop-color="{p["sky2"]}"/></linearGradient>'
             f'<pattern id="brick" width="40" height="20" patternUnits="userSpaceOnUse">'
             f'<rect width="40" height="20" fill="{p["mortar"]}"/>'
             f'<rect x="1" y="1" width="38" height="8" rx="1" fill="{p["brick"]}"/>'
             f'<rect x="-19" y="11" width="38" height="8" rx="1" fill="{p["brick"]}"/>'
             f'<rect x="21" y="11" width="38" height="8" rx="1" fill="{p["brick"]}"/></pattern>'
             '<clipPath id="roofclip"><polygon points="112,262 768,262 650,158 232,158"/></clipPath>'
             '</defs>')
    # sky
    s.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    if lvl == 0:
        s.append('<circle cx="690" cy="80" r="38" fill="#FFE28A"/><circle cx="690" cy="80" r="52" fill="#FFE28A" opacity=".3"/>')
    clouds = [(560, 70, 1.0), (360, 50, 0.7)] if lvl < 2 else [(560, 70, 1.3), (330, 60, 1.2), (760, 110, 1.0), (180, 40, 1.0)]
    cc = "#FFFFFF" if lvl < 2 else "#A9A79C"
    for cx, cy, k in clouds:
        s.append(f'<g transform="translate({cx} {cy}) scale({k})" fill="{cc}" opacity=".9">'
                 '<ellipse cx="0" cy="10" rx="50" ry="16"/><circle cx="-18" cy="2" r="18"/><circle cx="12" cy="-4" r="24"/></g>')
    # lawn
    s.append(f'<rect x="0" y="420" width="{W}" height="{H-420}" fill="{p["grass"]}"/>')
    if lvl == 0:
        for i in range(0, W, 80):
            s.append(f'<polygon points="{i},440 {i+40},440 {i+40 + (i-400)*0.25},600 {i + (i-400)*0.25},600" fill="{p["grass2"]}" opacity=".5"/>')
    if lvl == 3:
        for _ in range(7):
            x, y = rnd.randint(20, 780), rnd.randint(470, 590)
            s.append(f'<ellipse cx="{x}" cy="{y}" rx="{rnd.randint(30,60)}" ry="{rnd.randint(8,14)}" fill="#8A7350" opacity=".7"/>')
    # ---- house walls
    s.append(f'<rect x="150" y="252" width="460" height="180" fill="{p["siding"]}" {O}/>')
    for y in range(266, 430, 13):
        s.append(f'<line x1="152" y1="{y}" x2="608" y2="{y}" stroke="{p["line"]}" stroke-width="2"/>')
    s.append(f'<rect x="610" y="252" width="122" height="180" fill="url(#brick)" {O}/>')
    # porch shadow under the overhang
    s.append('<rect x="152" y="254" width="456" height="26" fill="#000" opacity=".13"/>')
    # windows + door
    win_kw = dict(
        pristine=[{}, {}],
        worn=[{"shutter_hang": -6}, {}],
        shabby=[{"boarded": True, "shutter_left_hang": 22}, {"taped": True, "broken": True}],
        condemned=[{"boarded": True, "shutter_hang": -28}, {"boarded": True, "shutter_left_hang": 38}],
    )[tier]
    s.append(window(210, 305, 96, 70, p, lvl, **win_kw[0]))
    s.append(window(470, 305, 72, 70, p, lvl, **win_kw[1]))
    # door
    s.append(f'<rect x="368" y="286" width="66" height="146" fill="{p["trim"]}" {O3}/>')
    s.append(f'<rect x="374" y="292" width="54" height="140" fill="{p["door"]}" {O3}/>')
    s.append(f'<rect x="384" y="302" width="34" height="34" rx="4" fill="#9FD0E6" {O3}/>')
    s.append(f'<rect x="384" y="350" width="34" height="30" rx="2" fill="none" stroke="{INK}" stroke-opacity=".35" stroke-width="3"/>')
    s.append(f'<rect x="384" y="390" width="34" height="30" rx="2" fill="none" stroke="{INK}" stroke-opacity=".35" stroke-width="3"/>')
    s.append(f'<circle cx="420" cy="374" r="4" fill="#E8C25A" {O3}/>')
    # porch light
    s.append(f'<rect x="448" y="312" width="12" height="18" rx="3" fill="{"#FFE9A8" if lvl < 2 else "#8E8A7C"}" {O3}/>')
    if lvl == 3:
        s.append(f'<g transform="rotate(-4 401 350)"><rect x="380" y="334" width="44" height="36" fill="#F2E15A" {O3}/>'
                 f'<text x="402" y="349" font-family="Arial, Helvetica, sans-serif" font-size="6.5" font-weight="bold" text-anchor="middle" fill="#B3261E">CONDEMNED</text>'
                 f'<line x1="386" y1="356" x2="418" y2="356" stroke="{INK}" stroke-width="1.5"/>'
                 f'<line x1="386" y1="362" x2="412" y2="362" stroke="{INK}" stroke-width="1.5"/></g>')
        s.append(boards(372, 395, 58, 30, "#9C7B52"))
    if lvl >= 1:
        # dirt streaks / water stains
        for i in range(lvl * 2):
            x = 170 + i * 70
            s.append(f'<path d="M{x} 282 q4 {20+lvl*12} -2 {40+lvl*16}" stroke="#6E5E40" stroke-opacity=".25" stroke-width="6" fill="none" stroke-linecap="round"/>')
    if lvl >= 2:
        # cracked brick
        s.append(f'<path d="M660 300 l10 16 l-8 12 l14 22 l-6 14" stroke="{INK}" stroke-width="2.5" fill="none"/>')
    # spigot + coiled hose on the brick wing (original detail)
    s.append(f'<rect x="642" y="392" width="10" height="8" fill="#8F9499" {O3}/>')
    s.append(f'<ellipse cx="672" cy="412" rx="16" ry="11" fill="none" stroke="#3E8E5A" stroke-width="5"/>')
    # ---- roof
    sag = (0, 0, 6, 18)[lvl]
    s.append(f'<path d="M112 262 L768 262 L650 158 Q441 {158+sag} 232 158 Z" fill="{p["roof"]}" {O}/>')
    rg = ['<g clip-path="url(#roofclip)">']
    for i, y in enumerate(range(176, 262, 17)):
        rg.append(f'<line x1="100" y1="{y}" x2="780" y2="{y}" stroke="{p["roof2"]}" stroke-width="3"/>')
        off = 0 if i % 2 else 18
        for x in range(110 + off, 780, 36):
            rg.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+17}" stroke="{p["roof2"]}" stroke-width="2"/>')
    # missing shingles
    for k in range([0, 3, 6, 10][lvl]):
        x, y = rnd.randint(260, 700), rnd.choice(range(176, 245, 17))
        rg.append(f'<rect x="{x}" y="{y}" width="30" height="16" fill="#2A2530"/>')
        rg.append(f'<rect x="{x+3}" y="{y+3}" width="24" height="10" fill="#8A6A4A" opacity=".6"/>')
    rg.append("</g>")
    s.extend(rg)
    if lvl >= 2:
        # blue tarp held down by a cinder block
        tw = 130 if lvl == 2 else 190
        s.append(f'<path d="M470 172 L{470+tw} 178 L{480+tw} 244 L462 236 Z" fill="#3D7CC9" {O3}/>')
        s.append(f'<path d="M490 186 L{460+tw} 196 M484 214 L{466+tw} 222" stroke="#2D5E9C" stroke-width="3" fill="none"/>')
        s.append(f'<rect x="{440+tw//2}" y="190" width="26" height="16" fill="#9A9A92" {O3}/>')
    # vent pipe + chimney-less roof
    s.append(f'<rect x="512" y="132" width="12" height="32" fill="#8F9499" {O3}/>')
    # fascia / gutter
    gsag = (0, 0, 8, 18)[lvl]
    s.append(f'<path d="M110 256 L770 256 L770 268 L{160} {268} Q130 {268+gsag} 110 {268+gsag*1.6} Z" fill="{p["trim"]}" {O3}/>')
    if lvl >= 2:
        s.append(f'<path d="M140 {270+gsag} q-4 20 4 40" stroke="{p["trim"]}" stroke-width="7" fill="none"/>')
        s.append(f'<path d="M140 {270+gsag} q-4 20 4 40" stroke="{INK}" stroke-width="2" fill="none"/>')
    # ---- porch slab & posts
    s.append(f'<rect x="140" y="428" width="480" height="16" fill="#C9C3B6" {O3}/>')
    posts = [(162, 0), (332, 0), (594, 0)]
    if lvl == 1:
        posts[1] = (332, 2)
    if lvl == 2:
        posts[1] = (332, 6)
    for x, lean in posts if lvl < 3 else [(162, 0), (594, 9)]:
        s.append(f'<g transform="rotate({lean} {x+8} 432)"><rect x="{x}" y="268" width="16" height="164" fill="{p["post"]}" {O3}/>'
                 f'<line x1="{x+8}" y1="280" x2="{x+8}" y2="420" stroke="{INK}" stroke-opacity=".25" stroke-width="2"/></g>')
    if lvl == 2:
        s.append(f'<rect x="330" y="350" width="24" height="12" fill="#A9ADB0" stroke="#7D8286" stroke-width="2" transform="rotate(6 340 432)"/>')
    if lvl == 3:
        # snapped post lying on the porch, 2x4 propping the roof
        s.append(f'<rect x="300" y="420" width="110" height="14" fill="{p["post"]}" {O3} transform="rotate(-3 355 427)"/>')
        s.append(f'<rect x="330" y="268" width="10" height="164" fill="#C9A878" {O3} transform="rotate(-10 335 432)"/>')
    # ---- foundation plants
    if lvl < 3:
        dead = lvl >= 2
        for cx in (200, 290, 520, 575):
            if lvl == 2 and cx in (290, 575):
                s.append(bush(cx, 432, 22, p["leaf"], p["leaf2"]))
            else:
                s.append(bush(cx, 432, 24, p["leaf"], p["leaf2"], dead=dead and cx in (200, 520)))
    if lvl == 0:
        for x, c in ((356, "#E46A7A"), (448, "#F2B33D")):
            s.append(f'<path d="M{x-10} 410 L{x+10} 410 L{x+7} 428 L{x-7} 428 Z" fill="#C2693E" {O3}/>')
            s.append(f'<circle cx="{x-6}" cy="404" r="6" fill="{c}" {O3}/><circle cx="{x+6}" cy="402" r="6" fill="{c}" {O3}/>'
                     f'<circle cx="{x}" cy="396" r="6" fill="{c}" {O3}/>')
    # ---- walkway
    s.append(f'<polygon points="374,444 428,444 488,600 314,600" fill="#CFCAC0" {O}/>')
    for y, x0, x1 in ((480, 360, 442), (530, 342, 461), (580, 322, 480)):
        s.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{INK}" stroke-opacity=".4" stroke-width="3"/>')
    if lvl >= 1:
        s.append(f'<path d="M392 470 l8 14 l-6 10 l10 16" stroke="{INK}" stroke-width="2.5" fill="none"/>')
    if lvl >= 2:
        s.append(f'<path d="M430 545 l-12 12 l6 10 l-14 20" stroke="{INK}" stroke-width="2.5" fill="none"/>'
                 f'<path d="M418 557 l14 4" stroke="{INK}" stroke-width="2" fill="none"/>')
        for x, y in ((404, 512), (452, 586), (370, 566)):
            s.append(f'<path d="M{x} {y} l-4 -14 M{x} {y} l2 -16 M{x} {y} l7 -11" stroke="#6E7A36" stroke-width="3" stroke-linecap="round"/>')
    # ---- tree (left side, in front of the house)
    s.append('<ellipse cx="110" cy="505" rx="90" ry="14" fill="#000" opacity=".15"/>')
    s.append(tree(p, lvl, scale=1.0, tx=0, ty=0))
    if lvl == 3:
        # fallen limb on the lawn
        s.append(f'<path d="M190 560 L300 530 M240 546 L262 520 M270 538 L300 552" stroke="#5E4A3C" stroke-width="9" fill="none" stroke-linecap="round"/>')
    # ---- mailbox (right of walkway)
    mb_rot = (0, 4, 10, -62)[lvl]
    s.append(f'<g transform="rotate({mb_rot} 600 560)">'
             f'<rect x="594" y="490" width="12" height="70" fill="#8A6A48" {O3}/>'
             f'<path d="M574 470 h40 a14 14 0 0 1 14 14 v20 h-54 z" fill="{"#3C5A8F" if lvl < 2 else "#5A6475"}" {O3}/>'
             f'<rect x="622" y="474" width="5" height="22" fill="#D2463A" {O3} transform="rotate({0 if lvl < 2 else 70} 624 494)"/>'
             '</g>')
    # ---- yard condition props
    if lvl >= 1:
        for _ in range([0, 25, 45, 60][lvl]):
            x, y = rnd.randint(10, 790), rnd.randint(450, 595)
            if 300 < x < 500 and y > 445:
                continue
            c = rnd.choice(["#B36B2C", "#C98A3A", "#8A5A2C"])
            s.append(f'<ellipse cx="{x}" cy="{y}" rx="6" ry="3" fill="{c}" transform="rotate({rnd.randint(0,180)} {x} {y})"/>')
    if lvl >= 2:
        # weed tufts
        for _ in range(14 if lvl == 2 else 22):
            x, y = rnd.randint(10, 790), rnd.randint(455, 595)
            if 300 < x < 500:
                continue
            s.append(f'<path d="M{x} {y} l-6 -18 M{x} {y} l1 -24 M{x} {y} l8 -16" stroke="#6E7A36" stroke-width="3" stroke-linecap="round"/>')
        # trash bags at the curb
        for x, c in ((690, "#2E2E30"), (725, "#3A3A3C")) if lvl == 2 else ((706, "#2E2E30"), (740, "#3A3A3C"), (774, "#2E2E30")):
            s.append(f'<path d="M{x-18} 585 q-4 -34 18 -40 q22 6 18 40 z" fill="{c}" {O3}/>'
                     f'<path d="M{x-4} 545 l4 -8 l4 8" stroke="{INK}" stroke-width="3" fill="none"/>')
    if lvl == 3:
        # abandoned couch on the lawn
        s.append(f'<g transform="translate(615 518) rotate(-4) scale(0.85)">'
                 f'<rect x="0" y="0" width="150" height="40" rx="10" fill="#8C6A8A" {O3}/>'
                 f'<rect x="-10" y="26" width="170" height="34" rx="10" fill="#7A5878" {O3}/>'
                 f'<rect x="-16" y="14" width="26" height="46" rx="8" fill="#8C6A8A" {O3}/>'
                 f'<rect x="140" y="14" width="26" height="46" rx="8" fill="#8C6A8A" {O3}/>'
                 f'<path d="M50 36 q8 -10 20 -2 q-4 10 -20 2 z" fill="#E8DDC0" {O3}/>'
                 f'<rect x="0" y="60" width="10" height="8" fill="{INK}"/><rect x="146" y="60" width="10" height="8" fill="{INK}"/></g>')
        # old tire
        s.append(f'<ellipse cx="250" cy="580" rx="30" ry="12" fill="#2A2A2C" {O3}/><ellipse cx="250" cy="578" rx="14" ry="5" fill="{p["grass"]}"/>')
        # crow on the roof ridge
        s.append(f'<g transform="translate(600 150)"><path d="M0 0 q10 -16 26 -10 l10 -4 l-6 8 q4 10 -10 14 l-4 8 l-3 -8 q-12 2 -13 -8 z" fill="#1E1C22"/>'
                 f'<circle cx="23" cy="-8" r="1.8" fill="#F2E15A"/></g>')
    s.append("</svg>")
    return "".join(s)


def icon(tier):
    """Square, simplified house for lists, cards and the app icon. 256x256."""
    p = PAL[tier]
    lvl = LEVEL[tier]
    s = [svg_open(256, 256, f"Slumlord Tycoon house icon - {tier}")]
    s.append('<defs>'
             f'<linearGradient id="isky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["sky1"]}"/>'
             f'<stop offset="1" stop-color="{p["sky2"]}"/></linearGradient>'
             f'<pattern id="ibrick" width="20" height="12" patternUnits="userSpaceOnUse">'
             f'<rect width="20" height="12" fill="{p["mortar"]}"/>'
             f'<rect x="1" y="1" width="18" height="4.5" fill="{p["brick"]}"/>'
             f'<rect x="-9" y="7" width="18" height="4.5" fill="{p["brick"]}"/><rect x="11" y="7" width="18" height="4.5" fill="{p["brick"]}"/></pattern>'
             '<clipPath id="ibg"><rect x="0" y="0" width="256" height="256" rx="44"/></clipPath>'
             '</defs>')
    s.append('<g clip-path="url(#ibg)">')
    s.append('<rect width="256" height="256" fill="url(#isky)"/>')
    s.append(f'<rect y="186" width="256" height="70" fill="{p["grass"]}"/>')
    # tree canopy behind house (left)
    bark = "#5E4A3C"
    TT = 'transform="translate(8 62) scale(0.8)"'
    if lvl <= 2:
        s.append(f'<g {TT}>')
        for cx, cy, r in ([(30, 70, 46), (90, 50, 40), (-10, 110, 36)] if lvl < 2 else [(30, 70, 38), (-10, 110, 30)]):
            s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{p["leaf2"]}" {O}/>')
        s.append('</g>')
    s.append('<g transform="translate(28 10) scale(0.88)">')
    # house
    s.append(f'<rect x="44" y="118" width="134" height="76" fill="{p["siding"]}" {O}/>')
    for y in range(128, 194, 9):
        s.append(f'<line x1="46" y1="{y}" x2="176" y2="{y}" stroke="{p["line"]}" stroke-width="2"/>')
    s.append(f'<rect x="178" y="118" width="52" height="76" fill="url(#ibrick)" {O}/>')
    s.append('<rect x="46" y="120" width="130" height="12" fill="#000" opacity=".13"/>')
    # window with shutters
    wx, wy, ww, wh = 64, 138, 38, 30
    hang = (0, 8, 25, 40)[lvl]
    s.append(f'<rect x="{wx-12}" y="{wy}" width="9" height="{wh}" fill="{p["shutter"]}" {O3}/>')
    s.append(f'<rect x="{wx+ww+3}" y="{wy}" width="9" height="{wh}" fill="{p["shutter"]}" {O3} transform="rotate({hang} {wx+ww+12} {wy})"/>')
    s.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="{"#9FD0E6" if lvl < 2 else "#7FA3B0"}" {O3}/>')
    s.append(f'<line x1="{wx+ww/2}" y1="{wy}" x2="{wx+ww/2}" y2="{wy+wh}" stroke="{p["trim"]}" stroke-width="3"/>')
    s.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="none" {O3}/>')
    if lvl == 2:
        s.append(f'<path d="M{wx-2} {wy-2} L{wx+ww+2} {wy+wh+2} M{wx+ww+2} {wy-2} L{wx-2} {wy+wh+2}" stroke="#A9ADB0" stroke-width="6"/>')
    if lvl == 3:
        for i, a in enumerate((-6, 5)):
            yy = wy + 4 + i * 13
            s.append(f'<rect x="{wx-5}" y="{yy}" width="{ww+10}" height="10" fill="#B08A5C" {O3} transform="rotate({a} {wx+ww/2} {yy+5})"/>')
    # door
    s.append(f'<rect x="118" y="132" width="28" height="62" fill="{p["door"]}" {O3}/>')
    s.append(f'<rect x="124" y="138" width="16" height="14" rx="2" fill="#9FD0E6" {O3}/>')
    s.append(f'<circle cx="140" cy="166" r="2.5" fill="#E8C25A"/>')
    if lvl == 3:
        s.append(f'<rect x="120" y="156" width="22" height="16" fill="#F2E15A" {O3} transform="rotate(-6 131 164)"/>')
    # roof
    sag = (0, 0, 3, 9)[lvl]
    s.append(f'<path d="M30 124 L244 124 L206 74 Q137 {74+sag} 68 74 Z" fill="{p["roof"]}" {O}/>')
    for y in (90, 106):
        s.append(f'<line x1="{30 + (124-y)*0.76:.0f}" y1="{y}" x2="{244 - (124-y)*0.76:.0f}" y2="{y}" stroke="{p["roof2"]}" stroke-width="3"/>')
    if lvl == 1:
        s.append('<rect x="150" y="92" width="14" height="11" fill="#2A2530"/>')
    if lvl >= 2:
        s.append(f'<path d="M150 82 L{196 if lvl == 2 else 210} 86 L{204 if lvl == 2 else 220} 116 L146 112 Z" fill="#3D7CC9" {O3}/>')
    s.append(f'<rect x="168" y="60" width="7" height="16" fill="#8F9499" {O3}/>')
    s.append(f'<rect x="28" y="120" width="218" height="8" fill="{p["trim"]}" {O3}/>')
    # posts
    for x, lean in ((50, 0), (104, (0, 2, 6, 12)[lvl]), (170, 0)):
        s.append(f'<rect x="{x}" y="128" width="8" height="66" fill="{p["post"]}" {O3} transform="rotate({lean} {x+4} 194)"/>')
    s.append(f'<rect x="38" y="192" width="148" height="8" fill="#C9C3B6" {O3}/>')
    s.append('</g>')
    # walkway
    s.append(f'<polygon points="135,186 157,186 182,256 110,256" fill="#CFCAC0" {O3}/>')
    # tree trunk + front canopy (left foreground)
    s.append(f'<g {TT}>')
    s.append(f'<path d="M6 236 C16 210 18 190 12 170 C8 156 0 146 -8 138 L4 130 C14 142 22 154 26 166 '
             f'C30 146 30 124 26 104 L38 102 C44 126 42 150 38 168 C48 150 62 136 82 126 L86 136 '
             f'C66 148 50 164 44 186 C42 204 44 222 52 236 Z" fill="{bark}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    if lvl <= 2:
        for cx, cy, r in ([(10, 104, 30), (66, 100, 28)] if lvl < 2 else [(66, 100, 24)]):
            s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{p["leaf"]}" stroke="{INK}" stroke-width="5"/>')
    s.append('</g>')
    if lvl >= 2:
        for x in (200, 236, 90):
            s.append(f'<path d="M{x} 236 l-4 -12 M{x} 236 l1 -15 M{x} 236 l5 -10" stroke="#6E7A36" stroke-width="3" stroke-linecap="round"/>')
    if lvl == 3:
        s.append(f'<path d="M196 226 q-2 -20 12 -24 q14 4 12 24 z" fill="#2E2E30" {O3}/>')
    s.append('</g>')
    s.append(f'<rect x="2" y="2" width="252" height="252" rx="43" fill="none" stroke="{INK}" stroke-width="4"/>')
    s.append("</svg>")
    return "".join(s)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for t in TIERS:
        (out / f"house_scene_{t}.svg").write_text(scene(t))
        (out / f"house_icon_{t}.svg").write_text(icon(t))
    print("ok")
