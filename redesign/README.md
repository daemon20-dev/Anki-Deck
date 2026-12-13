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
  umbrella pines and a small temple standing on a stepped base on the far
  ridge. A sun sits inside rings of light, and clouds swirl slowly around
  it. Leaves are
  shaded with a fold down the middle and cast soft shadows; the hills, trees
  and temple are lit on the side facing the sun, with haze between the ridges.
- **Depth and light:** the stone is shaded, with a very fine grunge texture,
  the arch opening has depth, and the columns cast soft shadows. The sun's
  light pours out through the arch in a fan of shafts that spreads down to
  the bottom corners; the shafts sway slowly as one, a pool of light follows
  them, and the far side falls into shadow. There is no paper texture;
  only a very fine film grain.
- **Speed:** the only background animation is the light (the turning rays,
  the swaying shafts and their pool) and the clouds (the swirl and the
  drifting bank). There are no particles. Only whole layers move (turning,
  sliding or fading), so the
  browser never has to repaint the drawing while it animates. The plants
  hold still with their shadows drawn once, and repeated stonework is drawn
  from shared tiles. The background travels inside each template as inert
  text and is built only once: on Anki desktop a flip swaps just the card,
  and the live background keeps running untouched. The card itself appears
  in about a third of a second, using only fades and small movements. It
  stays hidden until its text is formatted, so a slow phone never flashes
  the raw field text. On touch screens fewer layers move (the rays, the
  cloud swirl, the light shafts and the cloud bank), and the mode switches
  at once.
- **Answer layout:** an answer line that fits on one line sits centred; one
  that wraps is justified across the card. Lists, tables and headings keep
  their left edge. The back carries Anki's hidden answer marker
  (`<hr id=answer>`), so Anki knows where the answer starts. Don't use
  Options > Flip in the Card Types window: it rewrites the two templates.
- **Strict palette:** nine colours and their mixes: midnight `#050b16`,
  navy `#172a4b`, lapis `#2f5a8f`, ochre `#c9a24f`, parchment `#f0e7d3`,
  sepia `#5c4532`, vermilion `#a8452b` (small accents only), laurel
  `#4d5f3a` (leaves and trees) and clay `#7d5a45` (lit stone by night, so
  the night is two-toned: warm where light falls, blue in shade). They are listed at the top of `styling.css`.
  By night the blues are slightly greyer, and a warm orange (ochre and
  vermilion mixed) lights cloud edges, leaves and trees.
  The deepest shadows by day are a near-black umber (sepia mixed into
  midnight).
- **Weathered stone:** brick courses on the spandrels, bevelled joints,
  cracks (on the walls and up the columns), chipped edges, broken patches,
  pieces missing from the cornice, the pier and the steps, different on
  each side.
- **Dark mode:** a deep blue night, parchment text on midnight, gold
  details. **Light mode:** a rich day sky with deep blue cloud shadows,
  midnight text on parchment. Switch with the round sun or moon button in
  the top right corner of the screen (on both sides of every card, off
  the card itself), the **T** key, or User Action 2 on AnkiDroid. Your
  choice is remembered. If your Anki client can't keep it, the cards follow
  Anki's own night mode.
- **Front:** only the question (and the mode button in the corner).
- **Back:** a line of light opens from a small star, then the answer comes
  into focus one paragraph, bullet or table at a time.
- **Explanation:** closed until you ask for it. A round book button sits in
  the top right corner beside the mode button, on the back of every basic
  card; tap it, press **H**, or use User Action 1 on AnkiDroid to open the
  explanation at the bottom of the card and bring it into view, and again to
  fold it. Its heading opens and folds it too. The button is dimmed when the
  note has no explanation.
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
- `src/redesign/behaviour.html`: reveal and explanation fold
- `src/redesign/stage.html`: keeps one card on screen in every Anki client
- `tools/gen_fresco.py`: draws the background into `src/redesign/scene.html`
- `redesign/styling.css`: all colours (both modes) and animation, edited directly

```
python3 tools/gen_fresco.py
python3 tools/build_redesign.py
```
