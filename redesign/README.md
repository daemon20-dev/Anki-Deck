# Casebook — redesigned Anki cards for bar review

A separate redesign of the Moonlit Hills template. Nothing in the repo root
(`front.html`, `back.html`, `styling.css`, `cloze/`) is changed, so you can try
this on a copy of your note type and switch back any time.

Open **`preview.html`** in a browser to try it with sample cards
(Space shows the answer, H opens the explanation, tap a line to focus it).

## The idea

A page from a law book at night: an oxblood spine with gold bands, warm
parchment ink and a serif face made for long reading.

- **Front:** the question sits over three ruled lines. Answer it in your head
  on those lines before you flip.
- **Back:** the rule under the question turns red, the ruled lines fade, and
  the answer is written in piece by piece (paragraph, list item, table) in
  fresh red ink that dries to the page colour. The question steps back to a
  quieter ink so the answer leads.
- **Focus a line:** tap any line of the answer or explanation to keep it bright
  and dim the rest. Tap it again, or tap the question, to clear.
- **Explanation drawer:** the button under the card, **H** on desktop, or
  AnkiDroid's *User Action 1*. Its lines are inked in each time it opens.
- **Running head:** the last two levels of the deck name
  (`Bar Review::Civil Law::Obligations` shows *Civil Law / Obligations*).
- **Content style:** the reviewer formatter is unchanged, and answers keep the
  plain formal style: one ink colour, structure shown by bold and bullets,
  justified paragraphs, ruled tables.

Works on Anki desktop, AnkiMobile and AnkiDroid. System fonts only (Charter /
Iowan / Palatino / Noto Serif), no network loads. With *Reduce motion* on, every
animation is off and the answer simply shows.

## Install (try it on a copy first)

1. *Tools → Manage Note Types → Add → Clone:* your current basic note type.
   Name it e.g. "Bar Review (Casebook)".
2. *Cards…* on the clone, then paste:

| File | Paste into |
| --- | --- |
| `redesign/front.html` | **Front Template** |
| `redesign/back.html` | **Back Template** |
| `redesign/styling.css` | **Styling** |

Fields: **Front**, **Back**, **Explanation** (same as now).

To move cards over: *Browse → select notes → Notes → Change Note Type*.

### Cloze

Clone your cloze note type (it must be a *Clone: Cloze* type), then paste
`redesign/cloze/front.html`, `redesign/cloze/back.html` and
`redesign/cloze/styling.css` (the same stylesheet). Fields: **Text**,
**Back Extra**. The blank is a red ruled slot; on the back the answer is
written into it and Back Extra opens below a red rule.

## Editing

The templates are generated. Edit `src/redesign/` (and `redesign/styling.css`
directly), then run:

```sh
python3 tools/build_redesign.py   # rebuilds redesign/ and redesign/preview.html
```

The reviewer formatter (`src/format.html`) is shared with the current theme.
