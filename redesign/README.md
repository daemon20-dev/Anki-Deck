# Dusk — redesigned Anki cards

A separate redesign of the bar-review card templates. Your current
Moonlit Hills files (`front.html`, `back.html`, `styling.css`, `cloze/`)
are not touched.

## What it looks like

- **Background:** an animated bay at dusk, drawn in a flat, animated-film
  style. A striped setting sun over the water, violet ridges, a city
  skyline with twinkling windows and blinking antenna lights, drifting
  clouds, a sailboat that crosses now and then, a small flock of birds,
  glowing baywalk lamps and swaying palms. The scene keeps running when
  you flip a card, so it never restarts.
- **Front:** the question and nothing else, on a dark glass card. The card
  pops up and the question rises into place.
- **Back:** a line of light sweeps out from the centre with a glint, then
  the answer pops in one paragraph, bullet or table at a time.
- **Focus line:** tap any line of the answer to keep it bright and dim the
  rest. Tap it again to clear.
- **Explanation:** a button under the answer opens it. You can also press
  **H**, or use User Action 1 on AnkiDroid. The button is greyed out when a
  note has no explanation.
- **Answer style:** plain and formal. One text colour, with structure shown
  by bold and bullets only.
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
- `src/redesign/behaviour.html`: reveal, focus line and explanation button
- `src/redesign/stage.html`: keeps one card on screen in every Anki client
- `tools/gen_dusk.py`: draws the background into `src/redesign/scene.html`
- `redesign/styling.css`: all colours and animation (edited directly)

```
python3 tools/gen_dusk.py
python3 tools/build_redesign.py
```
