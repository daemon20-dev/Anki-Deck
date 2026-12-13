"""Generate src/redesign/scene.html — the animated "Lumen" background.

    python3 tools/gen_fresco.py && python3 tools/build_redesign.py

A painted sky seen through a triumphal arch in the classical style: fluted
Corinthian columns on pedestals, an entablature with a Greek key frieze and
a tablet reading SAPERE AVDE ("dare to know"), a voussoir archivolt with a
keystone, and side bays with a niche and urn, a laurel relief and a
garland panel. Through the arch: a sun inside still brush rings, swirling
clouds, a drifting cloud bank, stars at night and beams of light.

Strict palette: every colour is one of seven CSS variables (midnight,
navy, lapis, ochre, parchment, sepia, vermilion) at some opacity, given
roles per mode in styling.css. The left side is drawn once and mirrored.

Every layer shares one viewBox (1440 x 900, anchored to the bottom
centre), so the layers line up on any screen. Only transform and opacity
are animated.
"""
import base64
import math
import os
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "redesign" / "scene.html"
R = random.Random(20261213)
VB = 'viewBox="0 0 1440 900" preserveAspectRatio="xMidYMax slice"'
SX, SY = 720, 330                 # the sun
AX, AY = 720, 530                 # arch centre on the springline
A_IN, A_OUT = 295, 345            # archivolt radii
CORN, FRZ, ARC, ARC_B = 70, 100, 138, 168   # cornice top, frieze top, architrave top, architrave bottom
STEP = 862                        # top of the steps
REV = 22                          # depth of the arch opening's reveal
MIRROR = 'transform="matrix(-1 0 0 1 1440 0)"'


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def layer(cls, body):
    return f'  <div class="lx-l {cls}"><svg {VB} aria-hidden="true">{body}</svg></div>\n'


def stop(off, var, op=1):
    return f'<stop offset="{off}" style="stop-color:var({var});stop-opacity:{op}"/>'


def poly(pts):
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts)


# ════════════════ SKY ════════════════
sky = ('<defs>'
       '<linearGradient id="lx-g-wash" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="900">'
       + stop(0, "--wash", "var(--wash-0)") + stop(.5, "--wash", "var(--wash-1)") + stop(1, "--wash", "var(--wash-2)") +
       '</linearGradient>'
       '<linearGradient id="lx-g-deep" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="900">'
       + stop(0, "--deep", "var(--deep-0)") + stop(.45, "--deep", 0) +
       '</linearGradient>'
       f'<radialGradient id="lx-g-warm" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="520">'
       + stop(0, "--warm", .95) + stop(.25, "--warm", .55) + stop(.6, "--warm", .14) + stop(1, "--warm", 0) +
       '</radialGradient></defs>'
       '<rect x="-400" y="-200" width="2240" height="1200" class="lx-sky"/>'
       '<rect x="-400" y="-200" width="2240" height="1200" fill="url(#lx-g-wash)"/>'
       '<rect x="-400" y="-200" width="2240" height="1200" fill="url(#lx-g-deep)"/>')
warm = '<rect x="-400" y="-200" width="2240" height="1200" fill="url(#lx-g-warm)"/>'

star_pts = [(R.uniform(380, 1060), R.uniform(150, 760), R.uniform(.7, 1.7)) for _ in range(46)]
stars_a = '<g class="lx-star">' + "".join(f'<circle cx="{round(x)}" cy="{round(y)}" r="{f(r)}"/>' for x, y, r in star_pts[::2]) + '</g>'
stars_b = '<g class="lx-star">' + "".join(f'<circle cx="{round(x)}" cy="{round(y)}" r="{f(r)}"/>' for x, y, r in star_pts[1::2]) + '</g>'


# Sun vortex: concentric brush rings (two sets, turning opposite ways)
def rings(radii, seed):
    rng = random.Random(seed)
    out = []
    for r in radii:
        circ = 2 * math.pi * r
        dashes, left = [], circ
        while left > 0:
            d = rng.uniform(14, 70) * (0.6 + r / 300)
            g = rng.uniform(4, 22)
            dashes += [d, g]
            left -= d + g
        cls = rng.choice(["lx-r-lit", "lx-r-lit", "lx-r-gold"])
        out.append(f'<circle cx="{SX}" cy="{SY}" r="{f(r)}" fill="none" class="{cls}" '
                   f'stroke-width="{f(rng.uniform(1.6, 4.2) * (0.7 + r / 400))}" stroke-linecap="round" '
                   f'stroke-dasharray="{" ".join(f(x) for x in dashes)}" '
                   f'opacity="{f(max(.12, 1 - r / 330) * rng.uniform(.7, 1))}"/>')
    return "".join(out)


core = (f'<defs><radialGradient id="lx-g-core" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="92">'
        + stop(0, "--sun-0") + stop(.45, "--sun-0", .92) + stop(.75, "--sun-1", .7) + stop(1, "--sun-1", 0) +
        f'</radialGradient></defs><circle cx="{SX}" cy="{SY}" r="92" fill="url(#lx-g-core)"/>')
# kept inside the window's upper sky: larger rings left stray dashes among the low clouds
sun_rings = rings([44, 66, 92, 122, 156, 188], 3) + rings([55, 80, 108, 140, 172], 8)

rays = []
for i in range(22):
    a = 2 * math.pi * i / 22 + R.uniform(-.05, .05)
    w = R.uniform(.035, .07)
    L = R.uniform(420, 760)
    p = [(SX + 60 * math.cos(a - w / 3), SY + 60 * math.sin(a - w / 3)),
         (SX + L * math.cos(a - w), SY + L * math.sin(a - w)),
         (SX + L * math.cos(a + w), SY + L * math.sin(a + w)),
         (SX + 60 * math.cos(a + w / 3), SY + 60 * math.sin(a + w / 3))]
    rays.append(f'<path d="{poly(p)} Z" opacity="{f(R.uniform(.25, .6))}"/>')
rays = (f'<defs><radialGradient id="lx-g-ray" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="760">'
        + stop(0, "--sun-1", .55) + stop(.5, "--sun-1", .16) + stop(1, "--sun-1", 0) +
        f'</radialGradient></defs><g fill="url(#lx-g-ray)">{"".join(rays)}</g>')


# Painterly clouds: shade, body, sunlit side and a bright rim, lit from the sun
def cloud(cx, cy, size, rng, lx=None, ly=None, soft=False):
    if lx is None:
        dx, dy = SX - cx, SY - cy
        n = math.hypot(dx, dy) or 1
        lx, ly = dx / n, dy / n
    puffs = []
    for _ in range(rng.randint(7, 11)):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0, size * .55)
        puffs.append((cx + math.cos(a) * d * 1.5, cy + math.sin(a) * d * .7, size * rng.uniform(.32, .58)))
    shade = "".join(f'<circle cx="{round(x - lx * s * .24)}" cy="{round(y - ly * s * .24)}" r="{round(s)}"/>' for x, y, s in puffs)
    body = "".join(f'<circle cx="{round(x)}" cy="{round(y)}" r="{round(s * .92)}"/>' for x, y, s in puffs)
    # soft clouds (the low bank behind the hills) get feathered light, so
    # their highlights don't read as round bushes behind the trees
    lf = ' fill="url(#lx-g-softlit)"' if soft else ""
    rf = ' fill="url(#lx-g-softrim)"' if soft else ""
    lit = "".join(f'<circle cx="{round(x + lx * s * .2)}" cy="{round(y + ly * s * .2)}" r="{round(s * .74)}"{lf}/>'
                  for x, y, s in puffs)
    rim = "".join(f'<circle cx="{round(x + lx * s * .4)}" cy="{round(y + ly * s * .4)}" r="{round(s * .56)}"{rf}/>'
                  for x, y, s in puffs)
    return (f'<g class="lx-c-shade">{shade}</g><g class="lx-c-body">{body}</g>'
            f'<g class="lx-c-lit">{lit}</g><g class="lx-c-rim">{rim}</g>')


crng = random.Random(41)
for arm in range(7):            # (the old wind streaks; kept so the clouds keep their places)
    crng.uniform(-.2, .2); crng.uniform(1.4, 3.2); crng.uniform(60, 140); crng.uniform(14, 40); crng.uniform(.16, .3)
swirl = []
for i in range(46):
    t = i / 46
    ang = t * 2 * math.pi * 1.6 + crng.uniform(-.15, .15)
    rad = 190 + t * 320 + crng.uniform(-25, 25)
    cx, cy = SX + math.cos(ang) * rad * 1.2, SY + math.sin(ang) * rad * .8
    swirl.append(cloud(cx, cy, crng.uniform(30, 62) * (0.75 + t * .6), crng))
swirl = "".join(swirl)  # clouds only: the spiral wind streaks read as stray lines across the sky

# Cloud bank at the foot of the sky, periodic over 1440 so the strip loops seamlessly
brng = random.Random(77)
spec, x = [], 0
while x < 1440:
    size = brng.uniform(80, 140)
    spec.append((x, brng.uniform(760, 820), size, brng.randint(0, 10 ** 6)))
    x += size * 1.3
bank = ['<g id="lx-bp">'] + [cloud(x, y, size, random.Random(seed), 0, -1, soft=True) for x, y, size, seed in spec] + ['</g>']
bank += [f'<use href="#lx-bp" x="{off}"/>' for off in (-1440, 1440, 2880)]
bank = ('<defs><radialGradient id="lx-g-softlit">' + stop(0, "--cl-lit", 1) + stop(.55, "--cl-lit", .7) + stop(1, "--cl-lit", 0)
        + '</radialGradient><radialGradient id="lx-g-softrim">' + stop(0, "--cl-rim", 1) + stop(.4, "--cl-rim", .5) + stop(1, "--cl-rim", 0)
        + '</radialGradient></defs>'
        + '<rect x="-1440" y="830" width="5760" height="120" class="lx-c-body"/>' + "".join(bank))


# ════════════════ ARCHITECTURE ════════════════
# Classes (colours in styling.css): lx-st stone, lx-sh shadow, lx-lt light,
# lx-rc recess, lx-ln fine line, lx-gd gilded line, lx-gf gilded fill.
def column(cx, r=28, top=ARC_B, base=800):
    """A fluted Corinthian column on a pedestal, lit from the centre of the arch."""
    cap_h = 58
    s0, s1 = top + cap_h, base
    o = []
    def solid(d):                       # stone with the column's round shading, the same at top and bottom
        return f'<path d="{d}" class="lx-st"/><path d="{d}" fill="url(#lx-g-col)"/>'

    def box(x, y, w, h, rr=0):
        if not rr:
            return f"M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}Z"
        return (f"M{f(x + rr)} {f(y)}H{f(x + w - rr)}A{rr} {rr} 0 0 1 {f(x + w)} {f(y + rr)}V{f(y + h - rr)}"
                f"A{rr} {rr} 0 0 1 {f(x + w - rr)} {f(y + h)}H{f(x + rr)}A{rr} {rr} 0 0 1 {f(x)} {f(y + h - rr)}"
                f"V{f(y + rr)}A{rr} {rr} 0 0 1 {f(x + rr)} {f(y)}Z")
    # pedestal (with a sunk panel) and attic base: two rounded rings and a plinth, shaded
    # and gilded like the capital, so the foot of the column matches its head
    o.append(solid(box(cx - r - 14, base + 26, 2 * r + 28, STEP - base - 26)))
    o.append(f'<rect x="{f(cx - r - 6)}" y="{base + 36}" width="{2 * r + 12}" height="{STEP - base - 46}" class="lx-rc" rx="1"/>')
    o.append(solid(box(cx - r - 20, base + 22, 2 * r + 40, 7))
             + f'<path d="M{f(cx - r - 20)} {base + 22}h{2 * r + 40}M{f(cx - r - 20)} {base + 29}h{2 * r + 40}" class="lx-gd" stroke-width="1"/>')
    o.append(solid(box(cx - r - 11, base + 12, 2 * r + 22, 11, 5)) + solid(box(cx - r - 6, base + 2, 2 * r + 12, 11, 5))
             + f'<path d="M{f(cx - r - 9)} {base + 17.5}h{2 * r + 18}M{f(cx - r - 4)} {base + 7.5}h{2 * r + 8}" class="lx-ln" stroke-width=".8"/>')
    # a gilded fillet where the shaft meets the base, as the necking does under the capital
    o.append(solid(box(cx - r + 1, base - 1, 2 * r - 2, 4))
             + f'<path d="M{f(cx - r - 4)} {base + 2.5}h{2 * r + 8}" class="lx-gd" stroke-width="1"/>')
    # shaft with entasis, shading and flutes
    sh = (f"M{f(cx - r)} {s1} C{f(cx - r - 2)} {f((s0 + s1) / 2)} {f(cx - r + 3)} {s0 + 20} {f(cx - r + 3)} {s0} "
          f"L{f(cx + r - 3)} {s0} C{f(cx + r - 3)} {s0 + 20} {f(cx + r + 2)} {f((s0 + s1) / 2)} {f(cx + r)} {s1} Z")
    o.append(f'<path d="{sh}" class="lx-st"/><path d="{sh}" fill="url(#lx-g-col)"/>')
    for k in range(1, 8):
        fx = cx - r + 3 + k * (2 * r - 6) / 8
        o.append(f'<path d="M{f(fx)} {s0 + 6}V{s1 - 6}" class="lx-ln" stroke-width="1.1" stroke-linecap="round"/>')
    # capital: necking, bell with two rows of acanthus, volutes, abacus
    ny = s0
    o.append(solid(box(cx - r + 1, ny - 5, 2 * r - 2, 6))
             + f'<path d="M{f(cx - r + 1)} {ny - 5}h{2 * r - 2}" class="lx-gd" stroke-width="1"/>')
    bell = f"M{f(cx - r + 2)} {ny - 5} L{f(cx - r - 10)} {top + 14} L{f(cx + r + 10)} {top + 14} L{f(cx + r - 2)} {ny - 5} Z"
    o.append(f'<path d="{bell}" class="lx-st"/><path d="{bell}" fill="url(#lx-g-col)"/>')
    for row, (yb, h, n) in enumerate(((ny - 5, 22, 5), (ny - 20, 22, 4))):
        w = (2 * r + 6 + row * 10) / n
        x0 = cx - (2 * r + 6 + row * 10) / 2
        for k in range(n):
            lx_ = x0 + k * w
            leaf = (f"M{f(lx_ + 1)} {f(yb)} C{f(lx_ - 2)} {f(yb - h * .6)} {f(lx_ + w * .25)} {f(yb - h)} {f(lx_ + w / 2)} {f(yb - h - 4)} "
                    f"C{f(lx_ + w * .75)} {f(yb - h)} {f(lx_ + w + 2)} {f(yb - h * .6)} {f(lx_ + w - 1)} {f(yb)} Z")
            o.append(solid(leaf) + f'<path d="{leaf}" fill="none" class="lx-gd" stroke-width=".9"/>'
                     f'<path d="M{f(lx_ + w / 2)} {f(yb - 2)}V{f(yb - h)}" class="lx-ln" stroke-width=".7"/>')
    for side in (-1, 1):
        vx, vy = cx + side * (r + 9), top + 20
        o.append(f'<circle cx="{f(vx)}" cy="{vy}" r="7" class="lx-st"/><circle cx="{f(vx)}" cy="{vy}" r="7" fill="url(#lx-g-col)"/>'
                 f'<path d="M{f(vx)} {vy - 7} A7 7 0 1 {1 if side > 0 else 0} {f(vx + side * 2)} {vy + 7} '
                 f'A4.5 4.5 0 1 {1 if side > 0 else 0} {f(vx)} {vy - 2} A2 2 0 1 {1 if side > 0 else 0} {f(vx + side * 1.5)} {vy + 1.5}" '
                 f'fill="none" class="lx-gd" stroke-width="1.1"/>')
    ab = f"M{f(cx - r - 18)} {top + 12} Q{cx} {top + 4} {f(cx + r + 18)} {top + 12} L{f(cx + r + 20)} {top} L{f(cx - r - 20)} {top} Z"
    o.append(solid(ab) + f'<path d="{ab}" fill="none" class="lx-gd" stroke-width="1"/>'
             f'<circle cx="{cx}" cy="{top + 12}" r="3.2" class="lx-gf"/>')
    return "".join(o)


def wreath(cx, cy, r, n=22):
    """A laurel wreath tied with a ribbon."""
    o = [f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="none" class="lx-gd" stroke-width="1.2"/>']
    for k in range(n):
        a = math.pi * .62 + k * (2 * math.pi * .88) / n
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        for side in (-1, 1):
            la = a + math.pi / 2 + side * .5
            ex, ey = px + 9 * math.cos(la + side * .3), py + 9 * math.sin(la + side * .3)
            o.append(f'<path d="M{f(px)} {f(py)} Q{f((px + ex) / 2 + 3 * math.cos(la + 1.2))} {f((py + ey) / 2 + 3 * math.sin(la + 1.2))} '
                     f'{f(ex)} {f(ey)} Q{f((px + ex) / 2 - 3 * math.cos(la + 1.2))} {f((py + ey) / 2 - 3 * math.sin(la + 1.2))} {f(px)} {f(py)} Z" class="lx-gf"/>')
    by = cy + r
    o.append(f'<path d="M{f(cx)} {f(by)} q-10 12 -16 30 M{f(cx)} {f(by)} q10 12 16 30" fill="none" class="lx-gd" stroke-width="1.4" stroke-linecap="round"/>'
             f'<circle cx="{f(cx)}" cy="{f(by)}" r="3" class="lx-gf"/>')
    return "".join(o)


def garland(x0, x1, y, sag):
    """A swag of leaves hanging between two points, with ribbons at the ends."""
    o = []
    n = 26
    for k in range(n + 1):
        t = k / n
        x = x0 + (x1 - x0) * t
        yy = y + sag * 4 * t * (1 - t)
        s = 4 + 5 * math.sin(math.pi * t)
        o.append(f'<ellipse cx="{f(x)}" cy="{f(yy)}" rx="{f(s)}" ry="{f(s * .62)}" transform="rotate({f(-50 + 100 * t)} {f(x)} {f(yy)})" class="lx-gf"/>')
    for x in (x0, x1):
        o.append(f'<circle cx="{f(x)}" cy="{y - 2}" r="3.4" class="lx-gf"/>'
                 f'<path d="M{f(x)} {y} c-4 14 4 26 -2 44 M{f(x)} {y} c4 14 -3 30 3 50" fill="none" class="lx-gd" stroke-width="1.1" stroke-linecap="round"/>')
    return "".join(o)


def urn(cx, base):
    body = (f"M{cx - 16} {base} L{cx + 16} {base} L{cx + 12} {base - 8} C{cx + 34} {base - 30} {cx + 36} {base - 62} {cx + 20} {base - 84} "
            f"L{cx + 14} {base - 96} L{cx + 20} {base - 104} L{cx - 20} {base - 104} L{cx - 14} {base - 96} L{cx - 20} {base - 84} "
            f"C{cx - 36} {base - 62} {cx - 34} {base - 30} {cx - 12} {base - 8} Z")
    return (f'<path d="{body}" class="lx-st"/><path d="{body}" fill="url(#lx-g-col)"/>'
            f'<path d="{body}" fill="none" class="lx-gd" stroke-width="1"/>'
            f'<path d="M{cx - 30} {base - 52} Q{cx} {base - 44} {cx + 30} {base - 52}" fill="none" class="lx-ln" stroke-width="1.2"/>'
            f'<path d="M{cx - 18} {base - 86} c-14 0 -18 14 -12 22 M{cx + 18} {base - 86} c14 0 18 14 12 22" fill="none" class="lx-gd" stroke-width="1.6"/>')


def left_half():
    o = []
    # wall from the far edge to the pier, under the entablature
    o.append(f'<rect x="-400" y="{ARC_B}" width="{400 + AX - A_IN}" height="{STEP - ARC_B}" class="lx-st"/>')
    # rusticated courses on the outer wall
    o.append(f'<rect x="-400" y="{ARC_B + 40}" width="{400 + AX - A_IN}" height="{STEP - ARC_B - 40}" fill="url(#lx-p-blocks)"/>')
    # far bay (x < 132): tall panel with a garland swag
    o.append(f'<rect x="-6" y="{ARC_B + 36}" width="110" height="560" class="lx-rc"/>'
             f'<rect x="-6" y="{ARC_B + 36}" width="110" height="560" fill="none" class="lx-gd" stroke-width="1.1"/>'
             f'<rect x="4" y="{ARC_B + 46}" width="90" height="540" fill="none" class="lx-ln" stroke-width=".8"/>')
    o.append(garland(10, 90, ARC_B + 80, 46))
    o.append(garland(10, 90, ARC_B + 470, 40))
    # middle bay (x 188..312): relief panel above a niche with an urn
    bx0, bx1 = 192, 308
    o.append(f'<rect x="{bx0}" y="{ARC_B + 60}" width="{bx1 - bx0}" height="130" class="lx-rc"/>'
             f'<rect x="{bx0}" y="{ARC_B + 60}" width="{bx1 - bx0}" height="130" fill="none" class="lx-gd" stroke-width="1.1"/>')
    nx0, nx1, ntop, nbot = 206, 294, ARC_B + 270, 720
    nr = (nx1 - nx0) / 2
    niche = f"M{nx0} {nbot} V{ntop + nr} A{nr} {nr} 0 0 1 {nx1} {ntop + nr} V{nbot} Z"
    o.append(f'<path d="{niche}" class="lx-rc"/><path d="{niche}" fill="url(#lx-g-niche)"/>'
             f'<path d="{niche}" fill="none" class="lx-gd" stroke-width="1.2"/>')
    ncx, ncy = (nx0 + nx1) / 2, ntop + nr
    for k in range(1, 12):                                   # scallop shell in the half-dome
        a = math.pi + k * math.pi / 12
        o.append(f'<path d="M{f(ncx)} {f(ncy)} L{f(ncx + (nr - 6) * math.cos(a))} {f(ncy + (nr - 6) * math.sin(a))}" class="lx-ln" stroke-width="1"/>')
    o.append(f'<path d="M{f(ncx - nr + 6)} {f(ncy)} A{nr - 6} {nr - 6} 0 0 1 {f(ncx + nr - 6)} {f(ncy)}" fill="none" class="lx-gd" stroke-width=".9"/>')
    o.append(f'<rect x="{ncx - 26}" y="{nbot - 30}" width="52" height="30" class="lx-st"/>'
             f'<path d="M{ncx - 26} {nbot - 30}h52" class="lx-gd" stroke-width="1"/>')
    o.append(urn(ncx, nbot - 30))
    # the pier and the impost the arch springs from
    o.append(f'<rect x="{AX - A_IN}" y="{AY - 10}" width="{REV}" height="{STEP - AY + 10}" class="lx-st"/>'
             f'<rect x="{AX - A_IN}" y="{AY - 10}" width="{REV}" height="{STEP - AY + 10}" fill="url(#lx-g-jamb)"/>'
             f'<path d="M{AX - A_IN + REV} {AY}V{STEP}" class="lx-gd" stroke-width="1"/>'
             f'<rect x="{AX - A_OUT - 4}" y="{AY - 10}" width="{A_OUT - A_IN + 4}" height="16" class="lx-st"/>'
             f'<path d="M{AX - A_OUT - 4} {AY - 10}h{A_OUT - A_IN + 4}M{AX - A_OUT - 4} {AY + 6}h{A_OUT - A_IN + 4}" class="lx-gd" stroke-width="1"/>')
    return "".join(o)



PAINT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paintings")


def painting(name, x, y, w, h, tone="lx-pt-tone"):
    """A framed portion of a painting set into a wall panel. Not mirrored, so each side gets its own."""
    with open(os.path.join(PAINT_DIR, name + ".webp"), "rb") as fh:
        data = base64.b64encode(fh.read()).decode()
    return (f'<rect x="{x - 5}" y="{y - 5}" width="{w + 10}" height="{h + 10}" class="lx-pt-mat"/>'
            f'<image href="data:image/webp;base64,{data}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{tone}"/>'
            f'<path d="M{x + w} {y} H{x} V{y + h}" fill="none" class="lx-pt-in" stroke-width="5"/>'
            f'<rect x="{x - 5}" y="{y - 5}" width="{w + 10}" height="{h + 10}" fill="none" class="lx-gd" stroke-width="1.8"/>'
            f'<rect x="{x - .5}" y="{y - .5}" width="{w + 1}" height="{h + 1}" fill="none" class="lx-gd" stroke-width=".8"/>')


def paintings():
    # near panels: School of Athens (Plato and Aristotle; Diogenes on the steps). Far bays: Icarus; a ceiling apotheosis
    near, far = (198, ARC_B + 66, 104, 118), (12, ARC_B + 172, 74, 248)
    mx = lambda b: (1440 - b[0] - b[2],) + b[1:]
    return (painting("athens", *near) + painting("diogenes", *mx(near))
            + painting("icarus", *far, "lx-pt-tone lx-pt-far") + painting("apoth", *mx(far), "lx-pt-tone lx-pt-far"))

def cast(cx, r=28, top=ARC_B, base=800, dx=-22):
    """The soft shadow a column throws on the wall just behind it, on the side away from the opening."""
    return (f'<path d="M{f(cx - r - 10 + dx)} {top + 6} H{f(cx + r + 6 + dx)} L{f(cx + r + dx)} {top + 60} '
            f'L{f(cx + r + dx + 4)} {base} H{f(cx - r + dx + 4)} L{f(cx - r + dx)} {top + 60} Z" '
            f'fill="url(#lx-g-cast)" filter="url(#lx-f-soft)"/>')


def left_columns():
    return cast(160) + cast(340, dx=-16) + column(160) + column(340)


def archivolt():
    o = []
    # spandrels: fill between the arch and the entablature
    sp = (f"M{AX - A_OUT - 4} {ARC_B} L{AX + A_OUT + 4} {ARC_B} L{AX + A_OUT + 4} {AY - 10} "
          f"L{AX + A_OUT} {AY} A{A_OUT} {A_OUT} 0 0 0 {AX - A_OUT} {AY} L{AX - A_OUT - 4} {AY - 10} Z")
    o.append(f'<path d="{sp}" class="lx-st"/><path d="{sp}" fill="url(#lx-p-bricks)"/>')
    for side in (-1, 1):
        o.append(f'<circle cx="{AX + side * 286}" cy="{ARC_B + 58}" r="31" class="lx-st"/>'
                 f'<circle cx="{AX + side * 286}" cy="{ARC_B + 58}" r="31" fill="none" class="lx-ln" stroke-width=".9"/>')
        o.append(wreath(AX + side * 286, ARC_B + 58, 24, 18))
    # the arch band
    o0, o1 = (AX - A_OUT, AY), (AX + A_OUT, AY)
    band = (f"M{o0[0]} {AY} A{A_OUT} {A_OUT} 0 0 1 {o1[0]} {AY} L{AX + A_IN} {AY} "
            f"A{A_IN} {A_IN} 0 0 0 {AX - A_IN} {AY} Z")
    o.append(f'<path d="{band}" class="lx-st"/><path d="{band}" fill="url(#lx-g-arch)"/>')
    for rr, w, cls in ((A_IN + 1, 1.6, "lx-gd"), (A_IN + 9, .8, "lx-ln"), (A_IN + 18, .8, "lx-ln"), (A_OUT - 7, .8, "lx-ln"), (A_OUT - 1, 1.6, "lx-gd")):
        o.append(f'<path d="M{AX - rr} {AY} A{rr} {rr} 0 0 1 {AX + rr} {AY}" fill="none" class="{cls}" stroke-width="{w}"/>')
    # voussoir joints, and a rosette on every other stone
    n = 21
    for k in range(1, n):
        a = math.pi - k * math.pi / n
        if abs(a - math.pi / 2) < .09:
            continue
        p0 = (AX + (A_IN + 1) * math.cos(a), AY - (A_IN + 1) * math.sin(a))
        p1 = (AX + (A_OUT - 1) * math.cos(a), AY - (A_OUT - 1) * math.sin(a))
        o.append(f'<path d="M{f(p0[0])} {f(p0[1])} L{f(p1[0])} {f(p1[1])}" class="lx-ln" stroke-width="1"/>')
        if k % 2:
            am = a + math.pi / n / 2
            rx_, ry_ = AX + (A_IN + 31) * math.cos(am), AY - (A_IN + 31) * math.sin(am)
            o.append(f'<circle cx="{f(rx_)}" cy="{f(ry_)}" r="5.5" fill="none" class="lx-gd" stroke-width="1"/>'
                     f'<circle cx="{f(rx_)}" cy="{f(ry_)}" r="1.8" class="lx-gf"/>')
    # the reveal: the thickness of the arch seen from below, shaded into the opening
    rv = (f"M{AX - A_IN} {AY} A{A_IN} {A_IN} 0 0 1 {AX + A_IN} {AY} L{AX + A_IN - REV} {AY} "
          f"A{A_IN - REV} {A_IN - REV} 0 0 0 {AX - A_IN + REV} {AY} Z")
    o.append(f'<path d="{rv}" class="lx-st"/><path d="{rv}" fill="url(#lx-g-reveal)"/>'
             f'<path d="M{AX - A_IN + REV} {AY} A{A_IN - REV} {A_IN - REV} 0 0 1 {AX + A_IN - REV} {AY}" fill="none" class="lx-gd" stroke-width="1"/>')
    # keystone with a scroll
    kt = f"M{AX - 22} {ARC_B} L{AX + 22} {ARC_B} L{AX + 17} {AY - A_IN + 10} L{AX - 17} {AY - A_IN + 10} Z"
    o.append(f'<path d="{kt}" class="lx-st"/><path d="{kt}" fill="url(#lx-g-col)"/><path d="{kt}" fill="none" class="lx-gd" stroke-width="1.2"/>'
             f'<path d="M{AX} {ARC_B + 20} c-9 0 -9 12 0 12 c9 0 9 14 0 14 c-6 0 -6 -8 0 -8" fill="none" class="lx-gd" stroke-width="1.4"/>'
             f'<path d="M{AX - 8} {AY - A_IN - 8} q8 10 16 0" fill="none" class="lx-gd" stroke-width="1.2"/>')
    return "".join(o)


def entablature():
    o = []
    # attic above the cornice, with coffers and rosettes
    o.append(f'<rect x="-400" y="-200" width="2240" height="{CORN + 200}" class="lx-st"/>')
    for k in range(-6, 30):
        x = k * 64 + 8
        o.append(f'<rect x="{x}" y="{CORN - 58}" width="50" height="44" rx="2" class="lx-rc"/>'
                 f'<rect x="{x + 7}" y="{CORN - 51}" width="36" height="30" rx="1" fill="none" class="lx-ln" stroke-width=".8"/>'
                 f'<circle cx="{x + 25}" cy="{CORN - 36}" r="6" fill="none" class="lx-gd" stroke-width="1"/>'
                 f'<circle cx="{x + 25}" cy="{CORN - 36}" r="2" class="lx-gf"/>')
    # cornice with dentils
    o.append(f'<rect x="-400" y="{CORN}" width="2240" height="{FRZ - CORN}" class="lx-st"/>'
             f'<path d="M-400 {CORN}H1840" class="lx-gd" stroke-width="1.4"/>'
             f'<rect x="-400" y="{CORN}" width="2240" height="8" class="lx-sh"/>')
    o.append(f'<pattern id="lx-p-dent" patternUnits="userSpaceOnUse" x="-400" y="{CORN + 12}" width="15" height="11">'
             '<rect width="9" height="11" class="lx-rc"/></pattern>'
             f'<rect x="-400" y="{CORN + 12}" width="2240" height="11" fill="url(#lx-p-dent)"/>')
    o.append(f'<path d="M-400 {FRZ - 4}H1840" class="lx-ln" stroke-width="1"/>')
    # frieze: Greek key, with a tablet in the middle
    o.append(f'<rect x="-400" y="{FRZ}" width="2240" height="{ARC - FRZ}" class="lx-st"/>'
             f'<path d="M-400 {FRZ}H1840M-400 {ARC}H1840" class="lx-gd" stroke-width="1.2"/>')
    h, top = ARC - FRZ - 12, FRZ + 6
    key = []
    for x in range(-400, 1840, int(h)):
        if 540 < x + h / 2 < 900:
            continue
        u = h
        pts = [(x, top + u), (x, top), (x + u * .8, top), (x + u * .8, top + u * .65), (x + u * .3, top + u * .65),
               (x + u * .3, top + u * .32), (x + u * .55, top + u * .32)]
        key.append(poly(pts) + f" M{f(x)} {f(top + u)} L{f(x + u)} {f(top + u)}")
    o.append(f'<path d="{" ".join(key)}" fill="none" class="lx-gd" stroke-width="2" stroke-linecap="square" stroke-linejoin="miter"/>')
    o.append(f'<rect x="556" y="{FRZ + 3}" width="328" height="{ARC - FRZ - 6}" class="lx-rc"/>'
             f'<rect x="556" y="{FRZ + 3}" width="328" height="{ARC - FRZ - 6}" fill="none" class="lx-gd" stroke-width="1.2"/>'
             f'<path d="M556 {FRZ + 3} l-14 {f((ARC - FRZ - 6) / 2)} l14 {f((ARC - FRZ - 6) / 2)} M884 {FRZ + 3} l14 {f((ARC - FRZ - 6) / 2)} l-14 {f((ARC - FRZ - 6) / 2)}" fill="none" class="lx-gd" stroke-width="1.2"/>'
             f'<text x="720" y="{ARC - 11}" text-anchor="middle" class="lx-inscr">SAPERE · AVDE</text>')
    # architrave in three fasciae
    o.append(f'<rect x="-400" y="{ARC}" width="2240" height="{ARC_B - ARC}" class="lx-st"/>'
             f'<path d="M-400 {ARC + 10}H1840M-400 {ARC + 20}H1840" class="lx-ln" stroke-width=".9"/>'
             f'<path d="M-400 {ARC_B}H1840" class="lx-gd" stroke-width="1.2"/>'
             f'<rect x="-400" y="{ARC_B}" width="2240" height="6" class="lx-sh"/>')
    return "".join(o)


steps = (f'<rect x="-400" y="{STEP}" width="2240" height="100" class="lx-st"/>'
         + "".join(f'<path d="M-400 {y}H1840" class="{c}" stroke-width="{w}"/>'
                   for y, c, w in ((STEP, "lx-gd", 1.3), (STEP + 13, "lx-ln", 1), (STEP + 26, "lx-ln", 1)))
         + f'<rect x="-400" y="{STEP}" width="2240" height="5" class="lx-lt"/>'
         + "".join(f'<path d="M-400 {y + 1.6}H1840" class="lx-hl" stroke-width=".8"/>' for y in (STEP + 13, STEP + 26))
         + "".join(f'<path d="M{x} {y0}V{y1}" class="lx-ln" stroke-width=".9" opacity=".75"/>'
                   f'<path d="M{x + 1.4} {y0 + 2}V{y1}" class="lx-hl" stroke-width=".6"/>'
                   for y0, y1, st, off in ((STEP, STEP + 13, 132, 20), (STEP + 13, STEP + 26, 132, 86), (STEP + 26, STEP + 60, 150, 44))
                   for x in range(-400 + off, 1840, st)))

arch_defs = ('<defs>'
             '<linearGradient id="lx-g-col" x1="0" y1="0" x2="1" y2="0">'
             + stop(0, "--st-shade", 0.96) + stop(.3, "--st-shade", 0.33) + stop(.62, "--st-lit", .7)
             + stop(.8, "--st-lit", .15) + stop(1, "--st-shade", 0.82) +
             '</linearGradient>'
             '<linearGradient id="lx-g-niche" x1="0" y1="0" x2="1" y2="0">'
             + stop(0, "--st-shade", 0.96) + stop(.55, "--st-shade", 0.26) + stop(1, "--st-shade", 0.75) +
             '</linearGradient>'
             f'<radialGradient id="lx-g-arch" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="420">'
             + stop(0, "--st-lit", .7) + stop(.75, "--st-lit", .25) + stop(1, "--st-shade", 0.54) +
             '</radialGradient>'
             '<linearGradient id="lx-g-jamb" x1="0" y1="0" x2="1" y2="0">'
             + stop(0, "--st-shade", 0.96) + stop(.7, "--st-shade", 0.33) + stop(1, "--st-lit", .55) +
             '</linearGradient>'
             f'<radialGradient id="lx-g-reveal" gradientUnits="userSpaceOnUse" cx="{AX}" cy="{AY}" r="{A_IN}">'
             + stop((A_IN - REV) / A_IN, "--st-lit", .6) + stop((A_IN - REV / 2) / A_IN, "--st-shade", 0.54)
             + stop(1, "--st-shade", 0.96) +
             '</radialGradient>'
             '<linearGradient id="lx-g-block" x1="0" y1="0" x2="0" y2="1">'
             + stop(0, "--st-shade", 0) + stop(1, "--st-shade", .32) +
             '</linearGradient>'
             # ashlar blocks 96 x 46 in staggered courses: a dark joint, a lit edge under it, and a
             # foot a touch darker, so each reads as a cut stone
             f'<pattern id="lx-p-blocks" patternUnits="userSpaceOnUse" x="-400" y="{ARC_B + 40}" width="96" height="92">'
             '<rect y="30" width="96" height="16" fill="url(#lx-g-block)"/><rect y="76" width="96" height="16" fill="url(#lx-g-block)"/>'
             '<path d="M0 .6H96M0 46.6H96M.6 0V46M48.6 46V92" class="lx-ln" stroke-width="1.1" opacity=".8"/>'
             '<path d="M0 2.1H96M0 48.1H96M2 2V46M50 48V92" class="lx-hl" stroke-width=".8"/></pattern>'
             # thin bricks 44 x 22 on the spandrels
             f'<pattern id="lx-p-bricks" patternUnits="userSpaceOnUse" x="{AX - A_OUT - 4}" y="{ARC_B + 22}" width="44" height="44">'
             '<path d="M0 .5H44M0 22.5H44M.5 0V22M22.5 22V44" class="lx-ln" stroke-width=".9" opacity=".7"/>'
             '<path d="M0 1.9H44M0 23.9H44" class="lx-hl" stroke-width=".7"/></pattern>'
             '<linearGradient id="lx-g-cast" x1="0" y1="0" x2="0" y2="1">'
             + stop(0, "--st-shade", 0.96) + stop(.5, "--st-shade", 0.68) + stop(1, "--st-shade", 0.33) +
             '</linearGradient>'
             # key light: from the sun through the arch, falling off to the edges
             f'<radialGradient id="lx-g-key" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY + 120}" r="980">'
             + stop(0, "--st-lit", .42) + stop(.3, "--st-lit", .14) + stop(.55, "--st-shade", 0.16)
             + stop(.8, "--st-shade", 0.75) + stop(1, "--st-shade", 0.96) +
             '</radialGradient>'
             # ambient occlusion: dark under the ceiling and along the ground
             '<linearGradient id="lx-g-ao" gradientUnits="userSpaceOnUse" x1="0" y1="-200" x2="0" y2="1000">'
             + stop(0, "--st-shade", 0.96) + stop(.33, "--st-shade", 0.26) + stop(.42, "--st-shade", 0.47)
             + stop(.48, "--st-shade", 0.05) + stop(.8, "--st-shade", 0.05) + stop(.88, "--st-shade", 0.54)
             + stop(1, "--st-shade", 0.96) +
             '</linearGradient>'
             '<linearGradient id="lx-g-floorsh" x1="0" y1="0" x2="0" y2="1">'
             + stop(0, "--st-shade", .92) + stop(.4, "--st-shade", .6) + stop(1, "--st-shade", .1) + '</linearGradient>'
             '<linearGradient id="lx-g-cornice" x1="0" y1="0" x2="0" y2="1">'
             + stop(0, "--st-shade", .85) + stop(.35, "--st-shade", .4) + stop(1, "--st-shade", 0) + '</linearGradient>'
             '<linearGradient id="lx-g-edge" x1="0" y1="0" x2="1" y2="0">'
             + stop(0, "--st-shade", .9) + stop(.55, "--st-shade", .45) + stop(1, "--st-shade", 0) + '</linearGradient>'
             '<filter id="lx-f-soft" x="-30%" y="-10%" width="160%" height="120%"><feGaussianBlur stdDeviation="7"/></filter>'
             # stone texture: large mottling in shade, fine pitting in light
             # (each is drawn once into a small seamless tile, then repeated: cheap to paint)
             '<filter id="lx-f-stone" x="0" y="0" width="1" height="1">'
             '<feTurbulence type="fractalNoise" baseFrequency=".15 .19" numOctaves="2" seed="7" stitchTiles="stitch" result="n"/>'
             '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.2 0 0 0 -.92" result="a"/>'
             '<feFlood class="lx-fl-shade" result="c"/><feComposite in="c" in2="a" operator="in"/></filter>'
             '<filter id="lx-f-pits" x="0" y="0" width="1" height="1">'
             '<feTurbulence type="fractalNoise" baseFrequency=".38" numOctaves="1" seed="3" stitchTiles="stitch" result="n"/>'
             '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  3.4 0 0 0 -1.75" result="a"/>'
             '<feFlood class="lx-fl-lit" result="c"/><feComposite in="c" in2="a" operator="in"/></filter>'
             '<pattern id="lx-p-stone" patternUnits="userSpaceOnUse" width="100" height="100">'
             '<rect width="100" height="100" filter="url(#lx-f-stone)"/></pattern>'
             '<pattern id="lx-p-pits" patternUnits="userSpaceOnUse" width="80" height="80">'
             '<rect width="80" height="80" filter="url(#lx-f-pits)"/></pattern>'
             '</defs>')
def floor_shadow(cx, w, base=STEP, reach=140):
    """The shadow a column or pier throws on the ground from the foot of its pedestal,
    pointing away from the sun (which shines out through the opening)."""
    dx = (cx - SX) / (base - SY) * reach        # continue the line from the sun through the base
    return (f'<path d="M{f(cx - w)} {base} L{f(cx + w)} {base} L{f(cx + w * 1.6 + dx)} {base + reach} '
            f'L{f(cx - w * 1.6 + dx)} {base + reach} Z" fill="url(#lx-g-floorsh)" filter="url(#lx-f-soft)"/>')


def directional():
    o = [floor_shadow(160, 42), floor_shadow(340, 42), floor_shadow(AX - A_IN - 12, 24, reach=110),
         # the cornice shades the wall just below it
         f'<rect x="-400" y="{ARC_B}" width="{AX - A_OUT + 400}" height="64" fill="url(#lx-g-cornice)"/>',
         # the wall farthest from the opening sinks into shadow
         '<rect x="-400" y="-200" width="520" height="1200" fill="url(#lx-g-edge)" class="lx-edge"/>']
    return "".join(o)


def crack(x, y, ang, length, rng, w=1.7, branch=True):
    """A jagged crack: a dark fissure with a sliver of light along its lower lip."""
    pts, out = [(x, y)], []
    t = 0
    while t < length:
        step = rng.uniform(5, 10)
        ang += rng.uniform(-.55, .55)
        x, y = x + math.cos(ang) * step, y + math.sin(ang) * step
        pts.append((x, y))
        t += step
        if branch and rng.random() < .14 and t < length * .7:
            out.append(crack(x, y, ang + rng.choice((-1, 1)) * rng.uniform(.5, 1.1), length * rng.uniform(.25, .45), rng, w * .7, False))
    d = poly(pts)
    lip = poly([(px + .9, py + 1.1) for px, py in pts])
    return (f'<path d="{lip}" fill="none" class="lx-hl" stroke-width="{f(w * .6)}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" class="lx-crk" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"/>'
            + "".join(out))


def chip(x, y, rng, s=1.0, down=True):
    """A corner knocked off a block edge: a shadowed notch with a lit broken face."""
    a, b, d = rng.uniform(4, 9) * s, rng.uniform(4, 9) * s, rng.uniform(4, 8) * s
    sg = 1 if down else -1
    pts = [(x - a, y), (x - a * .3, y + sg * d * .6), (x + b * .2, y + sg * d), (x + b, y)]
    return (f'<path d="{poly(pts)}Z" class="lx-crk-fill"/>'
            f'<path d="{poly(pts[1:3])}" fill="none" class="lx-hl" stroke-width=".9"/>')


def spall(x, y, rx, ry, rng):
    """A patch where the face of the stone has broken away, showing rougher stone beneath."""
    n = 11
    pts = [(x + math.cos(k * 2 * math.pi / n) * rx * rng.uniform(.7, 1.15),
            y + math.sin(k * 2 * math.pi / n) * ry * rng.uniform(.7, 1.15)) for k in range(n)]
    inner = [(x + (px - x) * .6 + 2, y + (py - y) * .6 + 2) for px, py in pts]
    return (f'<path d="{poly(pts)}Z" class="lx-rc"/>'
            f'<path d="{poly(inner)}Z" class="lx-sh" opacity=".55"/>'
            f'<path d="{poly(pts[1:6])}" fill="none" class="lx-hl" stroke-width="1"/>'
            f'<path d="{poly(pts[5:] + pts[:2])}" fill="none" class="lx-crk" stroke-width="1.2"/>')


def wear(seed):
    """Age on one half, in left-half coordinates. Returns (on the walls, on the arch and cornice)."""
    rng = random.Random(seed)
    lo, hi = [], []
    # cracks running down the wall from the architrave and up from the steps
    for x0, y0, ang, L in ((rng.uniform(20, 110), ARC_B + 8, 1.75, 150), (rng.uniform(200, 290), STEP - 2, -1.45, 90),
                           (rng.uniform(380, 418), AY + 20, 1.6, 110), (rng.uniform(-60, 0), ARC_B + 200, 1.3, 120),
                           (rng.uniform(-300, -140), ARC_B + 8, 1.6, 170), (rng.uniform(-340, -200), STEP - 2, -1.7, 120),
                           (rng.uniform(60, 110), STEP - 2, -1.35, 70), (rng.uniform(-150, -60), ARC_B + 330, 1.9, 90)):
        lo.append(crack(x0, y0, ang + rng.uniform(-.2, .2), L * rng.uniform(.8, 1.2), rng))
    # spalled patches on the outer wall and the pier
    for x0, y0, r in ((rng.uniform(120, 150), rng.uniform(ARC_B + 120, 640), 16), (rng.uniform(385, 415), rng.uniform(600, 780), 12),
                      (rng.uniform(-40, 10), rng.uniform(560, 760), 20), (rng.uniform(-260, -160), rng.uniform(ARC_B + 60, 600), 24),
                      (rng.uniform(-360, -280), rng.uniform(640, 800), 18), (rng.uniform(230, 270), rng.uniform(ARC_B + 50, 560), 11)):
        lo.append(spall(x0, y0, r * 1.4, r, rng))
    # chipped arrises along the bed joints of the wall
    for i, y in enumerate(range(ARC_B + 40, STEP, 46)):
        for x in range(-400 + (i % 2) * 48, AX - A_IN, 96):
            if rng.random() < .27 and not (130 < x < 190 or 310 < x < 370):
                lo.append(chip(x + rng.choice((-1, 1)) * 2, y, rng, 1.3))
    # a crack across the arch band, from its outer edge in toward the opening
    a = math.radians(rng.uniform(138, 156))
    hi.append(crack(AX + (A_OUT - 2) * math.cos(a), AY - (A_OUT - 2) * math.sin(a), math.pi - a + math.pi / 2 + .5, 44, rng, 1.5, False))
    # a crack in the reveal and the jamb, seen on phones too
    hi.append(crack(AX - A_IN + rng.uniform(6, 14), AY + rng.uniform(40, 120), 1.57, 70, rng, 1.4, False))
    # a crack in the spandrel
    hi.append(crack(AX - A_OUT + rng.uniform(4, 12), AY - rng.uniform(60, 110), -1.1, 60, rng, 1.4))
    # chips along the underside of the architrave and the edge of the top step
    for x in range(-380, int(AX) - 40, 37):
        if rng.random() < .22 and not (120 < x < 200 or 300 < x < 380):
            hi.append(chip(x + rng.uniform(0, 30), ARC_B + 1, rng, .9))
        if rng.random() < .2:
            hi.append(chip(x + rng.uniform(0, 30), STEP + 1, rng, 1.1))
    # hairline cracks running up the column shafts, and a chipped flute
    for cx in (160, 340):
        hi.append(crack(cx + rng.uniform(-14, 14), 796, -1.57 + rng.uniform(-.1, .1), rng.uniform(70, 140), rng, 1.1, False))
        hi.append(chip(cx + rng.uniform(-20, 20), rng.uniform(ARC_B + 120, 700), rng, 1.0, down=False))
    # pieces broken off the cornice
    for cx in (rng.uniform(-300, -150), rng.uniform(-60, 120)):
        hi.append(f'<path d="M{f(cx)} {FRZ - 1} l6 -9 l11 3 l8 -6 l10 12 Z" class="lx-crk-fill"/>'
                  f'<path d="M{f(cx + 6)} {FRZ - 10} l11 3 l8 -6" fill="none" class="lx-hl" stroke-width=".9"/>')
    # a block missing its face low on the pier, and a step with a broken edge
    bx = rng.uniform(388, 404)
    hi.append(f'<path d="M{f(bx)} 780 l14 -4 l6 18 l-4 22 l-16 2 l-3 -20 Z" class="lx-crk-fill" opacity=".75"/>'
              f'<path d="M{f(bx + 14)} 776 l6 18 l-4 22" fill="none" class="lx-hl" stroke-width=".9"/>')
    sx = rng.uniform(200, 300)
    hi.append(f'<path d="M{f(sx)} {STEP} l10 7 l18 -2 l9 6 l14 -11 Z" class="lx-crk-fill"/>')
    return "".join(lo), "".join(hi)


walls, cols = left_half(), left_columns()
USE_M = lambda ref: f'<use href="#{ref}" {MIRROR}/>'
wear_l, wear_r = wear(5), wear(9)
# the stone around the visible opening (inside the reveal); symmetric, so it also clips the mirrored half
WEAR_CLIP = (f'<clipPath id="lx-c-wear" clipPathUnits="userSpaceOnUse"><path clip-rule="evenodd" d="M-400 -200 H1840 V1000 H-400 Z '
             f'M{AX - A_IN + REV} {STEP} V{AY} A{A_IN - REV} {A_IN - REV} 0 0 1 {AX + A_IN - REV} {AY} V{STEP} Z"/></clipPath>')
WC = 'clip-path="url(#lx-c-wear)"'
# everything but the opening of the arch, for light and texture laid over the stone
OPEN = f"M{AX - A_IN} {STEP} V{AY} A{A_IN} {A_IN} 0 0 1 {AX + A_IN} {AY} V{STEP} Z"
STONE = f"M-400 -200 H1840 V1000 H-400 Z {OPEN}"
shading = (f'<path d="{STONE}" fill-rule="evenodd" fill="url(#lx-g-key)"/>'
           f'<path d="{STONE}" fill-rule="evenodd" fill="url(#lx-g-ao)"/>'
           f'<path d="{STONE}" fill-rule="evenodd" fill="url(#lx-p-stone)" class="lx-tex"/>'
           f'<path d="{STONE}" fill-rule="evenodd" fill="url(#lx-p-pits)" class="lx-tex2"/>')
dirs = directional()
arch = (arch_defs + f'<g id="lx-wl">{walls}</g>' + USE_M("lx-wl") + WEAR_CLIP + f'<g {WC}>{wear_l[0]}</g>' + f'<g {MIRROR}><g {WC}>{wear_r[0]}</g></g>' + archivolt()
        + f'<g id="lx-cl">{cols}</g>' + USE_M("lx-cl") + entablature() + steps + f'<g {WC}>{wear_l[1]}</g>' + f'<g {MIRROR}><g {WC}>{wear_r[1]}</g></g>'
        + f'<g id="lx-dl">{dirs}</g>' + USE_M("lx-dl") + shading + paintings())

# Light pouring out through the arch. The sun stands inside the opening, so
# its light leaves through it in a fan: every ray starts at the sun, and the
# fan's outer edges graze the two jambs on the springline, spreading down to
# the bottom corners. A soft cone fills the fan; brighter shafts sway inside it.
def toward(px, py, r):
    a = math.atan2(py - SY, px - SX)
    return SX + math.cos(a) * r, SY + math.sin(a) * r


EL = toward(AX - A_IN + REV, AY, 1500)                    # left and right edges of the fan
ER = toward(AX + A_IN - REV, AY, 1500)
CONE = (f"M{AX - A_IN + REV} {AY} L{f(EL[0])} {f(EL[1])} L{f(ER[0])} {f(ER[1])} L{AX + A_IN - REV} {AY} "
        f"A{A_IN - REV} {A_IN - REV} 0 0 0 {AX - A_IN + REV} {AY} Z")
a_l = math.degrees(math.atan2(AY - SY, AX - A_IN + REV - SX))
a_r = math.degrees(math.atan2(AY - SY, AX + A_IN - REV - SX))
srng = random.Random(9)
shafts = []
for k in range(17):
    ang = math.radians(a_r - 6 + (a_l - a_r + 12) * (k + srng.uniform(-.3, .3)) / 16)
    w = math.radians(srng.uniform(.5, 2.2))
    r0 = 120
    p = [(SX + math.cos(ang - w * .3) * r0, SY + math.sin(ang - w * .3) * r0),
         (SX + math.cos(ang - w) * 1500, SY + math.sin(ang - w) * 1500),
         (SX + math.cos(ang + w) * 1500, SY + math.sin(ang + w) * 1500),
         (SX + math.cos(ang + w * .3) * r0, SY + math.sin(ang + w * .3) * r0)]
    shafts.append(f'<path d="{poly(p)} Z" opacity="{srng.uniform(.35, 1):.2f}"/>')
beams = (f'<defs><radialGradient id="lx-g-beam" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="1000">'
         + stop(0, "--beam", .7) + stop(.3, "--beam", .5) + stop(.6, "--beam", .18) + stop(1, "--beam", 0) +
         f'</radialGradient>'
         f'<radialGradient id="lx-g-cone" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="980">'
         + stop(0, "--beam", .55) + stop(.35, "--beam", .32) + stop(.7, "--beam", .08) + stop(1, "--beam", 0) +
         f'</radialGradient>'
         f'<clipPath id="lx-c-cone"><path d="{CONE}"/></clipPath>'
         f'</defs>'
         + "".join(f'<path d="{CONE}" fill="url(#lx-g-cone)" opacity="{o}" transform="matrix({k} 0 0 1 {f(SX * (1 - k))} 0)"/>'
                   for k, o in ((1.1, .3), (1, .35), (.88, .4)))
         +
         # where the light lands on the steps in front of the opening
         f'<ellipse cx="{AX}" cy="{STEP + 14}" rx="560" ry="34" fill="url(#lx-g-cone)" class="lx-pool"/>')

shafts = f'<g clip-path="url(#lx-c-cone)" fill="url(#lx-g-beam)">' + "".join(shafts) + '</g>'

# ════════════════ LANDSCAPE AND VEGETATION ════════════════
# Leaves are written as plain paths (no transforms), so every renderer draws
# them the same. Classes: lx-lf leaf, lx-lf2 sunlit leaf, lx-lf0 leaf in
# shade, lx-vn vine or stem, lx-lv leaf vein.
IVY = [(0, 0), (-3, -1), (-7, -3), (-8, -7), (-8, -9), (-6, -10), (-4, -10), (-3, -13), (-1, -16), (0, -17),
       (1, -16), (3, -13), (4, -10), (6, -10), (8, -9), (8, -7), (7, -3), (3, -1), (0, 0)]
BLADE = [(0, 0), (-3, -4), (-3, -10), (0, -16), (3, -10), (3, -4), (0, 0)]


def shape(pts, x, y, ang, sc):
    """Place a leaf outline (cubic Béziers in threes) at x, y, turned by ang degrees."""
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    q = [(x + (px * c - py * s_) * sc, y + (px * s_ + py * c) * sc) for px, py in pts]
    d = f"M{f(q[0][0])} {f(q[0][1])}" + "".join(
        f"C{f(q[i][0])} {f(q[i][1])} {f(q[i + 1][0])} {f(q[i + 1][1])} {f(q[i + 2][0])} {f(q[i + 2][1])}"
        for i in range(1, len(q) - 2, 3))
    return d + "Z"


def put(sym, x, y, ang, sc, cls):
    """One leaf: a reference to a shared outline, placed and turned."""
    sc = f"{sc:.2f}".rstrip("0").rstrip(".").lstrip("0") or "0"
    return f'<use href="#{sym}" transform="translate({round(x)} {round(y)}) rotate({round(ang)}) scale({sc})" class="{cls}"/>'


def tone(rng, lit_bias=0.0):
    r = rng.random() + lit_bias
    return "lx-lf2" if r > .72 else "lx-lf0" if r < .22 else "lx-lf"


def strand(x, y, length, rng, lean=0.0, size=1.0, lit=0.0):
    """A strand of ivy hanging from (x, y), drifting as it falls."""
    pts = [(x, y)]
    ang = math.pi / 2 + lean
    for _ in range(int(length / 7)):
        ang += rng.uniform(-.28, .28)
        ang = ang * .86 + (math.pi / 2) * .14
        x += math.cos(ang) * 7
        y += math.sin(ang) * 7
        pts.append((x, y))
    o = [f'<path d="{poly(pts)}" fill="none" class="lx-vn" stroke-width="{f(1.6 * size)}" stroke-linecap="round"/>']
    n = len(pts)
    for i in range(1, n):
        if rng.random() < .25:
            continue
        px, py = pts[i]
        side = 1 if i % 2 else -1
        a = 180 + side * rng.uniform(25, 70) + rng.uniform(-15, 15)
        sc = size * (1.25 - .55 * i / n) * rng.uniform(.75, 1.15)
        o.append(put("lx-ivy", px + side * 2, py, a, sc, tone(rng, lit)))
    return "".join(o)


def creeper(points, rng, size=1.0, lit=0.0, density=1.0):
    """Ivy growing along a line of points (along stone or up a column)."""
    o = [f'<path d="{poly(points)}" fill="none" class="lx-vn" stroke-width="{f(1.8 * size)}" stroke-linecap="round"/>']
    for i in range(1, len(points)):
        if rng.random() > density:
            continue
        px, py = points[i]
        for side in (-1, 1):
            if rng.random() < .35:
                continue
            a = rng.uniform(-60, 60) + side * 50
            o.append(put("lx-ivy", px, py, a, size * rng.uniform(.8, 1.25), tone(rng, lit)))
    return "".join(o)


# Shading laid over every leaf: lit on one half, a fold down the middle, dark edges
LEAF_DEFS = ('<linearGradient id="lx-g-fold" x1="0" y1=".15" x2="1" y2=".85">'
             + stop(0, "--leaf-lo", .5) + stop(.34, "--leaf-hi", .38) + stop(.48, "--leaf-hi", .08)
             + stop(.53, "--leaf-lo", .32) + stop(1, "--leaf-lo", .62) + '</linearGradient>'
             '<linearGradient id="lx-g-stalk" x1="0" y1="0" x2="0" y2="1">'
             + stop(0, "--leaf-hi", .42) + stop(.45, "--leaf-hi", 0) + stop(1, "--leaf-lo", .7) + '</linearGradient>'
             '<radialGradient id="lx-g-pool">' + stop(0, "--leaf-lo", .55) + stop(1, "--leaf-lo", 0) + '</radialGradient>')
IVY_VEIN = "M0 -1L0 -15M0 -5L-5 -8M0 -5L5 -8M0 -10L-3 -12M0 -10L3 -12"


def acanthus(x, y, h, rng, lit=0.0):
    """A clump of long, curling leaves growing from the ground."""
    o = []
    n = rng.randint(7, 10)
    for k in range(n):
        t = k / (n - 1) - .5
        a = math.radians(-90 + t * 150 + rng.uniform(-8, 8))
        L = h * (1 - abs(t) * .7) * rng.uniform(.8, 1.1)
        tip = (x + math.cos(a) * L, y + math.sin(a) * L + abs(t) * L * .5)
        mid = (x + math.cos(a) * L * .55, y + math.sin(a) * L * .55 - L * .12)
        w = 4.5 + L * .08
        nx_, ny_ = -math.sin(a), math.cos(a)
        d = (f"M{f(x - nx_ * 2)} {f(y)} Q{f(mid[0] - nx_ * w)} {f(mid[1] - ny_ * w)} {f(tip[0])} {f(tip[1])} "
             f"Q{f(mid[0] + nx_ * w)} {f(mid[1] + ny_ * w)} {f(x + nx_ * 2)} {f(y)} Z")
        cls = "lx-lf0" if abs(t) > .38 else tone(rng, lit)
        o.append(f'<path d="{d}" class="{cls}"/><path d="{d}" fill="url(#lx-g-stalk)"/>'
                 f'<path d="M{f(x)} {f(y)} Q{f(mid[0])} {f(mid[1])} {f(tip[0])} {f(tip[1])}" fill="none" class="lx-lv" stroke-width=".8"/>')
    # a soft pool of shade where the clump meets the ground
    return (f'<ellipse cx="{f(x)}" cy="{f(y + 2)}" rx="{f(h * .9)}" ry="{f(h * .16)}" fill="url(#lx-g-pool)"/>'
            + "".join(o))


def tuft(x, y, rng, h=16):
    blades = []
    for _ in range(rng.randint(4, 7)):
        a = math.radians(-90 + rng.uniform(-38, 38))
        L = h * rng.uniform(.5, 1.1)
        tx, ty = x + math.cos(a) * L, y + math.sin(a) * L
        bx = x + rng.uniform(-3, 3)
        blades.append(f"M{f(bx - 1.4)} {y} Q{f((bx + tx) / 2)} {f((y + ty) / 2 - 2)} {f(tx)} {f(ty)} "
                      f"Q{f((bx + tx) / 2 + 1)} {f((y + ty) / 2)} {f(bx + 1.4)} {y}Z")
    d = "".join(blades)
    return (f'<path d="{d}" class="{"lx-lf0" if rng.random() < .5 else "lx-lf"}"/>'
            f'<path d="{d}" fill="url(#lx-g-stalk)"/>')


def fern(x, y, rng, n=7, L=46, droop=1):
    """A trailing spray spilling over the lip of an urn."""
    o = []
    for k in range(n):
        a0 = math.radians(-100 + k * (200 / (n - 1)) + rng.uniform(-10, 10))
        pts = []
        for j in range(9):
            t = j / 8
            a = a0 + droop * t * (1.2 if math.cos(a0) > 0 else -1.2)
            pts.append((x + math.cos(a) * L * t * 1.1, y + math.sin(a) * L * t + t * t * L * .5))
        o.append(f'<path d="{poly(pts)}" fill="none" class="lx-vn" stroke-width="1.1"/>')
        for j in range(2, 9):
            px, py = pts[j]
            sc = .55 * (1 - j / 12)
            for side in (-1, 1):
                o.append(put("lx-blade", px, py, math.degrees(a0) + 90 + side * 60, sc, tone(rng)))
    return "".join(o)


def sway(body, x, y, d):
    """Wrap a hanging plant so it can swing gently from where it hangs."""
    return body


def greenery(seed):
    """Plants for the left half (the right half is a mirrored copy grown from another seed)."""
    rng = random.Random(seed)
    o = []
    # ivy along the top of the archivolt, from the corner of the spandrel toward the crown
    arc = [(AX + (A_OUT + 3) * math.cos(math.radians(a)), AY - (A_OUT + 3) * math.sin(math.radians(a)))
           for a in [168 - k * 2.6 + rng.uniform(-.6, .6) for k in range(22)]]
    o.append(creeper(arc, rng, size=1.05, lit=.15))
    for a, L in ((160, 120), (148, 70), (136, 95)):
        x, y = AX + (A_OUT + 3) * math.cos(math.radians(a)), AY - (A_OUT + 3) * math.sin(math.radians(a))
        o.append(sway(strand(x, y, L, rng, lean=.12, size=.9, lit=.1), x, y, rng.uniform(0, 7)))
    # strands hanging inside the opening, from the soffit of the arch (seen on phones too)
    for a, L in ((112, 118), (122, 74), (101, 54)):
        x, y = AX + (A_IN - REV) * math.cos(math.radians(a)), AY - (A_IN - REV) * math.sin(math.radians(a))
        o.append(sway(strand(x, y, L, rng, size=.8, lit=.3), x, y, rng.uniform(0, 7)))
    # curtains of ivy from the architrave over the outer bays
    for x, L in ((16, 250), (52, 150), (92, 330), (128, 110), (218, 90), (282, 170)):
        y = ARC_B + 4
        o.append(f'<path d="M{x - 18} {y} q18 10 36 0" fill="none" class="lx-vn" stroke-width="2"/>')
        o.append(sway(strand(x, y, L, rng, lean=rng.uniform(-.2, .2), size=1.05), x, y, rng.uniform(0, 7)))
    # ivy climbing the outer column
    cx, r = 160, 28
    pts = [(cx + (r - 2) * math.sin(t * 1.7 + .6), 800 - t * 26) for t in [k * .5 for k in range(26)]]
    o.append(creeper(pts, rng, size=.95, density=.85))
    # plants at the foot of the wall
    o.append(acanthus(250, STEP + 1, 64, rng, lit=.1))
    o.append(acanthus(40, STEP + 1, 58, rng))
    o.append(acanthus(AX - A_IN - 6, STEP + 1, 50, rng, lit=.2))
    # a fern spilling from the urn in the niche
    o.append(fern(250, 720 - 30 - 104, rng))
    return "".join(o)


grass_all = [(x, tuft(x, STEP + 2, R, R.uniform(10, 20))) for x in range(-60, 1500, 23) if R.random() < .7]
grass_l = "".join(t for x, t in grass_all if x < SX)
grass_r = "".join(t for x, t in grass_all if x >= SX)
veg = (f'<defs>{LEAF_DEFS}'
       f'<g id="lx-ivy"><path d="{shape(IVY, 0, 0, 0, 1)}"/><path d="{shape(IVY, 0, 0, 0, 1)}" fill="url(#lx-g-fold)"/>'
       f'<path d="{IVY_VEIN}" fill="none" class="lx-lvn"/></g>'
       f'<g id="lx-blade"><path d="{shape(BLADE, 0, 0, 0, 1)}"/><path d="{shape(BLADE, 0, 0, 0, 1)}" fill="url(#lx-g-fold)"/>'
       f'<path d="M0 -1L0 -14" fill="none" class="lx-lvn"/></g>'
       '<filter id="lx-f-vl" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="-6" dy="8" stdDeviation="3" class="lx-fl-veg"/></filter>'
       '<filter id="lx-f-vr" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="6" dy="8" stdDeviation="3" class="lx-fl-veg"/></filter>'
       '</defs>'
       f'<g filter="url(#lx-f-vl)">{greenery(11)}{grass_l}</g>'
       f'<g filter="url(#lx-f-vr)"><g {MIRROR}>{greenery(29)}</g>{grass_r}</g>')

# The land beyond the arch: two ridges, cypresses, an umbrella pine and a small temple
lrng = random.Random(5)


def ridge(y0, amp, seed, cls):
    rr = random.Random(seed)
    pts = [(x, y0 - amp * (math.sin(x / 90 + seed) * .6 + math.sin(x / 37 + seed * 2) * .25) - rr.uniform(0, 3))
           for x in range(360, 1100, 20)]
    d = f"M360 960 {poly(pts)[1:]} L1100 960 Z"
    return f'<path d="{d}" class="{cls}"/><path d="{d}" fill="url(#lx-g-ridge)"/>'


def cypress(x, base, h, w):
    side = 1 if x < SX else -1          # the half that faces the sun
    lit = "lx-g-tree-r" if side > 0 else "lx-g-tree-l"
    body = (f'M{f(x)} {f(base - h)} C{f(x + w * .45)} {f(base - h * .7)} {f(x + w * .6)} {f(base - h * .25)} {f(x + w * .2)} {f(base)} '
            f'L{f(x - w * .2)} {f(base)} C{f(x - w * .6)} {f(base - h * .25)} {f(x - w * .45)} {f(base - h * .7)} {f(x)} {f(base - h)} Z')

    def edge(u, inset):                 # a point just inside the lit edge, u = 0 at the foot, 1 at the tip
        bulge = math.sin(math.pi * min(1, u * 1.35)) * .42 + .18 * (1 - u)
        return x + side * w * max(.04, bulge - inset), base - h * u
    # short, flame-like brush strokes along the lit edge, as a painter would lay them
    strokes = []
    for u0, u1, ins in ((.1, .3, .1), (.27, .5, .08), (.47, .7, .1), (.66, .88, .12)):
        pts = [edge(u0 + (u1 - u0) * k / 4, ins + .06 * math.sin(math.pi * k / 4)) for k in range(5)]
        strokes.append(f'<path d="{poly(pts)}" fill="none" class="lx-tree-lit" stroke-width="{f(w * .11)}" '
                       f'stroke-linecap="round" opacity=".7"/>')
    return (f'<path d="{body}" class="lx-tree"/><path d="{body}" fill="url(#{lit})"/>' + "".join(strokes)
            + f'<ellipse cx="{f(x - side * w * .5)}" cy="{f(base + 1)}" rx="{f(w * 1.1)}" ry="2.5" fill="url(#lx-g-pool2)"/>')


def pine(x, base, h):
    """An umbrella pine: a flat, lumpy crown on a leaning trunk."""
    top, half = base - h, 40
    rr = random.Random(int(x))
    # crown outline: a scalloped top edge, a flatter underside
    up = [(x - half + 2 * half * k / 10, top - 5 * math.sin(math.pi * k / 10) - rr.uniform(0, 3.5)) for k in range(11)]
    d = f"M{f(x - half)} {f(top + 6)}"
    for (x0, y0), (x1, y1) in zip(up, up[1:]):
        d += f" Q{f((x0 + x1) / 2)} {f(min(y0, y1) - 4.5)} {f(x1)} {f(y1)}"
    d += f" Q{f(x + half + 2)} {f(top + 9)} {f(x + half - 6)} {f(top + 11)} Q{f(x)} {f(top + 16)} {f(x - half + 6)} {f(top + 11)} Q{f(x - half - 2)} {f(top + 9)} {f(x - half)} {f(top + 6)}Z"
    # light catches the top of each lump: short arcs, not dots
    lit = "".join(f'<path d="M{f(x0 + 1)} {f(y0 - 1)} Q{f((x0 + x1) / 2)} {f(min(y0, y1) - 4)} {f(x1 - 1)} {f(y1 - 1)}" '
                  f'fill="none" class="lx-tree-lit" stroke-width="2.2" stroke-linecap="round" opacity=".75"/>'
                  for (x0, y0), (x1, y1) in zip(up[2:9], up[3:10]))
    return (f'<path d="M{f(x)} {base} Q{f(x - 4)} {f(base - h * .5)} {f(x + 2)} {f(top + 8)}" fill="none" class="lx-tree-ln" stroke-width="3"/>'
            f'<path d="{d}" class="lx-tree"/><path d="{d}" fill="url(#lx-g-crown)"/>' + lit)


def temple(x, base, s=1.0, foot=None):
    foot = base + 8 * s if foot is None else foot
    steps = "".join(f'<rect x="{f(x - (31 + 3 * k) * s)}" y="{f(base + k * 3 * s)}" width="{f((62 + 6 * k) * s)}" '
                    f'height="{f(foot - base - k * 3 * s)}" class="lx-temple"/>'
                    f'<rect x="{f(x - (31 + 3 * k) * s)}" y="{f(base + k * 3 * s + 2.2 * s)}" width="{f((62 + 6 * k) * s)}" '
                    f'height="{f(.8 * s)}" class="lx-temple-sh"/>' for k in range(3))
    o = [f'<path d="M{f(x - 30 * s)} {f(base - 26 * s)} L{f(x)} {f(base - 38 * s)} L{f(x + 30 * s)} {f(base - 26 * s)} Z" class="lx-temple"/>',
         f'<rect x="{f(x - 30 * s)}" y="{f(base - 26 * s)}" width="{f(60 * s)}" height="{f(3 * s)}" class="lx-temple"/>',
         f'<rect x="{f(x - 31 * s)}" y="{f(base - 3 * s)}" width="{f(62 * s)}" height="{f(3 * s)}" class="lx-temple"/>']
    for k in range(6):
        o.append(f'<rect x="{f(x - 26 * s + k * 10 * s)}" y="{f(base - 23 * s)}" width="{f(3 * s)}" height="{f(20 * s)}" class="lx-temple"/>'
                 f'<rect x="{f(x - 26 * s + k * 10 * s + 1.8 * s)}" y="{f(base - 23 * s)}" width="{f(1.2 * s)}" height="{f(20 * s)}" class="lx-temple-sh"/>')
    # the shaded underside of the roof and the cella behind the columns
    o.append(f'<rect x="{f(x - 30 * s)}" y="{f(base - 23 * s)}" width="{f(60 * s)}" height="{f(2 * s)}" class="lx-temple-sh"/>')
    o.insert(0, f'<rect x="{f(x - 24 * s)}" y="{f(base - 23 * s)}" width="{f(48 * s)}" height="{f(20 * s)}" class="lx-temple-sh" opacity=".6"/>')
    return "".join(o) + steps


LAND_DEFS = ('<defs><linearGradient id="lx-g-ridge" x1="0" y1="0" x2="0" y2="1">'
             + stop(0, "--leaf-hi", .32) + stop(.12, "--leaf-hi", .06) + stop(.5, "--leaf-lo", .12) + stop(1, "--leaf-lo", .6)
             + '</linearGradient>'
             '<linearGradient id="lx-g-haze" x1="0" y1="0" x2="0" y2="1">'
             + stop(0, "--haze", 0) + stop(.55, "--haze", .55) + stop(1, "--haze", 0) + '</linearGradient>'
             '<linearGradient id="lx-g-tree-r" x1="0" y1="0" x2="1" y2="0">'
             + stop(0, "--leaf-lo", .45) + stop(.5, "--leaf-lo", .05) + stop(.62, "--leaf-hi", .22) + stop(1, "--leaf-hi", .5)
             + '</linearGradient>'
             '<linearGradient id="lx-g-tree-l" x1="1" y1="0" x2="0" y2="0">'
             + stop(0, "--leaf-lo", .45) + stop(.5, "--leaf-lo", .05) + stop(.62, "--leaf-hi", .22) + stop(1, "--leaf-hi", .5)
             + '</linearGradient>'
             '<linearGradient id="lx-g-crown" x1="0" y1="0" x2="0" y2="1">'
             + stop(0, "--leaf-hi", .32) + stop(.4, "--leaf-hi", .04) + stop(1, "--leaf-lo", .6) + '</linearGradient>'
             '<radialGradient id="lx-g-pool2">' + stop(0, "--leaf-lo", .55) + stop(1, "--leaf-lo", 0) + '</radialGradient>'
             '</defs>')
def ridge_y(x, y0, amp, seed):
    rr = random.Random(seed)
    pts = [(xx, y0 - amp * (math.sin(xx / 90 + seed) * .6 + math.sin(xx / 37 + seed * 2) * .25) - rr.uniform(0, 3))
           for xx in range(360, 1100, 20)]
    return pts


def barrel(cx, gy, L=30, H=20):
    """Diogenes' barrel, empty, lying on its side with its open end toward the left."""
    T, B = gy - H, gy - 1
    M, x0, x1 = (T + B) / 2, cx - L / 2, cx + L / 2
    body = (f"M{f(x0)} {f(T + 1.5)} Q{f(cx)} {f(T - 2.5)} {f(x1)} {f(T + 1.5)} "
            f"Q{f(x1 + 3)} {f(M)} {f(x1)} {f(B - 1.5)} Q{f(cx)} {f(B + 2.5)} {f(x0)} {f(B - 1.5)} Z")
    hoops = "".join(f'<path d="M{f(x)} {f(T - .4)} Q{f(x + 2.6)} {f(M)} {f(x)} {f(B + .4)}" class="lx-barrel-hp" stroke-width="1.6"/>'
                    for x in (cx - L * .22, cx + L * .26))
    staves = "".join(f'<path d="M{f(x0 + 4)} {f(y)} Q{f(cx)} {f(y + (y - M) * .25)} {f(x1)} {f(y)}" class="lx-barrel-hp" stroke-width=".55" opacity=".6"/>'
                     for y in (M - H * .22, M + H * .22))
    return (f'<ellipse cx="{f(cx + 3)}" cy="{f(gy)}" rx="{f(L * .62)}" ry="2.6" fill="url(#lx-g-pool2)"/>'
            f'<path d="{body}" class="lx-barrel"/>'
            f'<path d="M{f(x0)} {f(M)} H{f(x1 + 2)} V{f(B + 2)} H{f(x0)} Z" class="lx-barrel-dk" clip-path="url(#lx-c-barrel)"/>'
            f'<clipPath id="lx-c-barrel"><path d="{body}"/></clipPath>'
            + staves + hoops +
            f'<path d="M{f(x0 + 3)} {f(T + .4)} Q{f(cx)} {f(T - 2.2)} {f(x1 - 2)} {f(T + .8)}" class="lx-barrel-lt" stroke-width="1.4" stroke-linecap="round"/>'
            # the open end: a rim of staves around the dark hollow inside
            f'<ellipse cx="{f(x0)}" cy="{f(M)}" rx="{f(H * .24)}" ry="{f(H / 2 - .5)}" class="lx-barrel"/>'
            f'<ellipse cx="{f(x0 - .4)}" cy="{f(M)}" rx="{f(H * .17)}" ry="{f(H / 2 - 2.4)}" class="lx-barrel-in"/>'
            f'<ellipse cx="{f(x0)}" cy="{f(M)}" rx="{f(H * .24)}" ry="{f(H / 2 - .5)}" class="lx-barrel-hp" stroke-width="1.3"/>')


_near = [y for xx, y in ridge_y(0, 842, 16, 5) if 800 <= xx <= 860]   # the flattest stretch of the near hill
LIFT = 28                               # how far the hills rise from where they sat
# The temple stands on the near hill, its steps set into the ground and a shadow at its foot,
# so it no longer floats in the haze over the far ridge
land = ('<g transform="translate(0 -%d)">' % LIFT + LAND_DEFS + ridge(812, 22, 2, "lx-hill-far")
        + '<rect x="360" y="780" width="740" height="70" fill="url(#lx-g-haze)"/>'
        + ridge(842, 16, 5, "lx-hill-near")
        + '<ellipse cx="836" cy="%s" rx="48" ry="3.5" fill="url(#lx-g-pool2)"/>' % f(max(_near) + 2)
        # the temple is cut along the ground line, so its bottom step sinks into the hill
        + '<clipPath id="lx-c-ground"><path d="M820 600 ' + poly([(x, y + 1) for x, y in ridge_y(0, 842, 16, 5) if 760 <= x <= 900]).replace('M', 'L', 1) + ' L900 600 Z"/></clipPath>'
        + '<g clip-path="url(#lx-c-ground)">' + temple(830, min(_near) - 1, 1.0, foot=max(_near) + 8) + '</g>'
        + barrel(700, 842)
        + "".join(cypress(x, b, h, w) for x, b, h, w in
                  ((452, 846, 96, 17), (474, 848, 70, 13), (512, 850, 118, 19), (936, 846, 108, 18),
                   (962, 849, 78, 14), (990, 846, 124, 20)))
        + pine(590, 846, 62) + pine(755, 849, 50) + '</g>')

# ════════════════ ASSEMBLE ════════════════
html = ['<div id="lx-scene" data-version="@SCENE_VERSION@" aria-hidden="true" style="display:none">\n',
        layer("lx-base", sky),
        layer("lx-stars lx-stars-a", stars_a),
        layer("lx-stars lx-stars-b", stars_b),
        layer("lx-warm", warm),
        layer("lx-rays", rays),
        layer("lx-core", core),
        layer("lx-rings", sun_rings),
        layer("lx-swirl", swirl),
        f'  <div class="lx-strip lx-bank"><svg viewBox="0 0 2880 900" preserveAspectRatio="none" aria-hidden="true">{bank}</svg></div>\n',
        layer("lx-land", land),
        layer("lx-arch", arch + veg),
        layer("lx-beams", beams),
        layer("lx-shafts", shafts),
        '  <div class="lx-l lx-glow"></div>\n',
        '  <div class="lx-l lx-side"></div>\n',
        '  <div class="lx-grain"></div>\n',
        '  <div class="lx-l lx-vignette"></div>\n',
        '</div>\n']

script = """<script>
(function () {
  /* One living background. The scene arrives as inert text (the script
     block above), so a card that finds a live scene of the same version
     costs nothing: Anki desktop swaps only the card on each flip, and the
     background keeps running. Otherwise the scene is built once and moved
     out to <body>. Clients that reload the page (AnkiDroid) offset every
     animation by the wall clock, so the scene resumes where it was. It is
     hidden unless this theme's stylesheet is present, so another note type
     never shows it. */
  var src = document.currentScript && document.currentScript.previousElementSibling;
  if (!src || src.id !== 'lx-scene-src') return;
  var text = src.textContent, live = document.querySelector('#lx-scene.lx-live');
  var m = /data-version="([^"]*)"/.exec(text.slice(0, 200));
  src.textContent = '';   // emptied, not removed: Anki walks a live list of scripts, and a removed one made it skip the next
  if (live) {
    if (m && live.getAttribute('data-version') === m[1]) return;
    live.parentNode.removeChild(live);
  }
  var box = document.createElement('div');
  box.innerHTML = text;
  var fresh = box.firstElementChild;
  if (!fresh) return;
  fresh.style.setProperty('--lx-clock', -((Date.now() / 1000) % 86400).toFixed(2) + 's');
  fresh.classList.add('lx-live');
  document.body.insertBefore(fresh, document.body.firstChild);
}());
</script>
"""
if __name__ == "__main__":
    body = "".join(html)
    assert "</script" not in body.lower() and "<!--" not in body
    OUT.write_text('<!-- ░░ LUMEN ░░ animated background, generated by tools/gen_fresco.py -->\n'
                   '<script type="text/x-lumen-scene" id="lx-scene-src">' + body + '</script>\n' + script, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")
