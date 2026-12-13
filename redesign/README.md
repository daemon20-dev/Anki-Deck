# Lumen — redesigned Anki cards

A separate redesign of the bar-review card templates, with a philosophy
theme painted like a classical fresco, and a dark and a light mode. Your current Moonlit Hills files
(`front.html`, `back.html`, `styling.css`, `cloze/`) are not touched.

## What it looks like

- **Background:** you look through the opening of a Roman triumphal arch
  into a painted sky. Four Corinthian columns, a Greek key frieze with the
  motto *Sapere aude*, coffered attic, and side bays with niches, urns,
  laurel wreaths and garlands, all overgrown with ivy, with acanthus and
  grass at the foot of the wall. Beyond the arch, hills with cypresses,
  umbrella pines and a small temple. A sun turns inside rings of light,
  clouds swirl around it, and feathers and leaves drift down. Leaves are
  shaded with a fold down the middle and cast soft shadows; the hills, trees
  and temple are lit on the side facing the sun, with haze between the ridges.
- **Depth and light:** the stone is shaded, with a very fine grunge texture,
  the arch opening has depth, and the columns cast soft shadows. The sun's
  light pours out through the arch in a fan of shafts that spreads down to
  the bottom corners; the shafts sway slowly as one, a pool of light follows
  them, and the far side falls into shadow. Dust, and fireflies at night,
  drift through it. There is no paper texture; only a very fine film grain.
- **Speed:** only whole layers move (turning, sliding or fading), so the
  browser never has to repaint the drawing while it animates. The plants
  hold still with their shadows drawn once, and repeated stonework is drawn
  from shared tiles, which keeps each template near 355 KB.
- **Strict palette:** eight colours and their mixes: midnight `#050b16`,
  navy `#172a4b`, lapis `#2f5a8f`, ochre `#c9a24f`, parchment `#f0e7d3`,
  sepia `#5c4532`, vermilion `#a8452b` (small accents only) and laurel
  `#4d5f3a` (leaves and trees). They are listed at the top of `styling.css`.
  By night the blues are slightly greyer, and a warm orange (ochre and
  vermilion mixed) lights cloud edges, leaves and trees.
  The deepest shadows by day are a near-black umber (sepia mixed into
  midnight).
- **Weathered stone:** brick courses on the spandrels, bevelled joints,
  cracks, chipped edges and broken patches, different on each side.
- **Dark mode:** a deep blue night, parchment text on midnight, gold
  details. **Light mode:** a rich day sky with deep blue cloud shadows,
  midnight text on parchment. Switch with the round sun or moon button in
  the top right corner of the screen (on both sides of every card, off
  the card itself), the **T** key, or User Action 2 on AnkiDroid. Your
  choice is remembered. If your Anki client can't keep it, the cards follow
  Anki's own night mode.
- **Front:** the question and nothing else on the card.
- **Back:** a line of light opens from a small star, then the answer comes
  into focus one paragraph, bullet or table at a time.
- **Focus line:** tap any line of the answer to keep it bright and dim the
  rest. Tap it again to clear.
- **Explanation:** a round book button sits in the top left corner of every
  answer side. Tap it to bring the explanation into view, and again to fold
  it. It is dimmed when the note has no explanation. The explanation itself
  is open at the bottom of the card under a heading with the same icon; tap
  the heading, press **H**, or use User Action 1 on AnkiDroid to fold it.
- **Type:** a book serif for the question, a clean sans for the answer.
  Plain formal answers: one ink colour, structure by bold and bullets only.
- Works offline (no web fonts or images) and turns animation off when your
  device is set to reduce motion.

## Files to paste into Anki

| Note type | Front Template | Back Template | Styling |
|---|---|---|---|
| Basic (Front, Back, Explanation) | `redesign/front.html` | `redesign/back.html` | `redesign/styling.css` |
| Cloze (Text, Back Extra) | `redesign/cloze/front.html` | `redesign/cloze/back.html` | `redesign/cloze/styling.css` |

Try it in a copy of your note type first (Tools → Manage Note Types →
Add → Clone), so your current cards stay as they are.

Open `redesign/preview.html` in a browser to flip through sample cards.

## Editing

The pasted files are generated. Edit these instead, then rebuild:

- `src/redesign/front.html`, `back.html`, `cloze/*.html`: the templates
- `src/redesign/theme.html`: dark and light mode, remembered between cards
- `src/redesign/toggle.html`: the mode button
- `src/redesign/behaviour.html`: reveal, focus line and explanation fold
- `src/redesign/stage.html`: keeps one card on screen in every Anki client
- `tools/gen_fresco.py`: draws the background into `src/redesign/scene.html`
- `redesign/styling.css`: all colours (both modes) and animation, edited directly

```
python3 tools/gen_fresco.py
python3 tools/build_redesign.py
```
