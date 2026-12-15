# Undercurrent: design rules (draft, 14 Dec 2026)

Undercurrent is the hidden data art gallery behind the little door on the Source to Sea site. These rules keep it beautiful as it grows. If a change breaks a rule, the change is wrong, not the rule. Any change to a rule needs Em's sign-off.

## 1. The feeling
- Lush, calm, and generous, like marbled endpapers or a river seen from above. It should feel rich, not busy.
- No tattoo or flash-sheet style anywhere: no bold ink outlines, no dotwork motifs, no flat cartoon fills. The door is the only S2S-style object, and it lives on the S2S side.
- When in doubt, choose fewer elements, done better.

## 2. Canvas and colour (homepage, palette B "Marbled")
- Background: warm paper, a radial gradient from #FFF4E2 (centre) to #F3D9C2 (edges), with a fine paper grain at 8 to 10% opacity. No pure white or pure black backgrounds.
- The river fills the screen edge to edge. Negative space appears only where the current naturally pulls away, never as empty margins.
- Each theme owns one ink family (main, light, deep) and keeps it forever:
  - Snow and ice: ultramarine #2B59C3 / #5E9BFF / #1B2F8F
  - Water: teal #00A6A6 / #38D6C4 / #0B7A75
  - Wildlife: saffron #F4A300 / #FFC93C / #E76F00
  - Health: rose #E5205E / #FF6F91 / #C2185B
  - Land: emerald #2E9E44 / #7CC242 / #1B6B37
- A new theme gets a new jewel ink, checked against its neighbours so adjacent bands always differ in hue. Never grey, brown, or black as a theme ink.
- Ink is ballpoint blue #2A3590 for all text, the title, labels, and drawings (Em, 14 Dec 2026). Never pure black.

## 3. The strands
- About 1,000 strands at 1440 px wide; scale the count with screen width so density stays the same.
- Stroke widths come only from this set: 0.5, 0.6, 0.8, 1.0, 1.4, 2.2 px. Opacity is between 0.35 and 0.85, with multiply blending.
- Strands are smooth curves with no kinks, loops, or sharp corners. Themes braid but never swap order inside the main channel.
- The river shape (source, narrows, delta) stays fixed. New posters add strands and cards; they don't redraw the river.

## 4. Poster cards
- Every card is portrait, 3:4, the same size within a view, with a 3 px corner radius, a soft shadow, and a tilt of no more than 3 degrees.
- Cards sit on their own theme's current. Spacing is strict:
  - No card touches or overlaps another card, a label, the title, or the screen edge (minimum 16 px gap).
  - Captions never collide with strands' bright highlights or other text. Each caption gets a soft paper halo.
- Upcoming posters appear as "soon" ghost cards: translucent paper, theme-coloured outline, and a dashed inner frame. Remove them if they look cluttered; they're optional.
- Real posters show the actual poster artwork, never a mock-up or placeholder art.

## 5. Typography and drawings
- Title and poster names: Em's own handwriting (three versions of each letter, picked at random). Labels: one quiet sans.
- Drawings (the door, icons, doodles) are loose blue ballpoint sketches: overlapping strokes, hatching, scribble shading, never clean vector shapes. Colour appears only as the rainbow strands.
- One display face for the title and poster names, plus one quiet face for labels. Two families at most.
- Title: one line, large, in the open space above the narrows. Nothing else in that space.
- Theme labels: small caps, letter-spaced, rotated vertically at the left edge, at 85% opacity.
- Canadian spelling, no em dashes, Oxford commas. Understated words: no hype.

- Sentence case for all site text and poster titles: capitalise only the first word and proper nouns, never title case (Em, 15 Dec 2026). The name is always lowercase "undercurrent.ink".

## 6. Motion
- Strands drift slowly (one full cycle is 20 seconds or more). Nothing flashes, bounces, or auto-plays sound.
- Hovering over a card brightens its theme's strands and dims the others to about 40%. On phones, the first tap does the same and the second opens the poster.
- Respect "prefers-reduced-motion": everything still, with hover highlights only.

## 7. Poster pages
- Each page takes its background, palette, and fonts from its own poster, so every room feels different. The shared parts are only the small "back to the river" link and the credit line.
- Every page has: the poster (zoomable), a short "How to read it" note, the data source with its licence and credit, a "data as of" date, and "Emma Branch" as the author.
- Real data only: no made-up or synthetic values. Data credits are copied exactly as each source requires.

## 8. Quality gate (every change, before Em previews)
- Render at 1440, 1024, and 390 px wide (phone) and check each screenshot closely for overlaps, clipped text, cards off-screen, broken curves, and odd gaps.
- Check that text contrast against the paper is at least 4.5:1, and that colour is never the only way to tell themes apart (the labels and the hover state carry the theme too).
- Keep the page fast: the strands are drawn once to a canvas or a pre-rendered SVG, and poster images are compressed (WebP, under 300 KB for the thumbnail).
- Published URLs never change once live.
