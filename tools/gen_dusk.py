"""Generate src/redesign/scene.html — the animated "Bay at Dusk" background.

    python3 tools/gen_dusk.py && python3 tools/build_redesign.py

A stylised, flat-shaded (animated-film style) bay at sunset: striped
setting sun, Bataan-style ridges, a city skyline with twinkling windows,
a shimmering sun path on the water, drifting cloud bands, a sailboat,
a flock of birds, and a baywalk railing with lamp posts in front.

Every layer shares one viewBox (1440 x 900, anchored to the bottom
centre), so the layers line up on any screen. Only whole layers move,
and only by transform / opacity.
"""
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "redesign" / "scene.html"
R = random.Random(20261213)
VB = 'viewBox="0 0 1440 900" preserveAspectRatio="xMidYMax slice"'
H = 560          # horizon
SUN_X = 720


def layer(cls, body, extra=""):
    return f'  <div class="lx-l {cls}"{extra}><svg {VB} aria-hidden="true">{body}</svg></div>\n'


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ── Sky, sun, ridges, water, skyline (one static painting) ──
defs = f"""<defs>
<linearGradient id="lx-g-sky" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{H}">
<stop offset="0" stop-color="#060a1c"/><stop offset=".3" stop-color="#11183a"/>
<stop offset=".58" stop-color="#2e2152"/><stop offset=".8" stop-color="#7a3159"/>
<stop offset=".93" stop-color="#d8644f"/><stop offset="1" stop-color="#ffb26a"/></linearGradient>
<linearGradient id="lx-g-sun" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#ffeab0"/><stop offset=".55" stop-color="#ffb060"/><stop offset="1" stop-color="#ff6f4a"/></linearGradient>
<mask id="lx-m-sun"><rect x="600" y="440" width="240" height="{H - 440}" fill="#fff"/>
<rect x="600" y="512" width="240" height="2.4" fill="#000"/><rect x="600" y="524" width="240" height="3.4" fill="#000"/>
<rect x="600" y="535" width="240" height="4.4" fill="#000"/><rect x="600" y="547" width="240" height="5.6" fill="#000"/></mask>
<linearGradient id="lx-g-water" gradientUnits="userSpaceOnUse" x1="0" y1="{H}" x2="0" y2="900">
<stop offset="0" stop-color="#4a2a4f"/><stop offset=".22" stop-color="#22203f"/><stop offset="1" stop-color="#090e21"/></linearGradient>
<linearGradient id="lx-g-ridge1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3064"/><stop offset="1" stop-color="#35264f"/></linearGradient>
<linearGradient id="lx-g-ridge2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f2249"/><stop offset="1" stop-color="#241b3c"/></linearGradient>
</defs>"""

sky = f'<rect x="-400" y="-600" width="2240" height="{H + 600}" fill="url(#lx-g-sky)"/>'
sun = f'<circle cx="{SUN_X}" cy="{H - 12}" r="94" fill="url(#lx-g-sun)" mask="url(#lx-m-sun)"/>'

ridge_far = ('<path d="M-400 560 L-400 512 C-200 500 -40 488 60 470 C150 454 210 418 290 404 '
             'C340 396 380 412 420 422 C470 434 520 452 580 486 C630 514 690 540 770 560 Z" fill="url(#lx-g-ridge1)"/>'
             '<path d="M60 470 C150 454 210 418 290 404 C340 396 380 412 420 422 C470 434 520 452 580 486 C630 514 690 540 770 560" '
             'fill="none" stroke="#ff9a7c" stroke-opacity=".38" stroke-width="1.6"/>')
ridge_near = ('<path d="M-400 560 L-400 536 C-100 528 40 514 140 506 C230 500 300 516 380 528 '
              'C450 538 510 552 560 560 Z" fill="url(#lx-g-ridge2)"/>')

# Skyline on the right: flat towers, sun-facing edges rim-lit
towers, win_static, win_twinkle = [], [], []
x = 812
while x < 1720:
    w = R.choice([16, 20, 24, 28, 34, 40, 46])
    h = R.choice([24, 34, 46, 58, 72, 90, 110, 132, 156]) * (0.55 if x < 880 else 1)
    top = H - h
    towers.append(f'<rect x="{f(x)}" y="{f(top)}" width="{w}" height="{f(h)}"/>')
    towers.append(f'<rect x="{f(x)}" y="{f(top)}" width="1.6" height="{f(h)}" fill="#7a3f62" fill-opacity=".55"/>')
    if h > 100 and R.random() < 0.45:
        towers.append(f'<rect x="{f(x + w / 2 - 0.8)}" y="{f(top - 16)}" width="1.6" height="16"/>')
        win_twinkle.append(f'<circle cx="{f(x + w / 2)}" cy="{f(top - 17)}" r="1.8" fill="#ff5a5a"/>')
    for wy in range(int(top) + 8, H - 6, 9):
        for wx in range(int(x) + 5, int(x + w) - 4, 7):
            r = R.random()
            if r < 0.16:
                win_static.append(f'<rect x="{wx}" y="{wy}" width="2.4" height="3.2"/>')
            elif r < 0.22:
                win_twinkle.append(f'<rect x="{wx}" y="{wy}" width="2.4" height="3.2" fill="#ffd79a"/>')
    x += w + R.choice([2, 3, 4, 6])
skyline = (f'<g fill="#1a1531">{"".join(towers)}</g>'
           f'<g fill="#ffc97f" fill-opacity=".55">{"".join(win_static)}</g>')

water = f'<rect x="-400" y="{H}" width="2240" height="{900 - H}" fill="url(#lx-g-water)"/>'
water += f'<rect x="-400" y="{H - 0.6}" width="2240" height="1.4" fill="#ffc28a" fill-opacity=".55"/>'
streaks = []
for _ in range(46):
    y = H + 8 + (R.random() ** 1.7) * 230
    ln = 20 + R.random() * 120 * (y - H) / 120
    sx = R.uniform(-200, 1640)
    op = 0.05 + 0.12 * (1 - (y - H) / 240)
    streaks.append(f'<rect x="{f(sx)}" y="{f(y)}" width="{f(ln)}" height="1.2" rx=".6" fill-opacity="{op:.2f}"/>')
water += f'<g fill="#ffd2a6">{"".join(streaks)}</g>'


def sun_path(seed, op_scale):
    rr = random.Random(seed)
    bars = []
    y = H + 5
    while y < 800:
        k = (y - H) / 240
        n = rr.choice([1, 2, 2, 3])
        for _ in range(n):
            w = rr.uniform(14, 120) * (1 - 0.35 * k)
            cx = SUN_X + rr.uniform(-70, 70) * (0.6 + k)
            bars.append(f'<rect x="{f(cx - w / 2)}" y="{f(y)}" width="{f(w)}" height="{f(2 + 2 * k)}" rx="1.4" '
                        f'fill-opacity="{max(0.08, (0.85 - k * 0.7) * op_scale):.2f}"/>')
        y += 5 + 7 * k + rr.uniform(0, 4)
    return f'<g fill="#ffb86e">{"".join(bars)}</g>'


base = defs + sky + sun + ridge_far + ridge_near + skyline + water + sun_path(7, 0.5)

# ── Stars ──
stars = "".join(
    f'<circle cx="{f(R.uniform(-300, 1740))}" cy="{f(R.uniform(4, 300))}" r="{f(R.uniform(0.6, 1.5))}" '
    f'fill-opacity="{R.uniform(0.35, 0.9):.2f}"/>' for _ in range(90))
stars = f'<g fill="#f4ecff">{stars}</g>'

# ── Sun glow ──
glow = (f'<defs><radialGradient id="lx-g-glow"><stop offset="0" stop-color="#ffa261" stop-opacity=".5"/>'
        f'<stop offset=".45" stop-color="#ff7a56" stop-opacity=".16"/><stop offset="1" stop-color="#ff7a56" stop-opacity="0"/>'
        f'</radialGradient></defs><ellipse cx="{SUN_X}" cy="{H - 20}" rx="420" ry="260" fill="url(#lx-g-glow)"/>')

# ── Cloud bands (a strip that loops sideways) ──
def clouds(seed):
    rr = random.Random(seed)
    out = []
    for _ in range(11):
        cx = rr.uniform(0, 1440)
        cy = rr.uniform(40, 420)
        w = rr.uniform(160, 420)
        hgt = rr.uniform(10, 22)
        lit = 0.15 + 0.55 * (cy - 40) / 380
        for dx, dy, sw in ((0, 0, 1), (w * 0.18, -hgt * 0.8, 0.62), (-w * 0.12, hgt * 0.7, 0.7)):
            ww = w * sw
            for off in (-1440, 0, 1440, 2880):          # periodic copies: the loop is seamless
                x0 = cx + dx - ww / 2 + off
                out.append(f'<rect x="{f(x0)}" y="{f(cy + dy + 3)}" width="{f(ww)}" height="{f(hgt)}" rx="{f(hgt / 2)}" '
                           f'fill="#ff8a78" fill-opacity="{lit:.2f}"/>')
                out.append(f'<rect x="{f(x0)}" y="{f(cy + dy)}" width="{f(ww)}" height="{f(hgt)}" rx="{f(hgt / 2)}" fill="#2a2149"/>')
    return "".join(out)

# ── Baywalk: railing, seawall, lamp posts, palms ──
LAMPS = [170, 390, 610, 830, 1050, 1270]
rail = ['<rect x="-400" y="838" width="2240" height="70" fill="#05060f"/>',
        '<rect x="-400" y="808" width="2240" height="3.2" fill="#05060f"/>',
        '<rect x="-400" y="822" width="2240" height="2.4" fill="#05060f"/>']
for px in range(-400, 1840, 34):
    rail.append(f'<rect x="{px}" y="806" width="3" height="34" fill="#05060f"/>')
for lx in LAMPS:
    rail.append(f'<rect x="{lx - 2.2}" y="704" width="4.4" height="136" fill="#05060f"/>'
                f'<rect x="{lx - 7}" y="694" width="14" height="5" rx="2" fill="#05060f"/>'
                f'<circle cx="{lx}" cy="704" r="5.6" fill="#ffe1ad"/>')
rail.append('<rect x="-400" y="838" width="2240" height="1.2" fill="#ff9d7a" fill-opacity=".18"/>')


def palm(x0, lean):
    tx, ty = x0 + lean, 610
    trunk = (f'<path d="M{x0 - 9} 900 C{x0 - 4} 800 {x0 + lean * 0.4} 700 {tx - 3} {ty} L{tx + 3} {ty + 2} '
             f'C{x0 + lean * 0.4 + 9} 700 {x0 + 7} 800 {x0 + 9} 900Z" fill="#05060f"/>')
    fronds = []
    for ang, ln in ((-160, 120), (-130, 135), (-100, 110), (-70, 128), (-35, 132), (-10, 118), (-185, 100), (20, 96)):
        import math
        a = math.radians(ang)
        ex, ey = tx + math.cos(a) * ln, ty + math.sin(a) * ln * 0.55 + 40
        mx, my = tx + math.cos(a) * ln * 0.5, ty + math.sin(a) * ln * 0.5 - 18
        fronds.append(f'<path d="M{f(tx)} {f(ty)} Q{f(mx)} {f(my - 8)} {f(ex)} {f(ey)} Q{f(mx)} {f(my + 6)} {f(tx)} {f(ty + 5)}Z"/>')
    return trunk + f'<g class="lx-fronds" fill="#05060f">{"".join(fronds)}</g>'


lamp_glow = "".join(
    f'<circle cx="{lx}" cy="704" r="70" fill="url(#lx-g-lamp)"/>' for lx in LAMPS)
lamp_glow = ('<defs><radialGradient id="lx-g-lamp"><stop offset="0" stop-color="#ffc98a" stop-opacity=".45"/>'
             '<stop offset="1" stop-color="#ffc98a" stop-opacity="0"/></radialGradient></defs>' + lamp_glow)

boat = ('<svg viewBox="0 0 60 50" aria-hidden="true"><path d="M30 2 L30 38 L6 38Z" fill="#1d1733"/>'
        '<path d="M32 8 L32 38 L50 38Z" fill="#2a2045"/><path d="M30 2 L30 38 L26 38Z" fill="#ff9a7c" fill-opacity=".5"/>'
        '<path d="M2 40 H58 L50 48 H10Z" fill="#14102a"/></svg>')
bird = '<svg viewBox="0 0 24 10"><path d="M0 4.2 Q6 -.4 12 6 Q18 -.4 24 4.2 Q18 2.6 12 8.6 Q6 2.6 0 4.2Z"/></svg>'

html = ['<!-- ░░ BAY AT DUSK ░░ animated background, generated by tools/gen_dusk.py -->\n',
        '<div id="lx-scene" data-version="@SCENE_VERSION@" aria-hidden="true">\n',
        layer("lx-base", base),
        layer("lx-stars", stars),
        layer("lx-glow", glow),
        # Two periods wide, sized to match the other layers' scale (see .lx-clouds)
        f'  <div class="lx-clouds"><svg viewBox="0 0 2880 900" preserveAspectRatio="none" aria-hidden="true">{clouds(3)}</svg></div>\n',
        layer("lx-windows", f'<g>{"".join(win_twinkle)}</g>'),
        layer("lx-shimmer", sun_path(11, 1.0)),
        f'  <div class="lx-boat"><div class="lx-bob">{boat}</div></div>\n',
        '  <div class="lx-flock">' + "".join(f'<span class="lx-bird">{bird}</span>' for _ in range(4)) + '</div>\n',
        layer("lx-lamps", lamp_glow),
        layer("lx-front-layer", "".join(rail)),
        layer("lx-palms", palm(40, 46) + palm(1408, -40)),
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
