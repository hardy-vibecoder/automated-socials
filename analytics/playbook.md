# Aangan Studio Content Playbook

This playbook guides automated caption generation, hook writing, and visual template selection. It is updated weekly by `scripts/insights.py` using performance data from `/analytics/insights.csv`.

## Editorial Direction
- Position Aangan Studio like a collectible travel and architecture magazine for Tier 1 Indian apartments.
- Frame the balcony as the most overlooked 50 sq. ft. of real estate in the city.
- Emphasize **portable, renter-friendly installation**: pieces that move effortlessly from one apartment to the next.
- Keep copy calm, tactile, and understated. Zero emojis anywhere.

## High-Performing Hook Archetypes (Pilot Baseline)
1. **The Urban Statistic**: Open with a sharp, verifiable observation about Indian city living (e.g., apartment ownership vs. rental mobility, square-footage cost in Mumbai/Bengaluru, monsoon usability), then transition naturally into modular balcony design.
2. **The Portable Luxury Angle**: Contrast expensive permanent renovations with curated teak decking, linen seating, and planter systems you can pack up on moving day.
3. **The 50 Sq. Ft. Challenge**: Invite readers to measure their own balcony, share a morning light photo, or pick between two textures (teak vs. terracotta).
4. **The Surreal Evening Escape**: Sensory Traveller-magazine copy describing light, breeze, brass lantern warmth, and rain on concrete.

## Visual Rules
- Primary canvas: Ivory `#F7F5EF` or Deep Forest `#183D32`.
- Accent lines and kickers: Terracotta `#8E5A42` or Sage `#A5B39B`.
- Typography: `Cormorant Garamond` for headlines/pull quotes, `DM Sans` for metadata, kickers, and body notes.
- Aspect ratios: `4:5` (`1080x1350`) for feed editorials, `9:16` (`1080x1920`) for Stories and Reel cover frames.

## Reels Production Note (Higgsfield & ElevenLabs)
- Generate atmospheric slow-pan balcony motion clips in **Higgsfield** (golden hour breeze, coffee steam, rain on teak).
- If Higgsfield's built-in audio covers ambient sound cleanly (wind, distant city hum, birds), skip ElevenLabs to keep costs low.
- Use **ElevenLabs** only for calm, editorial voiceover narration on data-led story reels.

## Weekly Learnings Log
- *Baseline initialized.* Run `scripts/insights.py` after the first week of live Meta Graph API data to append measured top hooks, save rates, and best posting windows.
