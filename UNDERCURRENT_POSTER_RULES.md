# undercurrent.ink: poster rules (approved 14 Dec 2026, revised 15 Dec 2026)

These rules apply to every data art poster on undercurrent.ink. Every poster should look completely different. Only the frame is standard: size, margins, the colophon band, and the logo with the web address in one fixed spot at one fixed size, so the posters read as one collection, like books from the same press. Any change to a rule needs Em's sign-off.

Revision (Em, 14 Dec 2026): posters have no design limits on colour, background, mood, fonts, title style, or drawing style. The site-wide look in UNDERCURRENT_DESIGN.md (Marbled paper, ballpoint ink, theme inks) is for the gallery website only, not for posters.

## 1. What changes and what stays

| Free on every poster | Same on every poster |
|---|---|
| Chart form and composition | Size, shape, and margins (section 2) |
| Palette, background, dark or light | The colophon band: credit, name, number (section 4) |
| Fonts, including the title and labels | The logo and "undercurrent.ink": same spot, same size (section 4) |
| Title style and placement | Minimum text size (section 3) |
| Drawing or illustration style, mood, and theme | The checks in sections 5 to 8 |

## 2. Size and layout
- Portrait 3:4 only. The master is 4500 × 6000 px (18 × 24 in at 250 ppi), so it prints well and fits the gallery cards.
- The outer margin is 4% of the width on all sides. Nothing important goes outside it. Only background or bleed artwork may run to the edge.
- The colophon band is 6% of the height, sitting just above the bottom margin (so the margin stays clear on all four sides). Artwork may sit behind it as background, but no marks, labels, or key go inside it.
- Everything above the band is free: put the title, key, and artwork wherever suits the poster.
- Exports for each poster:
  - Master PNG.
  - Web WebP at 1500 px wide, under 300 KB for the thumbnail.
  - Instagram post at 1080 × 1440 (3:4, the whole poster).
  - Instagram story at 1080 × 1920 (the poster on its own background, with no extra text).
  - Reddit full-size PNG.

## 3. Type
- Any fonts, any title style (including Em's handwriting, when it suits the poster).
- Every poster has a title and a one-line subtitle saying what it shows, including place and years. Factual and understated.
- **Sentence case everywhere (Em, 15 Dec 2026):** capitalise only the first word and proper nouns (place names, species names that need it, organizations, months). No title case. For example "The salmon tree", "The snow line", "Arctic tern", "Fraser River Conservation Units". This applies to poster titles in posters.json, the site, captions, Reddit titles, and file or folder names. A display font that is all capitals by design is fine on the poster itself.
- **Minimum text size:** 1.3% of the poster width (14 px when the poster is 1080 px wide). Nothing smaller, ever, including the credits.
- Canadian spelling, no em dashes, Oxford commas, and proper scientific terms.

## 4. Colophon band (identical layout on every poster)
- **Left:** the data source and its licence, using the exact wording the source requires, plus "Data as of" with a date.
- **Centre:** "Emma Branch", then the poster number and year, for example "No. 52 · 2026".
- **Licence:** the centre block is three stacked lines in the same face and size: "Emma Branch", "No. 52 · 2026", and "CC BY-NC 4.0".
- **Right:** the logo and web address: the little ballpoint door, then "undercurrent.ink" in Em's handwriting. Always the same spot (right-aligned to the margin, centred in the band) and the same size (12% of the poster width).
- The band text uses one fixed face (DM Mono) at one fixed size, so the band looks identical on every poster (proposed: Em to confirm).
- Logo and band text come in exactly two versions: ink #2A3590 for light posters, paper #FFF4E2 for dark posters, whichever reads better on that poster's background (at least 4.5:1 contrast). If neither reads, the band gets a soft wash of the poster's own background behind it.
- There are no rules, boxes, or logos of the data providers unless their licence requires them.

## 4a. Poster numbers (Em, 15 Dec 2026)
- Each poster's number is a whole number taken from its own data, for example No. 52 for the salmon tree (52 Conservation Units on the tree).
- No two posters share a number. Check the list below and posters.json before choosing one.
- The number is printed by the build script from the data, like every other number.
- The poster page gives a one-line key, for example "52: the Conservation Units on the tree" (field `number_note` in posters.json).
- The site sorts by release date, not number. URLs use the slug (posters/salmon-tree/), never the number.
- Numbers in use: 52 The Salmon Tree (Conservation Units); 77 The snow line (metres the snow line has risen); 12 lighthouse poster (lightstations, reserved).

## 4b. Reuse terms and downloads (Em, 15 Dec 2026)
- Every poster is licensed CC BY-NC 4.0: anyone may share or adapt it with credit ("Emma Branch, undercurrent.ink"), but not for commercial use. Em keeps all print and commercial rights.
- The data keeps its own licence; the poster page credits it separately.
- Only use data whose licence allows commercial use (for example OGL-BC, OGL-Canada, CC BY, CC0, ECCC End-use Licence), so prints stay possible. Data that is non-commercial only (CC BY-NC) needs Em's OK first.
- The poster page offers a free download (3000 × 4000 px JPEG) for personal use under the licence. Prints are added per poster when Em decides to sell them.
- Each poster page also carries a link-preview image (1200 × 630), made by the site build.

## 5. No collisions (automatic check, must pass)
- Every element is tagged in the SVG with a role: title, label, key, mark, drawing, or colophon. A script measures the bounding boxes, and where needed the real outlines, and fails the build if:
  - any text touches any other text, mark, line, or drawing (minimum gap 0.4% of the width)
  - any mark touches another mark, unless touching is part of the encoding (for example stacked bars)
  - anything other than background or bleed crosses the margin or enters the colophon band
  - any text is clipped or runs off the poster
- Labels that can't fit are moved with a leader line, never shrunk below the minimum size or left overlapping.
- After the script passes, a person checks a 100% crop of every corner and every dense area.

## 6. Density: full but calm
- **Not too empty:** after the margins, no empty patch may be larger than 12% of the poster area. The only exception is one deliberate breathing space around the title. The script checks this with a 12 × 16 grid of cells.
- **Not too busy:**
  - At most two visual encodings beyond position, for example colour and size.
  - At most seven colours that carry meaning.
  - At most five callouts or annotations.
  - At most three levels of text: title, labels, and colophon.
- When in doubt, remove something.

## 7. Easy to understand
- **10-second test:** someone new should be able to say what the poster is about from the title and subtitle alone.
- **Key:** every encoding is explained in a small key on the poster itself, in plain words, with units.
- **Callouts:** one to three that point out the most interesting real findings. They are factual, with no drama.
- **Colour:** when colour carries meaning, the palette must be colourblind-safe (checked with a deuteranopia and protanopia simulation), or a second cue such as shape or label carries the same information.
- **Contrast:** all text has at least 4.5:1 contrast against what is directly behind it.

## 8. Data and honesty
- Real data only: no made-up, synthetic, or illustrative values. Every mark comes from the data.
- The source and licence are checked before building. The data credit is copied exactly. The poster page also gets a "How to read it" note and a short methods note.
- Numbers printed on the poster are generated by the build script from the data, never typed in by hand.
- Scales and baselines must not exaggerate. If an axis is logarithmic or cut, the key says so.

## 9. Build and review routine
- Each poster lives in its own folder: `posters/<slug>/` with `build.py`, `data/` (or a download script if the licence forbids redistribution), `checks.py`, and `out/`.
- Order of work:
  1. Build.
  2. Run the automatic checks (collisions, margins, density, contrast, and text size).
  3. Make a contact sheet at full size, at 1080 px wide, and at gallery-card size.
  4. Check it closely.
  5. Send it to Em.
- A poster is final only when Em says so. After that, its number, title, and URL never change.
