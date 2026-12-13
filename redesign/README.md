# Lumen — redesigned Anki cards

A separate redesign of the bar-review card templates, with a philosophy
theme painted like a Renaissance ceiling fresco, and a dark and a light mode. Your current Moonlit Hills files
(`front.html`, `back.html`, `styling.css`, `cloze/`) are not touched.

## What it looks like

- **Background:** you look up through a stone arch, with a Greek key band
  and engraved coffers, into a painted sky. A sun vortex of brush rings
  turns at the top, its rays and the clouds around it swirl slowly, a bank
  of clouds drifts along the bottom, and a few feathers fall through the
  light. Film grain and a fresco plaster texture over everything. The scene
  keeps running when you flip a card.
- **Strict palette:** six colours and nothing else: umber `#20160f`,
  sepia `#5a3f2c`, ochre `#c6974a`, parchment `#ede2cc`, lapis `#3d5c84` and
  vermilion `#a8452b` (small accents only). They are listed at the top of
  `styling.css`.
- **Dark mode:** a night fresco, with parchment text on umber. **Light
  mode:** a day fresco, with umber text on parchment. Switch with the round
  button on the back of the card, the **T** key, or User Action 2 on
  AnkiDroid. Your choice is remembered. If your Anki client can't keep it,
  the cards follow Anki's own night mode.
- **Front:** the question and nothing else.
- **Back:** a line of light opens from a small star, then the answer comes
  into focus one paragraph, bullet or table at a time.
- **Focus line:** tap any line of the answer to keep it bright and dim the
  rest. Tap it again to clear.
- **Explanation:** the book icon under the answer opens it, and its page
  turns while it is open. You can also press **H**, or use User Action 1
  on AnkiDroid. The button is greyed out when a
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
- `src/redesign/behaviour.html`: reveal, focus line and explanation button
- `src/redesign/stage.html`: keeps one card on screen in every Anki client
- `tools/gen_fresco.py`: draws the background into `src/redesign/scene.html`
- `redesign/styling.css`: all colours (both modes) and animation, edited directly

```
python3 tools/gen_fresco.py
python3 tools/build_redesign.py
```
