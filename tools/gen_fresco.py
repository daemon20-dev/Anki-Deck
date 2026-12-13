"""Generate src/redesign/scene.html — the animated "Lumen" fresco background.

    python3 tools/gen_fresco.py && python3 tools/build_redesign.py

Looking up through a great stone arch into a painted ceiling sky, in the
manner of a Renaissance or Baroque fresco: a sun vortex of concentric
brush rings and slow rays, painterly clouds swirling around it, a Greek
key band on the arch, engraving hatches on the stone, fine plaster cracks,
and a few feathers drifting down through the light (after Icarus).

Strict palette: every colour in the scene is one of six CSS variables
(umber, sepia, ochre, parchment, lapis, vermilion), used at different
opacities. styling.css assigns them to roles per mode, so the same
drawing serves the dark and the light mode.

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
SX, SY = 720, 262            # the sun
AX, AY = 720, 560            # arch centre (springline)
A_IN, A_OUT = 418, 486       # arch band radii


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def layer(cls, body):
    return f'  <div class="lx-l {cls}"><svg {VB} aria-hidden="true">{body}</svg></div>\n'


def stop(off, var, op=1):
    return f'<stop offset="{off}" style="stop-color:var({var});stop-opacity:{op}"/>'


# ── Sky: base, a lapis wash, and the sun's warmth ──
sky = ('<defs>'
       '<linearGradient id="lx-g-wash" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="900">'
       + stop(0, "--wash", "var(--wash-0)") + stop(.55, "--wash", "var(--wash-1)") + stop(1, "--wash", "var(--wash-2)") +
       '</linearGradient>'
       f'<radialGradient id="lx-g-warm" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="560">'
       + stop(0, "--warm", .95) + stop(.22, "--warm", .55) + stop(.6, "--warm", .14) + stop(1, "--warm", 0) +
       '</radialGradient></defs>'
       '<rect x="-400" y="-200" width="2240" height="1200" class="lx-sky"/>'
       '<rect x="-400" y="-200" width="2240" height="1200" fill="url(#lx-g-wash)"/>')
warm = '<rect x="-400" y="-200" width="2240" height="1200" fill="url(#lx-g-warm)"/>'


# ── Sun vortex: concentric brush rings (two sets, turning opposite ways) ──
def rings(radii, seed):
    rng = random.Random(seed)
    out = []
    for r in radii:
        circ = 2 * math.pi * r
        dashes = []
        left = circ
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


core = (f'<defs><radialGradient id="lx-g-core" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="96">'
        + stop(0, "--sun-0") + stop(.45, "--sun-0", .9) + stop(.75, "--sun-1", .7) + stop(1, "--sun-1", 0) +
        f'</radialGradient></defs><circle cx="{SX}" cy="{SY}" r="96" fill="url(#lx-g-core)"/>')
rings_a = rings([46, 70, 98, 130, 166, 206, 250], 3)
rings_b = rings([58, 84, 114, 148, 186, 228, 274, 320], 8)

# Broad, soft rays fanning from the sun
rays = []
for i in range(22):
    a = 2 * math.pi * i / 22 + R.uniform(-.05, .05)
    w = R.uniform(.035, .07)
    L = R.uniform(420, 760)
    p1 = (SX + 60 * math.cos(a - w / 3), SY + 60 * math.sin(a - w / 3))
    p2 = (SX + L * math.cos(a - w), SY + L * math.sin(a - w))
    p3 = (SX + L * math.cos(a + w), SY + L * math.sin(a + w))
    p4 = (SX + 60 * math.cos(a + w / 3), SY + 60 * math.sin(a + w / 3))
    rays.append(f'<path d="M{f(p1[0])} {f(p1[1])} L{f(p2[0])} {f(p2[1])} L{f(p3[0])} {f(p3[1])} L{f(p4[0])} {f(p4[1])} Z" '
                f'opacity="{f(R.uniform(.25, .6))}"/>')
rays = ('<defs>' f'<radialGradient id="lx-g-ray" gradientUnits="userSpaceOnUse" cx="{SX}" cy="{SY}" r="760">'
        + stop(0, "--sun-1", .55) + stop(.5, "--sun-1", .16) + stop(1, "--sun-1", 0) +
        f'</radialGradient></defs><g fill="url(#lx-g-ray)">{"".join(rays)}</g>')


# ── Painterly clouds: shade, body and sunlit crown, lit from the sun ──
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
    shade = "".join(f'<circle cx="{f(x - lx * s * .22)}" cy="{f(y - ly * s * .22)}" r="{f(s)}"/>' for x, y, s in puffs)
    body = "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s * .92)}"/>' for x, y, s in puffs)
    lit = "".join(f'<circle cx="{f(x + lx * s * .28)}" cy="{f(y + ly * s * .28)}" r="{f(s * .56)}"/>'
                  for x, y, s in puffs if rng.random() < .75)
    return (f'<g class="lx-c-shade">{shade}</g><g class="lx-c-body">{body}</g>'
            f'<g class="lx-c-lit">{lit}</g>')


crng = random.Random(41)
# Vortex streaks: thin brush strokes spiralling in toward the sun
streaks = []
for arm in range(7):
    a0 = arm * 2 * math.pi / 7 + crng.uniform(-.2, .2)
    pts = []
    for k in range(40):
        t = k / 39
        a = a0 + t * 2.4
        rad = 520 - t * 400
        pts.append((SX + math.cos(a) * rad * 1.2, SY + math.sin(a) * rad * .8))
    d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts)
    streaks.append(f'<path d="{d}" fill="none" class="lx-r-lit" stroke-width="{f(crng.uniform(1.4, 3.2))}" '
                   f'stroke-linecap="round" stroke-dasharray="{f(crng.uniform(60, 140))} {f(crng.uniform(14, 40))}" '
                   f'opacity="{f(crng.uniform(.16, .3))}"/>')
# Clouds swirling around the sun on a loose spiral
swirl = []
for i in range(44):
    t = i / 44
    ang = t * 2 * math.pi * 1.6 + crng.uniform(-.15, .15)
    rad = 210 + t * 330 + crng.uniform(-25, 25)
    cx, cy = SX + math.cos(ang) * rad * 1.25, SY + math.sin(ang) * rad * .8
    swirl.append(cloud(cx, cy, crng.uniform(30, 62) * (0.75 + t * .6), crng))
swirl = "".join(streaks) + "".join(swirl)

# Bottom bank: big cumulus, periodic over 1440 so the strip loops seamlessly
brng = random.Random(77)
bank = []
spec = []
x = 0
while x < 1440:
    size = brng.uniform(80, 140)
    spec.append((x, brng.uniform(780, 840), size, brng.randint(0, 10 ** 6)))
    x += size * 1.3
for off in (-1440, 0, 1440, 2880):
    for x, y, size, seed in spec:
        if -size * 1.6 < x + off < 2880 + size * 1.6:   # only copies that can show
            bank.append(cloud(x + off, y, size, random.Random(seed), .25, -.97))
bank = f'<rect x="-1440" y="850" width="5760" height="120" class="lx-c-body"/>' + "".join(bank)

# ── The arch and the wall around it ──
def arc_pt(r, a):
    return AX + r * math.cos(a), AY - r * math.sin(a)


def arch_path(r_out, r_in):
    o0, o1 = arc_pt(r_out, math.pi), arc_pt(r_out, 0)
    i0, i1 = arc_pt(r_in, 0), arc_pt(r_in, math.pi)
    return (f"M{f(o0[0])} {f(o0[1])} A{r_out} {r_out} 0 0 1 {f(o1[0])} {f(o1[1])} "
            f"L{f(i0[0])} {f(i0[1])} A{r_in} {r_in} 0 0 0 {f(i1[0])} {f(i1[1])} Z")


# Wall: everything outside the outer arch and pillars
PL, PR = AX - A_OUT, AX + A_OUT          # outer pillar faces
wall = (f"M-400 -200 L1840 -200 L1840 960 L{PR} 960 L{PR} {AY} "
        f"A{A_OUT} {A_OUT} 0 0 0 {PL} {AY} L{PL} 960 L-400 960 Z")
pillars = (f"M{PL} {AY} L{AX - A_IN} {AY} L{AX - A_IN} 960 L{PL} 960 Z "
           f"M{AX + A_IN} {AY} L{PR} {AY} L{PR} 960 L{AX + A_IN} 960 Z")


# Greek key (meander) along the arch band, mapped to polar coordinates
def meander_arc(r0, width, a0, a1):
    # one key unit per `width` of arc, bent to follow the band
    arc_len = (a1 - a0) * (r0 + width / 2)
    n = int(arc_len // width)
    paths = []
    for k in range(n):
        pts = []
        for (u, v) in [(0, 0), (0, 1), (1, 1), (1, .25), (.35, .25), (.35, .7), (.7, .7), (.7, .45)]:
            s = (k + u * .92) * width
            a = a1 - s / (r0 + width / 2)
            r = r0 + v * width
            pts.append(arc_pt(r, a))
        paths.append("M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts))
    return " ".join(paths)


band_mid_in = A_IN + 14
key = meander_arc(band_mid_in, 40, 0, math.pi)
mouldings = "".join(
    f'<path d="M{f(arc_pt(r, math.pi)[0])} {AY} A{r} {r} 0 0 1 {f(arc_pt(r, 0)[0])} {AY}" fill="none" '
    f'class="lx-a-line" stroke-width="{w}"/>'
    for r, w in ((A_IN + 1, 1.6), (A_IN + 8, .8), (A_OUT - 8, .8), (A_OUT - 1, 1.6)))
# Capitals at the springline
caps = ""
for x0, x1 in ((PL - 18, AX - A_IN + 18), (AX + A_IN - 18, PR + 18)):
    caps += (f'<rect x="{x0}" y="{AY - 6}" width="{x1 - x0}" height="16" class="lx-a-band"/>'
             f'<path d="M{x0} {AY - 6} L{x1} {AY - 6} M{x0} {AY + 10} L{x1} {AY + 10}" class="lx-a-line" stroke-width="1.2"/>')
# Coffers on the wall's upper corners (School of Athens vault, flattened)
coffers = []
for row in range(5):
    for col in range(30):
        cx = -200 + col * 66 + (row % 2) * 33
        cy = -40 + row * 60
        # keep coffers outside the arch opening
        if math.hypot(cx - AX, cy - AY) < A_OUT + 40 and cy < AY:
            continue
        coffers.append(f'<rect x="{cx}" y="{cy}" width="48" height="42" rx="2" class="lx-coffer"/>'
                       f'<rect x="{cx + 9}" y="{cy + 8}" width="30" height="26" rx="1" class="lx-coffer-in"/>')
hatch = ('<defs><pattern id="lx-p-hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(38)">'
         '<line x1="0" y1="0" x2="0" y2="7" class="lx-hatch" stroke-width="1"/></pattern>'
         '<pattern id="lx-p-hatch2" width="11" height="11" patternUnits="userSpaceOnUse" patternTransform="rotate(-52)">'
         '<line x1="0" y1="0" x2="0" y2="11" class="lx-hatch" stroke-width=".7"/></pattern></defs>')
arch = (hatch
        + f'<path d="{wall}" class="lx-wall"/>'
        + f'<g clip-path="url(#lx-cl-wall)">{"".join(coffers)}</g>'
        + f'<defs><clipPath id="lx-cl-wall"><path d="{wall}"/></clipPath></defs>'
        + f'<path d="{wall}" fill="url(#lx-p-hatch)" opacity=".55"/>'
        + f'<path d="{pillars}" class="lx-pillar"/>'
        + f'<path d="{pillars}" fill="url(#lx-p-hatch2)" opacity=".6"/>'
        + f'<path d="{arch_path(A_OUT, A_IN)}" class="lx-a-band"/>'
        + f'<path d="{key}" fill="none" class="lx-a-key" stroke-width="2.4" stroke-linecap="square" stroke-linejoin="miter"/>'
        + mouldings + caps
        # inner shadow under the arch, where the sky meets the stone
        + f'<path d="M{AX - A_IN} {AY} A{A_IN} {A_IN} 0 0 1 {AX + A_IN} {AY}" fill="none" class="lx-a-shadow" stroke-width="10"/>')

# Fine plaster cracks across the whole ceiling
cracks = []
krng = random.Random(5)
for _ in range(9):
    x, y = krng.uniform(-100, 1540), krng.uniform(0, 900)
    a = krng.uniform(0, 2 * math.pi)
    pts = [(x, y)]
    for _ in range(krng.randint(6, 14)):
        a += krng.uniform(-.7, .7)
        L = krng.uniform(14, 40)
        x, y = x + L * math.cos(a), y + L * math.sin(a)
        pts.append((x, y))
    cracks.append(f'<path d="M{" L".join(f"{f(px)} {f(py)}" for px, py in pts)}" stroke-width="{f(krng.uniform(.5, 1.1))}"/>')
cracks = f'<g class="lx-crack" fill="none" stroke-linecap="round" stroke-linejoin="round">{"".join(cracks)}</g>'

# Motes drifting in the sunlight
motes = []
for i in range(24):
    a = R.uniform(0, 2 * math.pi)
    d = R.uniform(60, 330)
    motes.append(f'<circle class="lx-mote" cx="{f(SX + math.cos(a) * d * 1.2)}" cy="{f(SY + 60 + math.sin(a) * d * .8)}" '
                 f'r="{f(R.uniform(.8, 2))}" style="--d:{f(R.uniform(0, 14))}s;--t:{f(R.uniform(9, 17))}s"/>')

# Feathers drifting down (HTML, so each one can fall the full height)
feather = ('<svg viewBox="0 0 24 64" aria-hidden="true">'
           '<path class="lx-f-vane" d="M12 4 C20 12 21 30 17 46 C15 52 13 56 12 58 C11 56 9 52 7 46 C3 30 4 12 12 4 Z"/>'
           '<path class="lx-f-line" d="M12 6 L12 63" stroke-width="1"/>'
           + "".join(f'<path class="lx-f-line" d="M12 {y} L{x} {y - 5}" stroke-width=".5"/>'
                     for y, x in ((14, 18), (20, 19.5), (26, 20), (32, 20), (38, 19.5), (44, 18)))
           + "".join(f'<path class="lx-f-line" d="M12 {y} L{x} {y - 5}" stroke-width=".5"/>'
                     for y, x in ((14, 6), (20, 4.5), (26, 4), (32, 4), (38, 4.5), (44, 6)))
           + '</svg>')
feathers = "".join(
    f'<span class="lx-feather" style="left:{l}%;--d:{d}s;--t:{t}s;--s:{s}"><span class="lx-sway">{feather}</span></span>'
    for l, d, t, s in ((14, 0, 34, 1), (31, 13, 41, .8), (47, 26, 37, 1.1), (63, 6, 44, .75), (78, 19, 39, .95), (90, 31, 46, .85)))

# ── Assemble ──
html = ['<!-- ░░ LUMEN ░░ animated fresco background, generated by tools/gen_fresco.py -->\n',
        '<div id="lx-scene" data-version="@SCENE_VERSION@" aria-hidden="true">\n',
        layer("lx-base", sky),
        layer("lx-warm", warm),
        layer("lx-rays", rays),
        layer("lx-core", core),
        layer("lx-rings lx-rings-a", rings_a),
        layer("lx-rings lx-rings-b", rings_b),
        layer("lx-swirl", swirl),
        layer("lx-motes", "".join(motes)),
        f'  <div class="lx-strip lx-bank"><svg viewBox="0 0 2880 900" preserveAspectRatio="none" aria-hidden="true">{bank}</svg></div>\n',
        layer("lx-arch", arch),
        layer("lx-cracks", cracks),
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
OUT.write_text("".join(html) + script, encoding="utf-8")
print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")
