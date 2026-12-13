"""Generate src/redesign/scene.html — the animated "Lumen" background.

    python3 tools/gen_lumen.py && python3 tools/build_redesign.py

A philosophy theme drawn in a layered paper-cut style: a golden sunburst
halo with a thin orbit ring, a shaft of light with drifting motes,
paper-cut cloud banks that drift at different speeds, and, on the hill
below, a small figure pushing a boulder uphill (Sisyphus), inching up
the slope, again and again.

Every colour is a CSS variable, so styling.css switches the whole scene
between the dark mode (night navy and gold) and the light mode (cream
plaster and gold) without redrawing it.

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
HX, HY = 720, 250            # halo centre


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def layer(cls, body):
    return f'  <div class="lx-l {cls}"><svg {VB} aria-hidden="true">{body}</svg></div>\n'


def stop(off, var):
    return f'<stop offset="{off}" style="stop-color:var({var})"/>'


# ── Sky ──
sky = ('<defs><linearGradient id="lx-g-sky" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="900">'
       + stop(0, "--sky-0") + stop(.4, "--sky-1") + stop(.75, "--sky-2") + stop(1, "--sky-3")
       + '</linearGradient>'
       '<radialGradient id="lx-g-glow" gradientUnits="userSpaceOnUse" cx="720" cy="250" r="420">'
       '<stop offset="0" style="stop-color:var(--glow);stop-opacity:.9"/>'
       '<stop offset=".45" style="stop-color:var(--glow);stop-opacity:.28"/>'
       '<stop offset="1" style="stop-color:var(--glow);stop-opacity:0"/></radialGradient>'
       '</defs>'
       '<rect x="-400" y="-200" width="2240" height="1200" fill="url(#lx-g-sky)"/>')
glow = '<rect x="-400" y="-200" width="2240" height="1200" fill="url(#lx-g-glow)"/>'

# ── Halo: core disc + sunburst rays (the rays turn slowly) ──
core = ('<defs><radialGradient id="lx-g-core" cx=".5" cy=".5" r=".5">'
        + stop(0, "--halo-0") + stop(.7, "--halo-1") + stop(1, "--halo-2") +
        '</radialGradient></defs>'
        f'<circle cx="{HX}" cy="{HY}" r="66" fill="url(#lx-g-core)"/>'
        f'<circle cx="{HX}" cy="{HY}" r="72" fill="none" class="lx-ink-ray" stroke-width="1.2" opacity=".7"/>')
rays = []
N = 168
for i in range(N):
    a = 2 * math.pi * i / N + R.uniform(-.004, .004)
    r0 = 80 + R.uniform(0, 6)
    r1 = r0 + R.choice([70, 84, 96, 112, 130, 150]) * R.uniform(.85, 1.1)
    w = R.choice([.7, .9, 1.1, 1.4])
    op = R.uniform(.45, 1)
    rays.append(f'<line x1="{f(HX + r0 * math.cos(a))}" y1="{f(HY + r0 * math.sin(a))}" '
                f'x2="{f(HX + r1 * math.cos(a))}" y2="{f(HY + r1 * math.sin(a))}" '
                f'stroke-width="{w}" opacity="{f(op)}"/>')
halo_rays = f'<g class="lx-rays lx-ink-ray">{"".join(rays)}</g>'

# ── Orbit ring with a travelling bead ──
orbit = (f'<circle cx="{HX - 18}" cy="{HY + 10}" r="236" fill="none" class="lx-ink-ray" stroke-width=".9" opacity=".55"/>'
         f'<g class="lx-bead-path"><circle cx="{HX - 18 + 236}" cy="{HY + 10}" r="3.2" class="lx-fill-core"/>'
         f'<circle cx="{HX - 18 + 236}" cy="{HY + 10}" r="9" class="lx-fill-core" opacity=".25"/></g>')

# ── Shaft of light falling from the halo, with fine streaks ──
shaft = ('<defs><linearGradient id="lx-g-shaft" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" style="stop-color:var(--shaft);stop-opacity:.75"/>'
         '<stop offset=".5" style="stop-color:var(--shaft);stop-opacity:.22"/>'
         '<stop offset="1" style="stop-color:var(--shaft);stop-opacity:0"/></linearGradient>'
         '<linearGradient id="lx-g-shaft-x" x1="0" y1="0" x2="1" y2="0">'
         '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/>'
         '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
         '<mask id="lx-m-shaft"><rect x="640" y="260" width="160" height="560" fill="url(#lx-g-shaft-x)"/></mask></defs>'
         '<g mask="url(#lx-m-shaft)"><rect x="640" y="260" width="160" height="560" fill="url(#lx-g-shaft)"/></g>')
streaks = []
for i in range(16):
    x = R.uniform(668, 772)
    y0 = R.uniform(280, 330)
    streaks.append(f'<rect x="{f(x)}" y="{f(y0)}" width="{f(R.uniform(.6, 2.4))}" height="{f(R.uniform(260, 470))}" '
                   f'fill="url(#lx-g-shaft)" opacity="{f(R.uniform(.3, .9))}"/>')
streak_a = "".join(streaks[:8])
streak_b = "".join(streaks[8:])

# ── Motes drifting up through the light ──
motes = []
for i in range(26):
    x = R.uniform(612, 828)
    y = R.uniform(360, 760)
    motes.append(f'<circle class="lx-mote" cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(.8, 2.1))}" '
                 f'style="--d:{f(R.uniform(0, 14))}s;--t:{f(R.uniform(9, 17))}s"/>')


# ── Paper-cut clouds: scalloped edges, several paper layers each ──
def bumps(period, rng, wmin, wmax):
    """Bump widths that add up to exactly one period (so the strip loops)."""
    ws = []
    while sum(ws) < period - wmax:
        ws.append(rng.uniform(wmin, wmax))
    rest = period - sum(ws)
    if rest < wmin:
        ws[-1] += rest
    else:
        ws.append(rest)
    return ws


def band(seed, base, up, hmin, hmax, wmin, wmax, x0=-1440, reps=5, period=1440, far=900):
    """A periodic scalloped band. up=True: bumps rise from `base` and the band
    fills down to `far`; up=False: bumps hang down and it fills up to `far`."""
    rng = random.Random(seed)
    ws = bumps(period, rng, wmin, wmax)
    hs = [rng.uniform(hmin, hmax) for _ in ws]
    sweep = 1 if up else 0
    d = [f"M{f(x0)} {f(far)} L{f(x0)} {f(base)}"]
    x = x0
    for _ in range(reps):
        for w, h in zip(ws, hs):
            d.append(f"A{f(w / 2)} {f(h)} 0 0 {sweep} {f(x + w)} {f(base)}")
            x += w
    d.append(f"L{f(x)} {f(far)} Z")
    return "".join(d)


def paper_band(seed, bases, up, sizes, far):
    """Stacked paper layers: back (darker, taller) to front (lighter)."""
    out = []
    for k, base in enumerate(bases):
        hmin, hmax, wmin, wmax = sizes[k]
        d = band(seed + k, base, up, hmin, hmax, wmin, wmax, far=far)
        out.append(f'<path d="{d}" class="lx-paper-sh" transform="translate(3 {5 if up else -5})"/>')
        out.append(f'<path d="{d}" class="lx-paper lx-p{k + 1}"/>')
    return "".join(out)


# A strip two periods wide (0..2880), drawn from -1440 so it covers while it slides
high = paper_band(11, [128, 104, 80, 58], False,
                  [(34, 70, 120, 230), (28, 60, 100, 200), (22, 48, 80, 170), (18, 38, 70, 140)], far=-60)
low = paper_band(31, [610, 636, 662, 690], True,
                 [(40, 86, 140, 260), (34, 70, 120, 220), (26, 58, 100, 190), (20, 46, 80, 160)], far=960)


def strip(cls, body):
    return f'  <div class="lx-strip {cls}"><svg viewBox="0 0 2880 900" preserveAspectRatio="none" aria-hidden="true">{body}</svg></div>\n'


# Side cloud masses that frame the halo: round paper-cut clusters, half
# off-screen (and fully off-screen on phones)
def mass(cx, cy, seed):
    rng = random.Random(seed)
    out = []
    for k in range(4):
        r = 236 - k * 40
        n = 15 - k
        off = rng.uniform(0, 2 * math.pi)
        pts = [(cx + math.cos(off + 2 * math.pi * i / n) * r * 1.3,
                cy + math.sin(off + 2 * math.pi * i / n) * r) for i in range(n)]
        d = f"M{f(pts[0][0])} {f(pts[0][1])}"
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            seg = math.hypot(x2 - x1, y2 - y1)
            d += f" A{f(seg / 2)} {f(seg / 2 * rng.uniform(.75, 1.05))} 0 0 1 {f(x2)} {f(y2)}"
        d += " Z"
        out.append(f'<path d="{d}" class="lx-paper-sh" transform="translate(4 6)"/>')
        out.append(f'<path d="{d}" class="lx-paper lx-p{k + 1}"/>')
    return "".join(out)


side_l = f'<g class="lx-side-l">{mass(-30, 330, 5)}</g>'
side_r = f'<g class="lx-side-r">{mass(1470, 360, 9)}</g>'

# ── The hill, with palette-knife marks ──
def slope_y(x):
    return 900 - (x - 200) * 290 / 1240


edge = []
x = 120
while x <= 1460:
    edge.append((x, slope_y(x) + R.uniform(-3, 3)))
    x += R.uniform(18, 34)
hill_d = "M120 960 " + " ".join(f"L{f(a)} {f(b)}" for a, b in edge) + " L1460 960 Z"
rim_d = "M" + " L".join(f"{f(a)} {f(b)}" for a, b in edge)
marks = []
for i in range(150):
    mx = R.uniform(220, 1440)
    top = slope_y(mx) + 8
    my = R.uniform(top, top + 180)
    if my > 905:
        continue
    ln = R.uniform(10, 34)
    ang = math.atan2(-290, 1240) + R.uniform(-.25, .25)
    marks.append(f'<line x1="{f(mx)}" y1="{f(my)}" x2="{f(mx + ln * math.cos(ang))}" y2="{f(my + ln * math.sin(ang))}" '
                 f'class="lx-mark{R.choice(["", " lx-mark-2"])}" stroke-width="{f(R.uniform(1.2, 3.4))}"/>')
far_pts = []
x = -420
while x <= 640:
    far_pts.append((x, 650 + 310 * ((x + 420) / 1060) ** 1.6 + R.uniform(-2.5, 2.5)))
    x += R.uniform(20, 36)
far_d = "M-420 960 " + " ".join(f"L{f(a)} {f(min(b, 960))}" for a, b in far_pts) + " L640 960 Z"
far_rim = "M" + " L".join(f"{f(a)} {f(min(b, 960))}" for a, b in far_pts)
hill = (f'<path d="{far_d}" class="lx-hill-far"/>'
        f'<path d="{far_rim}" class="lx-hill-rim" fill="none" stroke-width="1.2" opacity=".6"/>'
        f'<path d="{hill_d}" class="lx-hill"/>'
        f'<g stroke-linecap="round">{"".join(marks)}</g>'
        f'<path d="{rim_d}" class="lx-hill-rim" fill="none" stroke-width="1.6"/>')

# ── Sisyphus: a figure and a boulder, in the slope's own frame ──
TH = math.degrees(math.atan2(290, 1240))        # slope angle
SX = 742
SY = slope_y(SX)
BR = 30
cracks = []
crng = random.Random(7)
for i in range(7):
    a = crng.uniform(0, 2 * math.pi)
    r0 = crng.uniform(0, BR * .5)
    r1 = crng.uniform(BR * .55, BR * .95)
    b = a + crng.uniform(-.6, .6)
    cracks.append(f'<path d="M{f(r0 * math.cos(a))} {f(-BR + r0 * math.sin(a))} '
                  f'L{f((r0 + r1) / 2 * math.cos((a + b) / 2) + crng.uniform(-4, 4))} {f(-BR + (r0 + r1) / 2 * math.sin((a + b) / 2) + crng.uniform(-4, 4))} '
                  f'L{f(r1 * math.cos(b))} {f(-BR + r1 * math.sin(b))}"/>')
boulder = (f'<g class="lx-boulder"><circle cx="0" cy="{-BR}" r="{BR}" class="lx-stone"/>'
           f'<g class="lx-cracks" fill="none" stroke-width="1.3" stroke-linecap="round">{"".join(cracks)}</g></g>'
           f'<path d="M{f(-BR * .2)} {f(-BR * 1.98)} A{BR} {BR} 0 0 1 {f(BR * .95)} {f(-BR * .7)}" '
           f'class="lx-stone-rim" fill="none" stroke-width="1.6" stroke-linecap="round"/>')
limbs = [
    ("M-94 0 L-80 -14 L-66 -27", 5.6),     # back leg, pushing off
    ("M-55 0 L-50 -19 L-66 -27", 5.6),     # front leg, bent
    ("M-66 -27 L-47 -49", 9),              # torso, leaning in
    ("M-47 -49 L-38 -50 L-28 -43", 4.2),   # upper arm to the boulder
    ("M-47 -47 L-40 -40 L-30 -33", 4.2),   # lower arm
]
figure = "".join(f'<path d="{d}" stroke-width="{w}"/>' for d, w in limbs)
figure = (f'<g class="lx-figure" fill="none" stroke-linecap="round" stroke-linejoin="round">{figure}</g>'
          f'<circle cx="-42" cy="-58" r="6.2" class="lx-figure-head"/>')
sisyphus = (f'<g transform="translate({f(SX)} {f(SY)}) rotate({f(-TH)})">'
            f'<g class="lx-climb">{figure}{boulder}</g></g>')

# ── Assemble ──
html = ['<!-- ░░ LUMEN ░░ animated background, generated by tools/gen_lumen.py -->\n',
        '<div id="lx-scene" data-version="@SCENE_VERSION@" aria-hidden="true">\n',
        layer("lx-base", sky),
        layer("lx-glow", glow),
        layer("lx-halo", core),
        layer("lx-burst", halo_rays),
        layer("lx-orbit", orbit),
        layer("lx-shaft", shaft),
        layer("lx-streaks lx-streaks-a", streak_a),
        layer("lx-streaks lx-streaks-b", streak_b),
        strip("lx-high", high),
        layer("lx-sides", side_l + side_r),
        layer("lx-motes", "".join(motes)),
        strip("lx-low", low),
        layer("lx-hill-layer", hill),
        layer("lx-sisyphus", sisyphus),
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
