# Aanganस — Visual & Editorial Consistency Bible (22 Archetypes)

Every post, carousel, story, and reel cover passes through this consistency contract before entering the queue.

## 1. Visual Identity Locks
- **Brand**: `Aanganस` · Instagram `@aangans.com_` · Facebook `Aangans.com`
- **Palette**: Only Aanganस tokens (`#183D32` Forest, `#112D25` Forest Dark, `#F7F5EF` Ivory, `#E8E1D5` Sand, `#D8D1C4` Stone, `#8E5A42` Terracotta, `#A5B39B` Sage, `#111714` Obsidian, `#252822` Charcoal, `#4E534A` Muted).
- **Fonts**: `Cormorant Garamond` (display/italic emphasis), `DM Sans` + `Noto Sans Devanagari` (metadata, Hindi character `स`, kickers, source lines).
- **2x Retina Export**: `2160×2700` (`4:5`) and `2160×3840` (`9:16`) PNG + crisp 4:4:4 `.jpg` sibling, with film grain strictly **behind** typography.
- **Zero Emojis**: Strictly prohibited in rendered graphics, UI chrome, and default captions.

## 2. All 22 Rotating Layout Archetypes (Never Repeat Within 8 Posts)
Core 7: `cover`, `split_editorial`, `data_dispatch`, `material_plate`, `before_after`, `story_poll`, `reel_cover`.
Extended 15:
1. `masthead_frame` — Kinfolk/Cereal thick matte frame around hero photo
2. `diptych_vertical` — Tall photo strip + vertical issue-spine editorial column
3. `quote_monolith` — Pure typographic manifesto poster with thumbnail swatch
4. `checklist_index` — Save-worthy numbered `01–04` guide with banner photo
5. `arch_window` — Signature Aanganस courtyard arch mask framing the balcony
6. `mosaic_triptych` — 3-image editorial moodboard collage
7. `swatch_palette` — AD India material board with hex chips
8. `postcard_dispatch` — Condé Nast airmail postcard with city coordinates & stamp box
9. `floorplan_diagram` — Architectural SVG top-down 50 sq. ft. schematic
10. `magazine_toc` — Monocle/AD Table of Contents with giant issue numeral
11. `polaroid_stack` — Two offset angled archival prints on Sand paper
12. `timeline_strip` — Morning -> Breeze -> Brass Glow 3-band story strip
13. `editorial_qa` — Reader Clinic oversized `Q.` / `A.` layout
14. `comparison_ledger` — Two-column ledger (`Permanent Build` vs `Aanganस Kit`)
15. `story_editorial_list` — 9:16 Story glass card holding 3 crisp tips (non-poll Highlight)

## 3. Shuffle & Anti-Repetition Rule
- `scripts/agents/researcher.py` excludes the **last 8 archetypes** and **recently used photos** before picking randomly weighted by `strategy/adaptive_weights.json`.
- Alternate visual weight across a 3-column grid: Light Paper (`ivory`/`sand`) -> Full-Bleed / Arch Photo -> Deep Forest / Dusk Blue-Hour.

## 4. AI Disclosure Rule (Dec 2, 2026 Mandate)
- Real photos from `aangan-seven.vercel.app` (`assets/raw/*.jpg` without `gen-` prefix): `ai_disclosure_required: false`.
- Bespoke generated photos (`assets/raw/gen-*.jpg`) and Higgsfield motion Reels: automatically flagged `ai_disclosure_required: true`.
