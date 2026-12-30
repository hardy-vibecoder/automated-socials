# Aangan Studio — Automated Socials & Editorial Engine

Lightweight, low-cost automated Instagram and Facebook content engine for **Aangan Studio** (`https://aangan-seven.vercel.app/`), featuring a multi-agent research/critic loop, a Canva-like layered photo & typography studio, 2026 IG/FB algorithm compliance, and strict human-in-the-loop approval — with zero emojis in UI chrome or default copy.

## Repository Structure

```text
config/brand.json                  # Brand tokens, colors, fonts, tone, IST schedule
strategy/brand_ideas.md            # 8 signature Traveller-magazine editorial series
strategy/research_facts.json       # Verified 2025-2026 urban India housing/rental stats
strategy/algorithm_rules.json      # 2026 IG/FB ranking weights & Dec 2026 AI-label rules
strategy/adaptive_weights.json     # Machine-readable pillar/archetype weights (auto-adapted)
strategy/consistency_bible.md      # 3-column grid rhythm, film grading, word budgets, safe zones
analytics/playbook.md              # Editorial rules updated weekly by insights.py
analytics/insights.csv             # Post performance log (reach, likes, saves, shares, comments)
content/queue/*.json               # Critic-reviewed drafts (status: draft | approved | published)
assets/raw/                        # 10 real Aangan Studio balcony photographs + manifest.json
assets/rendered/                   # Rendered 4:5 (1080x1350) and 9:16 (1080x1920) PNGs
studio/renderer.py                 # Deterministic layered Chromium compositor (7 archetypes)
studio/index.html                  # Interactive Canva-like browser editor (pan, zoom, grade, pins)
scripts/agents/researcher.py       # Research & ideation agent (facts + algo + adaptive weights)
scripts/agents/art_director.py     # Copywriter & design_spec builder (optional Gemini API)
scripts/agents/critic.py           # 7-rubric editorial, design, factual & AI-label critic
scripts/loop.py                    # Closed-loop orchestrator (Research -> Art -> Critic -> Render)
scripts/publish.py                 # Official Meta Graph API publisher (--dry-run default)
scripts/insights.py                # Weekly Meta insights + weighted KPI adaptation loop
docs/vercel-portal-blueprint.md    # Password-protected Vercel approval portal architecture
.github/workflows/                 # generate.yml, publish.yml, insights.yml
```

## Quick Commands

```bash
# Run full 5-piece editorial pilot batch (uses real photos in assets/raw/)
python3 scripts/loop.py --batch weekly-pilot

# Generate a single post with Gemini copy (when GEMINI_API_KEY is set)
python3 scripts/loop.py --pillar "Urban Dispatch" --aspect-ratio "4:5" --use-gemini

# Re-render any edited Canva-like design_spec JSON
python3 scripts/loop.py --render-spec content/queue/pilot-02-portable-plate.json

# Open the interactive Canva-like editor locally in a browser
# Open studio/index.html via any static file server (e.g., python3 -m http.server 8000)

# Validate publishing queue safely
python3 scripts/publish.py --dry-run

# Recompute adaptive weights from analytics/insights.csv
python3 scripts/insights.py --recompute-only
```

## Reusable Skills Saved
- `aangan-editorial-design`: Traveller-magazine palette, typography, 6-template rotation, grading, safe zones.
- `aangan-social-growth`: 2026 IG/FB algorithms (sends/saves, originality, AI labels for Higgsfield Reels), Tier 1 urban storytelling, weekly adaptation loop.

## Required GitHub Secrets
- `GEMINI_API_KEY` — Automated copywriting & revision rounds.
- `META_ACCESS_TOKEN` — Long-lived Meta Graph API token.
- `INSTAGRAM_BUSINESS_ACCOUNT_ID` — Instagram Business Account ID.
- `FACEBOOK_PAGE_ID` — Facebook Page ID.
- `PUBLIC_MEDIA_BASE_URL` — Public HTTPS base URL for `assets/rendered/`.

Next step once Vercel is connected: build and deploy the password-protected **Approval Portal** outlined in [vercel-portal-blueprint.md](docs/vercel-portal-blueprint.md).
