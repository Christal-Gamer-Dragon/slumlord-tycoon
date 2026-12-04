"""Harbor Point: big coastal mansion with a red door and a white picket fence."""
import random, sys
from pathlib import Path
import gen_hoods as G
from gen_hoods import ENV, INK, O, sw, fade, mix, win, boards, tape_x, crack, notice, tarp, streaks, window_states, bush, crow, TIERS


def harbor(lvl, rnd):
    env = ENV[lvl]
    side = fade("#5E7FA3", lvl)      # slate-blue clapboard
    trim = fade("#FBF8F0", lvl)
    roof, roof2 = fade("#3F4652", lvl), fade("#333944", lvl)
    red = fade("#C8312B", lvl)
    s = []
    # main block (two and a half storeys)
    s.append(f'<rect x="250" y="200" width="430" height="240" fill="{side}" {O()}/>')
    for y in range(212, 440, 12):
        s.append(f'<line x1="252" y1="{y}" x2="678" y2="{y}" stroke="{mix(side, INK, .2)}" stroke-width="{sw(2)}"/>')
    if lvl:
        s.append(streaks(270, 660, 212, lvl, n=lvl + 1))
    # main roof (gambrel-ish) with widow's walk
    sag = (0, 0, 5, 14)[lvl]
    s.append(f'<path d="M232 206 L698 206 L664 150 L628 118 Q465 {118+sag} 302 118 L266 150 Z" fill="{roof}" {O()}/>')
    for y in (134, 158, 182):
        s.append(f'<line x1="250" y1="{y}" x2="680" y2="{y}" stroke="{roof2}" stroke-width="{sw(3)}" clip-path="url(#hroof)"/>')
    for k in range([0, 2, 5, 8][lvl]):
        x, y = rnd.randint(300, 640), rnd.choice((136, 160, 184))
        s.append(f'<rect x="{x}" y="{y}" width="24" height="13" fill="#22262E"/>')
    # widow's walk
    gaps = {0: [], 1: [], 2: [3, 4], 3: [1, 2, 3, 6]}[lvl]
    s.append(f'<rect x="400" y="96" width="130" height="24" fill="{side}" {O(3)}/>')
    s.append(f'<line x1="392" y1="80" x2="538" y2="80" stroke="{trim}" stroke-width="{sw(6)}"/>')
    for i, x in enumerate(range(396, 540, 18)):
        if i in gaps: continue
        s.append(f'<line x1="{x}" y1="80" x2="{x}" y2="96" stroke="{trim}" stroke-width="{sw(4)}"/>')
    s.append(f'<path d="M392 80 h146" stroke="{INK}" stroke-width="{sw(1.5)}" fill="none"/>')
    # chimney
    s.append(f'<rect x="600" y="84" width="28" height="50" fill="{fade("#A9503C", lvl)}" {O(3)}/>')
    # dormers
    st = window_states(11, lvl, 51)
    for i, dx in enumerate((330, 560)):
        s.append(f'<rect x="{dx}" y="146" width="60" height="50" fill="{side}" {O(3)}/>')
        s.append(f'<path d="M{dx-8} 150 L{dx+30} 124 L{dx+68} 150 Z" fill="{roof}" {O(3)}/>')
        s.append(win(dx + 14, 156, 32, 34, env, lvl, st[i]))
    if lvl >= 2:
        tw = 110 if lvl == 2 else 160
        s.append(tarp([(420, 150), (420 + tw, 154), (426 + tw, 200), (414, 198)]))
    # fascia
    s.append(f'<rect x="228" y="200" width="474" height="10" fill="{trim}" {O(3)}/>')
    # second floor windows
    for j, x in enumerate((290, 380, 520, 610)):
        s.append(win(x, 222, 46, 60, env, lvl, st[2 + j], shutters=fade("#1F2E44", lvl)))
    # porch roof across ground floor
    s.append(f'<rect x="240" y="306" width="450" height="14" fill="{trim}" {O(3)}/>')
    s.append(f'<rect x="252" y="320" width="426" height="16" fill="#000" opacity=".13"/>')
    # ground windows
    for j, x in enumerate((282, 360, 540, 614)):
        s.append(win(x, 348, 44, 64, env, lvl, st[6 + j]))
    # red door with white portico
    s.append(f'<rect x="436" y="338" width="64" height="102" fill="{trim}" {O(3)}/>')
    s.append(f'<rect x="446" y="348" width="44" height="92" fill="{red}" {O(3)}/>')
    s.append(f'<path d="M452 358 h32 v28 h-32 z M452 396 h32 v36 h-32 z" fill="none" stroke="{INK}" stroke-opacity=".35" stroke-width="{sw(2.5)}"/>')
    s.append(f'<circle cx="484" cy="392" r="3.5" fill="#E8C25A"/>')
    s.append(f'<path d="M432 336 h72 M440 326 h56" stroke="{trim}" stroke-width="{sw(5)}"/>')
    if lvl == 0:
        s.append(f'<circle cx="468" cy="372" r="11" fill="none" stroke="{env["leaf"]}" stroke-width="{sw(5)}"/>')  # wreath
    if lvl == 3:
        s.append(notice(448, 366))
    # porch posts
    posts = [(250, 0), (350, 0), (580, 0), (672, 0)]
    if lvl == 2: posts[2] = (580, 5)
    if lvl == 3: posts = [(250, 0), (580, 10), (672, 0)]
    for x, lean in posts:
        s.append(f'<rect x="{x}" y="320" width="10" height="120" fill="{trim}" {O(3)} transform="rotate({lean} {x+5} 440)"/>')
    # round turret on the left
    tx0, tx1 = 120, 250
    s.append(f'<rect x="{tx0}" y="170" width="{tx1-tx0}" height="270" fill="{side}" {O()}/>')
    for y in range(182, 440, 12):
        s.append(f'<path d="M{tx0+2} {y} Q{(tx0+tx1)/2} {y+6} {tx1-2} {y}" stroke="{mix(side, INK, .2)}" stroke-width="{sw(2)}" fill="none"/>')
    s.append(f'<path d="M{tx0+6} 172 h{tx1-tx0-12} v266 h-{tx1-tx0-12} z" fill="url(#hshade)"/>')
    s.append(f'<path d="M106 176 L185 {60+sag} L264 176 Q185 188 106 176 Z" fill="{roof}" {O()}/>')
    s.append(f'<line x1="185" y1="{60+sag}" x2="185" y2="{38+sag}" stroke="{INK}" stroke-width="{sw(3)}"/>')
    if lvl < 3:
        s.append(f'<path d="M185 {40+sag} l16 6 l-16 6 z" fill="{red}" {O(2)}/>')  # pennant
    s.append(win(162, 214, 46, 66, env, lvl, st[10], arch=True))
    s.append(win(162, 340, 46, 74, env, lvl, "boarded" if lvl == 3 else ("taped" if lvl == 2 else "ok"), arch=True))
    if lvl >= 2:
        s.append(crack(130, 300))
    # steps
    s.append(f'<rect x="424" y="438" width="88" height="10" fill="#C9C3B6" {O(3)}/>')
    if lvl < 3:
        for cx in (300, 390, 560, 640, 200):
            s.append(bush(cx, 444, 20, env, dead=(lvl == 2 and cx in (390, 640))))
    return "".join(s), (440, 496), dict(crow=(176, 34), ground=448)


def fence(lvl, y0=500, W=800, gap=(380, 560), icon=False):
    """White picket fence across the yard with a gate gap for the walk."""
    col = fade("#FBF8F0", lvl)
    out = []
    r = random.Random(9 + lvl)
    missing = set(r.sample(range(60), [0, 3, 9, 18][lvl]))
    lean_from = {0: None, 1: None, 2: (620, 4), 3: (30, -8)}[lvl]
    for seg in ((0, gap[0]), (gap[1], W)):
        g = []
        g.append(f'<rect x="{seg[0]}" y="{y0+24}" width="{seg[1]-seg[0]}" height="8" fill="{col}" {O(2.5)}/>')
        g.append(f'<rect x="{seg[0]}" y="{y0+50}" width="{seg[1]-seg[0]}" height="8" fill="{col}" {O(2.5)}/>')
        for i, x in enumerate(range(seg[0] + 6, seg[1] - 4, 20)):
            if (x // 20) in missing: continue
            tilt = r.choice((-8, 6, 0)) if lvl >= 2 and r.random() < 0.3 else 0
            g.append(f'<path d="M{x} {y0+76} v-62 l7 -10 l7 10 v62 z" fill="{col}" {O(2.5)} transform="rotate({tilt} {x+7} {y0+76})"/>')
        body = "".join(g)
        if lean_from and seg[0] <= lean_from[0] < seg[1]:
            body = f'<g transform="rotate({lean_from[1]} {seg[1] if lean_from[1] < 0 else seg[0]} {y0+76})">{body}</g>'
        out.append(body)
    for x in gap:
        out.append(f'<rect x="{x-8}" y="{y0-6}" width="16" height="84" fill="{col}" {O(3)}/><rect x="{x-11}" y="{y0-12}" width="22" height="8" fill="{col}" {O(2.5)}/>')
    return "".join(out)


def sea(lvl, y=384, W=800):
    water = ("#5BA9D6", "#6E9FB8", "#78929A", "#6F7F78")[lvl]
    s = [f'<rect x="0" y="{y}" width="{W}" height="56" fill="{water}"/>']
    for i in range(6):
        x = 40 + i * 130
        s.append(f'<path d="M{x} {y+18+ (i%2)*16} q10 -6 20 0 q10 6 20 0" stroke="#fff" stroke-opacity=".5" stroke-width="2.5" fill="none"/>')
    if lvl == 0:
        s.append(f'<g transform="translate(720 {y+6})"><path d="M0 22 h40 l-8 10 h-26 z" fill="#fff" {O(2.5)}/><path d="M18 20 v-34 l16 30 z" fill="#fff" {O(2.5)}/></g>')
    # lighthouse on a far point
    s.append(f'<path d="M0 {y+10} q40 -8 80 4 v42 h-80 z" fill="{fade("#8C8A6E", lvl)}"/>')
    s.append(f'<path d="M30 {y+8} l4 -54 h12 l4 54 z" fill="#FBF8F0" {O(2.5)}/><rect x="31" y="{y-30}" width="18" height="10" fill="#C8312B"/>')
    s.append(f'<rect x="33" y="{y-56}" width="14" height="10" fill="{"#FFE28A" if lvl < 2 else "#7A7A70"}" {O(2)}/>')
    return "".join(s)


def defs(lvl):
    return (G.defs_common("S", ENV[lvl]) +
            '<clipPath id="hroof"><path d="M232 206 L698 206 L664 150 L628 118 L302 118 L266 150 Z"/></clipPath>'
            '<linearGradient id="hshade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".18"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".18"/></linearGradient>')


def scene(tier):
    G.K = 1.0
    lvl = TIERS.index(tier)
    env = ENV[lvl]
    rnd = random.Random(70 + lvl)
    body, (dx0, dx1), meta = harbor(lvl, random.Random(5 + lvl))
    ground = meta["ground"]
    s = [G.svg_open(800, 600, f"Slumlord Tycoon Harbor Point house - {tier}"), f"<defs>{defs(lvl)}</defs>"]
    sk = G.sky_and_lawn(env, lvl, rnd, ground=ground)
    # insert the sea between the sky and the lawn
    i = sk.index(f'<rect x="0" y="{ground-14}"')
    s.append(sk[:i] + sea(lvl) + sk[i:])
    s.append(body)
    s.append(G.walkway(dx0 + 6, dx1 - 6, ground, lvl))
    s.append(fence(lvl, y0=452, gap=(dx0 - 14, dx1 + 14)))
    s.append(G.yard_junk(lvl, rnd, ground + 80, (dx0, dx1), couch_x=580, bags_x=60))
    if lvl == 3:
        s.append(crow(*meta["crow"]))
    s.append("</svg>")
    return "".join(s)


def icon(tier):
    lvl = TIERS.index(tier)
    env = ENV[lvl]
    G.K = 2.4
    body, (dx0, dx1), meta = harbor(lvl, random.Random(5 + lvl))
    ground = meta["ground"]
    x0, y0, x1 = 100, 34, 706
    sc = min(236 / (x1 - x0), 190 / (ground - y0))
    tx = 128 - (x0 + x1) / 2 * sc
    gy = 200
    ty = gy - ground * sc
    s = [G.svg_open(256, 256, f"Slumlord Tycoon Harbor Point house icon - {tier}"), "<defs>", defs(lvl),
         '<clipPath id="ibg"><rect width="256" height="256" rx="44"/></clipPath></defs>', '<g clip-path="url(#ibg)">',
         '<rect width="256" height="256" fill="url(#skyS)"/>',
         f'<rect y="{gy-30}" width="256" height="30" fill="{("#5BA9D6", "#6E9FB8", "#78929A", "#6F7F78")[lvl]}"/>',
         f'<rect y="{gy-4}" width="256" height="{256-gy+4}" fill="{env["grass"]}"/>',
         f'<g transform="translate({tx:.1f} {ty:.1f}) scale({sc:.4f})">{body}</g>']
    wx0, wx1 = tx + dx0 * sc, tx + dx1 * sc
    s.append(f'<polygon points="{wx0:.0f},{gy} {wx1:.0f},{gy} {wx1+18:.0f},256 {wx0-18:.0f},256" fill="#CFCAC0" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    G.K = 1.0
    s.append(f'<g transform="translate(0 180) scale(0.32 0.45)">{fence(lvl, y0=40, gap=(int((wx0-12)/0.32), int((wx1+12)/0.32)), W=800)}</g>')
    s.append("</g>")
    s.append(f'<rect x="2" y="2" width="252" height="252" rx="43" fill="none" stroke="{INK}" stroke-width="4"/></svg>')
    return "".join(s)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for t in TIERS:
        (out / f"house_scene_harbor_{t}.svg").write_text(scene(t))
        (out / f"house_icon_harbor_{t}.svg").write_text(icon(t))
    print("ok")
