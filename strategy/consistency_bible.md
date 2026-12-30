# Aangan Studio — Visual & Editorial Consistency Bible

Every post, carousel, story, and reel cover passes through this consistency contract before entering the human approval queue.

## 1. Visual Identity Locks
- **Palette**: Only Aangan tokens (`#183D32` Forest, `#112D25` Forest Dark, `#F7F5EF` Ivory, `#E8E1D5` Sand, `#D8D1C4` Stone, `#8E5A42` Terracotta, `#A5B39B` Sage, `#111714` Obsidian, `#252822` Charcoal, `#4E534A` Muted).
- **Fonts**: `Cormorant Garamond` for display/headlines/numerals; `DM Sans` for kickers, metadata, body copy, and source lines.
- **Hairline Grammar**: `1px` structural borders and section dividers — never drop-shadowed SaaS cards, rounded pill buttons, or loud neon gradients.
- **Zero Emojis**: Strictly prohibited in rendered graphics, UI chrome, and default captions.

## 2. Instagram 3-Column Grid Rhythm
Never post three identical visual weights in a row. Rotate intentionally:
- **Column A (Light Paper)**: `ivory` or `sand` background (`data_dispatch`, `split_editorial`).
- **Column B (Full-Bleed Warm)**: Daylight/golden-hour photo `cover` or `material_plate`.
- **Column C (Deep / Moody)**: `forest` background or blue-hour `reel_cover`.

## 3. Photography Grading Standard
All photos edited in `studio/` share a unified warm architectural film grade:
- Brightness: `94%–106%`
- Contrast: `104%–114%`
- Saturation: `88%–102%` (quiet muted greens and warm wood, never oversaturated HDR)
- Warmth overlay: subtle `+4%` to `+10%` amber patina for afternoon shots
- Film grain: subtle `0.04–0.07` texture overlay so digital and real photos feel printed on matte stock

## 4. Word Budgets & Safe Zones
- **Cover Headline**: Max 16 words (ideally 7–13 words with 1–3 words in *italic*).
- **Subline**: Max 28 words.
- **Caption**: 1 sharp opening hook line (optimized for truncation + IG SEO), 2 short paragraphs max, subtle save/send close, 3–5 topic hashtags.
- **9:16 Safe Zones**: Keep essential headlines/CTAs out of the top `200px` (handle/close UI), bottom `300px` (caption/audio/reply bar), and right `110px` (Reel action rail).

## 5. Quality Gate
Every generated draft must pass `scripts/agents/critic.py` with score **>= 80/100** (and zero compliance blockers) before it reaches `content/queue/` for human approval on the Vercel portal.
