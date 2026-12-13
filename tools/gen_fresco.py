"""Generate src/redesign/scene.html — the animated "Lumen" background.

    python3 tools/gen_fresco.py && python3 tools/build_redesign.py

A painted sky seen through a triumphal arch in the classical style: fluted
Corinthian columns on pedestals, an entablature with a Greek key frieze and
a tablet reading SAPERE AVDE ("dare to know"), a voussoir archivolt with a
keystone, and side bays with a niche and urn, a laurel relief and a
garland panel. Through the arch: a sun vortex of brush rings and spiral
streaks, swirling clouds, a drifting cloud bank, stars at night, beams of
light and a few falling feathers.

Strict palette: every colour is one of seven CSS variables (midnight,
navy, lapis, ochre, parchment, sepia, vermilion) at some opacity, given
roles per mode in styling.css. The left side is drawn once and mirrored.

Every layer shares one viewBox (1440 x 900, anchored to the bottom
centre), so the layers line up on any screen. Only transform and opacity
are animated.
"""
import math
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

stars = "".join(
    f'<circle class="lx-star" cx="{f(R.uniform(380, 1060))}" cy="{f(R.uniform(150, 760))}" r="{f(R.uniform(.7, 1.7))}" '
    f'style="--d:{f(R.uniform(0, 6))}s;--t:{f(R.uniform(3, 7))}s"/>' for _ in range(46))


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
rings_a = rings([44, 66, 92, 122, 156, 194, 236], 3)
rings_b = rings([55, 80, 108, 140, 176, 216, 260, 306], 8)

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
def cloud(cx, cy, size, rng, lx=None, ly=None):
    if lx is None:
        dx, dy = SX - cx, SY - cy
        n = math.hypot(dx, dy) or 1
        lx, ly = dx / n, dy / n
    puffs = []
    for _ in range(rng.randint(7, 11)):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0, size * .55)
        puffs.append((cx + math.cos(a) * d * 1.5, cy + math.sin(a) * d * .7, size * rng.uniform(.32, .58)))
    shade = "".join(f'<circle cx="{f(x - lx * s * .24)}" cy="{f(y - ly * s * .24)}" r="{f(s)}"/>' for x, y, s in puffs)
    body = "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s * .92)}"/>' for x, y, s in puffs)
    lit = "".join(f'<circle cx="{f(x + lx * s * .2)}" cy="{f(y + ly * s * .2)}" r="{f(s * .74)}"/>'
                  for x, y, s in puffs)
    rim = "".join(f'<circle cx="{f(x + lx * s * .4)}" cy="{f(y + ly * s * .4)}" r="{f(s * .56)}"/>'
                  for x, y, s in puffs)
    return (f'<g class="lx-c-shade">{shade}</g><g class="lx-c-body">{body}</g>'
            f'<g class="lx-c-lit">{lit}</g><g class="lx-c-rim">{rim}</g>')


crng = random.Random(41)
streaks = []
for arm in range(7):
    a0 = arm * 2 * math.pi / 7 + crng.uniform(-.2, .2)
    pts = []
    for k in range(40):
        t = k / 39
        a = a0 + t * 2.4
        rad = 500 - t * 390
        pts.append((SX + math.cos(a) * rad * 1.2, SY + math.sin(a) * rad * .8))
    streaks.append(f'<path d="{poly(pts)}" fill="none" class="lx-r-lit" stroke-width="{f(crng.uniform(1.4, 3.2))}" '
                   f'stroke-linecap="round" stroke-dasharray="{f(crng.uniform(60, 140))} {f(crng.uniform(14, 40))}" '
                   f'opacity="{f(crng.uniform(.16, .3))}"/>')
swirl = []
for i in range(46):
    t = i / 46
    ang = t * 2 * math.pi * 1.6 + crng.uniform(-.15, .15)
    rad = 190 + t * 320 + crng.uniform(-25, 25)
    cx, cy = SX + math.cos(ang) * rad * 1.2, SY + math.sin(ang) * rad * .8
    swirl.append(cloud(cx, cy, crng.uniform(30, 62) * (0.75 + t * .6), crng))
swirl = "".join(streaks) + "".join(swirl)

# Cloud bank at the foot of the sky, periodic over 1440 so the strip loops seamlessly
brng = random.Random(77)
spec, x = [], 0
while x < 1440:
    size = brng.uniform(80, 140)
    spec.append((x, brng.uniform(760, 820), size, brng.randint(0, 10 ** 6)))
    x += size * 1.3
bank = []
for off in (-1440, 0, 1440, 2880):
    for x, y, size, seed in spec:
        if -size * 1.6 < x + off < 2880 + size * 1.6:
            bank.append(cloud(x + off, y, size, random.Random(seed), .25, -.97))
bank = '<rect x="-1440" y="830" width="5760" height="120" class="lx-c-body"/>' + "".join(bank)


# ════════════════ ARCHITECTURE ════════════════
# Classes (colours in styling.css): lx-st stone, lx-sh shadow, lx-lt light,
# lx-rc recess, lx-ln fine line, lx-gd gilded line, lx-gf gilded fill.
def column(cx, r=28, top=ARC_B, base=800):
    """A fluted Corinthian column on a pedestal, lit from the centre of the arch."""
    cap_h = 58
    s0, s1 = top + cap_h, base
    o = []
    # pedestal (with a sunk panel) and attic base
    o.append(f'<rect x="{f(cx - r - 14)}" y="{base + 26}" width="{2 * r + 28}" height="{STEP - base - 26}" class="lx-st"/>')
    o.append(f'<rect x="{f(cx - r - 6)}" y="{base + 36}" width="{2 * r + 12}" height="{STEP - base - 46}" class="lx-rc" rx="1"/>')
    o.append(f'<rect x="{f(cx - r - 18)}" y="{base + 22}" width="{2 * r + 36}" height="7" class="lx-st"/>'
             f'<path d="M{f(cx - r - 18)} {base + 22}h{2 * r + 36}" class="lx-gd" stroke-width="1"/>')
    o.append(f'<rect x="{f(cx - r - 9)}" y="{base + 12}" width="{2 * r + 18}" height="11" rx="5" class="lx-st"/>'
             f'<rect x="{f(cx - r - 5)}" y="{base + 2}" width="{2 * r + 10}" height="11" rx="5" class="lx-st"/>'
             f'<path d="M{f(cx - r - 9)} {base + 17}h{2 * r + 18}M{f(cx - r - 5)} {base + 7}h{2 * r + 10}" class="lx-ln" stroke-width=".8"/>')
    # shaft with entasis, shading and flutes
    sh = (f"M{f(cx - r)} {s1} C{f(cx - r - 2)} {f((s0 + s1) / 2)} {f(cx - r + 3)} {s0 + 20} {f(cx - r + 3)} {s0} "
          f"L{f(cx + r - 3)} {s0} C{f(cx + r - 3)} {s0 + 20} {f(cx + r + 2)} {f((s0 + s1) / 2)} {f(cx + r)} {s1} Z")
    o.append(f'<path d="{sh}" class="lx-st"/><path d="{sh}" fill="url(#lx-g-col)"/>')
    for k in range(1, 8):
        fx = cx - r + 3 + k * (2 * r - 6) / 8
        o.append(f'<path d="M{f(fx)} {s0 + 6}V{s1 - 6}" class="lx-ln" stroke-width="1.1" stroke-linecap="round"/>')
    # capital: necking, bell with two rows of acanthus, volutes, abacus
    ny = s0
    o.append(f'<rect x="{f(cx - r + 1)}" y="{ny - 5}" width="{2 * r - 2}" height="6" class="lx-st"/>'
             f'<path d="M{f(cx - r + 1)} {ny - 5}h{2 * r - 2}" class="lx-gd" stroke-width="1"/>')
    bell = f"M{f(cx - r + 2)} {ny - 5} L{f(cx - r - 10)} {top + 14} L{f(cx + r + 10)} {top + 14} L{f(cx + r - 2)} {ny - 5} Z"
    o.append(f'<path d="{bell}" class="lx-st"/><path d="{bell}" fill="url(#lx-g-col)"/>')
    for row, (yb, h, n) in enumerate(((ny - 5, 22, 5), (ny - 20, 22, 4))):
        w = (2 * r + 6 + row * 10) / n
        x0 = cx - (2 * r + 6 + row * 10) / 2
        for k in range(n):
            lx_ = x0 + k * w
            leaf = (f"M{f(lx_ + 1)} {f(yb)} C{f(lx_ - 2)} {f(yb - h * .6)} {f(lx_ + w * .25)} {f(yb - h)} {f(lx_ + w / 2)} {f(yb - h - 4)} "
                    f"C{f(lx_ + w * .75)} {f(yb - h)} {f(lx_ + w + 2)} {f(yb - h * .6)} {f(lx_ + w - 1)} {f(yb)} Z")
            o.append(f'<path d="{leaf}" class="lx-st"/><path d="{leaf}" fill="none" class="lx-gd" stroke-width=".9"/>'
                     f'<path d="M{f(lx_ + w / 2)} {f(yb - 2)}V{f(yb - h)}" class="lx-ln" stroke-width=".7"/>')
    for side in (-1, 1):
        vx, vy = cx + side * (r + 9), top + 20
        o.append(f'<circle cx="{f(vx)}" cy="{vy}" r="7" class="lx-st"/>'
                 f'<path d="M{f(vx)} {vy - 7} A7 7 0 1 {1 if side > 0 else 0} {f(vx + side * 2)} {vy + 7} '
                 f'A4.5 4.5 0 1 {1 if side > 0 else 0} {f(vx)} {vy - 2} A2 2 0 1 {1 if side > 0 else 0} {f(vx + side * 1.5)} {vy + 1.5}" '
                 f'fill="none" class="lx-gd" stroke-width="1.1"/>')
    ab = f"M{f(cx - r - 18)} {top + 12} Q{cx} {top + 4} {f(cx + r + 18)} {top + 12} L{f(cx + r + 20)} {top} L{f(cx - r - 20)} {top} Z"
    o.append(f'<path d="{ab}" class="lx-st"/><path d="{ab}" fill="none" class="lx-gd" stroke-width="1"/>'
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
    for y in range(ARC_B + 40, STEP, 46):
        o.append(f'<path d="M-400 {y}H{AX - A_IN}" class="lx-ln" stroke-width=".8" opacity=".55"/>')
    # far bay (x < 132): tall panel with a garland swag
    o.append(f'<rect x="-6" y="{ARC_B + 36}" width="110" height="560" class="lx-rc"/>'
             f'<rect x="-6" y="{ARC_B + 36}" width="110" height="560" fill="none" class="lx-gd" stroke-width="1.1"/>'
             f'<rect x="4" y="{ARC_B + 46}" width="90" height="540" fill="none" class="lx-ln" stroke-width=".8"/>')
    o.append(garland(10, 90, ARC_B + 80, 46))
    o.append(wreath(49, ARC_B + 300, 26))
    o.append(garland(10, 90, ARC_B + 470, 40))
    # middle bay (x 188..312): relief panel above a niche with an urn
    bx0, bx1 = 192, 308
    o.append(f'<rect x="{bx0}" y="{ARC_B + 60}" width="{bx1 - bx0}" height="130" class="lx-rc"/>'
             f'<rect x="{bx0}" y="{ARC_B + 60}" width="{bx1 - bx0}" height="130" fill="none" class="lx-gd" stroke-width="1.1"/>')
    o.append(wreath((bx0 + bx1) / 2, ARC_B + 120, 34))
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
    o.append(f'<rect x="{AX - A_OUT - 4}" y="{AY - 10}" width="{A_OUT - A_IN + 12}" height="16" class="lx-st"/>'
             f'<path d="M{AX - A_OUT - 4} {AY - 10}h{A_OUT - A_IN + 12}M{AX - A_OUT - 4} {AY + 6}h{A_OUT - A_IN + 12}" class="lx-gd" stroke-width="1"/>'
             f'<rect x="{AX - A_IN}" y="{AY + 6}" width="7" height="{STEP - AY - 6}" class="lx-sh"/>')
    return "".join(o)


def left_columns():
    return column(160) + column(340)


def archivolt():
    o = []
    # spandrels: fill between the arch and the entablature
    sp = (f"M{AX - A_OUT - 4} {ARC_B} L{AX + A_OUT + 4} {ARC_B} L{AX + A_OUT + 4} {AY - 10} "
          f"L{AX + A_OUT} {AY} A{A_OUT} {A_OUT} 0 0 0 {AX - A_OUT} {AY} L{AX - A_OUT - 4} {AY - 10} Z")
    o.append(f'<path d="{sp}" class="lx-st"/>')
    for side in (-1, 1):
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
    for x in range(-400, 1840, 15):
        o.append(f'<rect x="{x}" y="{CORN + 12}" width="9" height="11" class="lx-rc"/>')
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
         + f'<rect x="-400" y="{STEP}" width="2240" height="5" class="lx-lt"/>')

arch_defs = ('<defs>'
             '<linearGradient id="lx-g-col" x1="0" y1="0" x2="1" y2="0">'
             + stop(0, "--st-shade", .75) + stop(.3, "--st-shade", .2) + stop(.62, "--st-lit", .7)
             + stop(.8, "--st-lit", .15) + stop(1, "--st-shade", .55) +
             '</linearGradient>'
             '<linearGradient id="lx-g-niche" x1="0" y1="0" x2="1" y2="0">'
             + stop(0, "--st-shade", .65) + stop(.55, "--st-shade", .15) + stop(1, "--st-shade", .5) +
             '</linearGradient>'
             f'<radialGradient id="lx-g-arch" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="420">'
             + stop(0, "--st-lit", .7) + stop(.75, "--st-lit", .25) + stop(1, "--st-shade", .35) +
             '</radialGradient>'
             '</defs>')
walls, cols = left_half(), left_columns()
arch = (arch_defs + walls + f'<g {MIRROR}>{walls}</g>' + archivolt()
        + cols + f'<g {MIRROR}>{cols}</g>' + entablature() + steps)

# Beams of light falling from the sun across the stone, and the sun's glow on it
beams = []
for a_deg, w, L, op in ((62, .05, 900, .5), (79, .035, 950, .38), (101, .04, 950, .42), (119, .055, 900, .5), (140, .03, 760, .3), (40, .03, 760, .3)):
    a = math.radians(a_deg)
    p = [(SX + 40 * math.cos(a - w), SY + 40 * math.sin(a - w)), (SX + L * math.cos(a - w * 1.6), SY + L * math.sin(a - w * 1.6)),
         (SX + L * math.cos(a + w * 1.6), SY + L * math.sin(a + w * 1.6)), (SX + 40 * math.cos(a + w), SY + 40 * math.sin(a + w))]
    beams.append(f'<path d="{poly(p)} Z" opacity="{op}"/>')
beams = (f'<defs><radialGradient id="lx-g-beam" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="950">'
         + stop(0, "--beam", .55) + stop(.45, "--beam", .2) + stop(1, "--beam", 0) +
         f'</radialGradient></defs><g fill="url(#lx-g-beam)">{"".join(beams)}</g>')

# Motes drifting in the sunlight
motes = "".join(
    f'<circle class="lx-mote" cx="{f(SX + math.cos(a) * d * 1.2)}" cy="{f(SY + 80 + math.sin(a) * d * .8)}" '
    f'r="{f(R.uniform(.8, 2))}" style="--d:{f(R.uniform(0, 14))}s;--t:{f(R.uniform(9, 17))}s"/>'
    for a, d in ((R.uniform(0, 2 * math.pi), R.uniform(60, 330)) for _ in range(26)))

# Feathers drifting down (HTML, so each one can fall the full height)
feather = ('<svg viewBox="0 0 24 64" aria-hidden="true">'
           '<path class="lx-f-vane" d="M12 4 C20 12 21 30 17 46 C15 52 13 56 12 58 C11 56 9 52 7 46 C3 30 4 12 12 4 Z"/>'
           '<path class="lx-f-line" d="M12 6 L12 63" stroke-width="1"/>'
           + "".join(f'<path class="lx-f-line" d="M12 {y} L{x} {y - 5}" stroke-width=".5"/>'
                     for y, x in ((14, 18), (20, 19.5), (26, 20), (32, 20), (38, 19.5), (44, 18),
                                  (14, 6), (20, 4.5), (26, 4), (32, 4), (38, 4.5), (44, 6)))
           + '</svg>')
feathers = "".join(
    f'<span class="lx-feather" style="left:{l}%;--d:{d}s;--t:{t}s;--s:{s}"><span class="lx-sway">{feather}</span></span>'
    for l, d, t, s in ((14, 0, 34, 1), (31, 13, 41, .8), (47, 26, 37, 1.1), (63, 6, 44, .75), (78, 19, 39, .95), (90, 31, 46, .85)))

# ════════════════ ASSEMBLE ════════════════
html = ['<!-- ░░ LUMEN ░░ animated background, generated by tools/gen_fresco.py -->\n',
        '<div id="lx-scene" data-version="@SCENE_VERSION@" aria-hidden="true">\n',
        layer("lx-base", sky),
        layer("lx-stars", stars),
        layer("lx-warm", warm),
        layer("lx-rays", rays),
        layer("lx-core", core),
        layer("lx-rings lx-rings-a", rings_a),
        layer("lx-rings lx-rings-b", rings_b),
        layer("lx-swirl", swirl),
        layer("lx-motes", motes),
        f'  <div class="lx-strip lx-bank"><svg viewBox="0 0 2880 900" preserveAspectRatio="none" aria-hidden="true">{bank}</svg></div>\n',
        layer("lx-arch", arch),
        layer("lx-beams", beams),
        f'  <div class="lx-feathers">{feathers}</div>\n',
        '  <div class="lx-l lx-plaster"></div>\n',
        '  <div class="lx-grain"></div>\n',
        '  <div class="lx-l lx-vignette"></div>\n',
        '</div>\n']

script = """<script>
(function () {
  /* One living background: Anki desktop swaps the card HTML on every flip,
     so the first scene is moved out to <body> and kept, and later copies
     are dropped. A different data-version (the template was edited)
     replaces the live one. Clients that reload the page (AnkiDroid) offset
     every animation by the wall clock, so the scene resumes where it was. */
  var live = document.querySelector('#lx-scene.lx-live');
  var fresh = document.querySelector('#lx-scene:not(.lx-live)');
  if (!fresh) return;
  if (live) {
    if (live.getAttribute('data-version') === fresh.getAttribute('data-version')) {
      fresh.parentNode.removeChild(fresh);
      return;
    }
    live.parentNode.removeChild(live);
  }
  fresh.style.setProperty('--lx-clock', -((Date.now() / 1000) % 86400).toFixed(2) + 's');
  fresh.classList.add('lx-live');
  document.body.insertBefore(fresh, document.body.firstChild);
}());
</script>
"""
if __name__ == "__main__":
    OUT.write_text("".join(html) + script, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")
