#!/usr/bin/env python3
"""
Aangan Studio — Art Director & Copywriter Agent.

Turns a Research Brief into:
- Editorial caption, alt text, hashtags, CTA
- A full Canva-like editable design_spec JSON (photo grading, focal point,
  layout archetype, typography hierarchy, callout pins) ready for studio/renderer.py
  and interactive editing in studio/index.html.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

TEMPLATES_BY_PILLAR: Dict[str, Dict[str, Any]] = {
    "Urban Dispatch": {
        "kicker": "ISSUE 01 / URBAN DISPATCH",
        "eyebrow": "INDIAN RENTAL INDEX",
        "theme": "ivory",
        "cta": "Send to a flatmate before your next lease.",
        "hashtags": [
            "#AanganStudio",
            "#BalconyDesignIndia",
            "#RentalLivingIndia",
            "#Tier1Apartments",
        ],
    },
    "Portable Design System": {
        "kicker": "ISSUE 02 / ANATOMY",
        "eyebrow": "ZERO-DRILL MODULAR KIT",
        "theme": "sand",
        "headline": "A retreat that *packs cleanly* on moving day.",
        "subline": "Four modular layers installed in one afternoon — zero permanent drilling, zero lost security deposit.",
        "cta": "Save for your next move.",
        "hashtags": [
            "#AanganStudio",
            "#PortableInteriors",
            "#BalconyMakeover",
            "#ModularLiving",
        ],
        "callout_pins": [
            {"num": "01", "x": 34, "y": 82, "side": "right", "label": "Interlocking Teak Deck", "note": "Clicks flat, lifts cleanly"},
            {"num": "02", "x": 76, "y": 64, "side": "left", "label": "Washable Linen Sofa", "note": "Weather-ready slipcovers"},
            {"num": "03", "x": 49, "y": 64, "side": "left", "label": "Terracotta Vessels", "note": "Lightweight drainage trays"},
            {"num": "04", "x": 71, "y": 28, "side": "left", "label": "Warm Brass Sconce", "note": "Clamp / plug-in evening glow"},
        ],
    },
    "50 Sq. Ft. Challenge": {
        "kicker": "ISSUE 03 / CHALLENGE",
        "eyebrow": "THE 50 SQ. FT. EDIT",
        "theme": "forest",
        "badge": "READER CHALLENGE",
        "headline": "Even a narrow balcony holds *two good chairs* and calm.",
        "subline": "Measure your balcony tonight. Fold-away cane seating, herb pots off the floor, and a jute runner turn four feet wide into a morning room.",
        "cta": "DM your before photo for our edit.",
        "hashtags": [
            "#AanganStudio",
            "#50SqFtBalcony",
            "#SmallBalconyIndia",
            "#CompactLuxury",
        ],
    },
    "Before & After Editorial": {
        "kicker": "ISSUE 04 / PORTABILITY",
        "eyebrow": "SAME KIT, TWO ADDRESSES",
        "theme": "ivory",
        "headline": "Why stop at *one lease* when your balcony travels?",
        "subline": "Aangan modules reconfigure from a compact 50 sq. ft. city corridor to a wide corner terrace without starting from zero.",
        "cta": "Save if you plan to move in 2027.",
        "left_label": "CONFIG A / NARROW CORRIDOR",
        "right_label": "CONFIG B / CORNER LOUNGE",
        "hashtags": [
            "#AanganStudio",
            "#LeaseProofDesign",
            "#BalconyTransformation",
            "#UrbanIndiaHomes",
        ],
    },
    "Evening Light Reel": {
        "kicker": "ISSUE 05 / BLUE HOUR",
        "eyebrow": "HIGGSFIELD MOTION STUDY",
        "badge": "REEL / 00:18",
        "theme": "photo_bleed",
        "headline": "The city slows down *six floors up.*",
        "subline": "Fluted teak, brass lanterns, and a breeze you do not have to leave home for. Modular lighting designed for Indian evenings.",
        "cta": "Watch with sound on.",
        "hashtags": [
            "#AanganStudio",
            "#EveningBalcony",
            "#MumbaiApartments",
            "#ArchitecturalCalm",
        ],
    },
    "Weekend Coffee Ritual": {
        "kicker": "ISSUE 06 / SATURDAY",
        "eyebrow": "SLOW MORNING SERIES",
        "theme": "photo_bleed",
        "headline": "Somewhere between *filter coffee* and the morning rush.",
        "subline": "Cane, travertine, and dappled leaf shadow — fifty square feet reserved strictly for quiet.",
        "cta": "Save for Sunday morning.",
        "hashtags": [
            "#AanganStudio",
            "#BalconyCoffeeCorner",
            "#SlowLivingIndia",
            "#QuietLuxury",
        ],
    },
    "Ask Aangan Story Series": {
        "kicker": "SUNDAY CLINIC / STORY",
        "eyebrow": "PICK YOUR TEXTURE",
        "theme": "photo_bleed",
        "headline": "For your morning corner, *which finish* stays calmest?",
        "subline": "Vote below — tomorrow's dispatch breaks down maintenance for Mumbai humidity and Bengaluru rain.",
        "poll_a": "Teak Slats + Linen",
        "poll_b": "Terracotta + Cane",
        "cta": "Reply BALCONY for the layout sheet.",
        "hashtags": [
            "#AanganStudio",
            "#BalconyClinic",
            "#InteriorMaterials",
            "#IndianHomes",
        ],
    },
}


def _call_gemini_copy(brief: Dict[str, Any], revision_notes: Optional[List[str]] = None) -> Optional[Dict[str, Any]]:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    import requests
    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    notes_block = "\n".join(f"- {n}" for n in (revision_notes or []))
    prompt = f"""
You are the Art Director & Senior Copywriter for Aangan Studio (@aanganstudio), an editorial Traveller-magazine style balcony decor brand for Tier 1 Indian apartments.
Positioning: Modular, zero-drill, portable balcony makeovers around 50 sq. ft. that move from lease to lease.
Rules: ZERO emojis. Calm Conde Nast Traveller / Architectural Digest India tone. No sales hype, no exclamation spam.

Brief JSON:
{json.dumps(brief, indent=2)}

{f'Revision requests from Critic Agent:\n{notes_block}' if notes_block else ''}

Return STRICT JSON with keys:
- "headline" (max 15 words, wrap 1-3 key words in *asterisks* for italic display)
- "subline" (max 26 words)
- "caption" (2-3 short editorial paragraphs, clear topic keywords for IG SEO, subtle save/send close)
- "alt_text" (descriptive accessibility text)
- "cta" (short understated closing line)
- "hashtags" (3 to 5 clean hashtags)
"""
    resp = requests.post(
        url,
        params={"key": api_key},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        },
        timeout=45,
    )
    resp.raise_for_status()
    return json.loads(resp.json()["candidates"][0]["content"]["parts"][0]["text"])


def create_draft(
    brief: Dict[str, Any],
    revision_notes: Optional[List[str]] = None,
    use_gemini: bool = True,
) -> Dict[str, Any]:
    pillar = brief["pillar"]
    aspect_ratio = brief["aspect_ratio"]
    archetype = brief["archetype"]
    fact = brief.get("fact") or {}
    photo_meta = brief.get("photo") or {}
    tpl = dict(TEMPLATES_BY_PILLAR.get(pillar, TEMPLATES_BY_PILLAR["Weekend Coffee Ritual"]))

    # Ground headline & copy cleanly in verified fact for Urban Dispatch
    if pillar == "Urban Dispatch" and fact:
        headline = "Most urban renters inherit a *blank balcony* waiting to be reclaimed."
        subline = fact["detail"].split(" — ")[0] + " — portable teak and linen travel when your lease ends."
        stat = fact["stat"]
        stat_label = fact["headline"]
        source = fact["source"]
        caption = (
            f"{fact['detail']}\n\n"
            f"{fact['aangan_bridge']}\n\n"
            f"Source: {fact['source']}.\n"
            f"Send this to someone renewing a lease in Mumbai, Bengaluru, Delhi NCR, or Pune."
        )
    else:
        headline = tpl.get("headline", "Fifty square feet of *quiet retreat*, built to move.")
        subline = tpl.get("subline", "Modular balcony living engineered for Indian apartments.")
        stat = fact.get("stat", "50") if archetype == "data_dispatch" else ""
        stat_label = fact.get("headline", "") if archetype == "data_dispatch" else ""
        source = fact.get("source", "") if archetype == "data_dispatch" else ""
        caption = (
            f"{headline.replace('*', '')}\n\n"
            f"{subline}\n\n"
            "Every Aangan piece is curated for compact Tier 1 balconies — installed cleanly in a day and ready to travel to your next address.\n\n"
            f"{tpl.get('cta', 'Save this dispatch.')}"
        )

    cta = tpl.get("cta", "Save this dispatch.")
    hashtags = tpl.get("hashtags", ["#AanganStudio", "#BalconyLivingIndia", "#PortableInteriors"])
    alt_text = (
        f"Aangan Studio editorial {archetype.replace('_', ' ')} showing "
        f"{', '.join(photo_meta.get('subjects', ['styled Indian apartment balcony'])[:3])}."
    )

    if use_gemini:
        ai_copy = _call_gemini_copy(brief, revision_notes=revision_notes)
        if ai_copy:
            headline = ai_copy.get("headline", headline)
            subline = ai_copy.get("subline", subline)
            caption = ai_copy.get("caption", caption)
            alt_text = ai_copy.get("alt_text", alt_text)
            cta = ai_copy.get("cta", cta)
            hashtags = ai_copy.get("hashtags", hashtags)

    # Apply critic revision guardrails automatically even in offline/fallback mode
    if revision_notes:
        joined = " ".join(revision_notes).lower()
        if "hashtag" in joined:
            hashtags = hashtags[:4]
        if "headline" in joined:
            words = headline.split()
            headline = " ".join(words[:14])

    focal = photo_meta.get("default_focal", {"x": 50, "y": 50})
    photo_spec = {
        "src": photo_meta.get("file", "assets/raw/hero-balcony.jpg"),
        "focal_x": focal["x"],
        "focal_y": focal["y"],
        "zoom": 1.04 if archetype == "cover" else 1.0,
        "brightness": 98 if archetype in ("cover", "reel_cover", "story_poll") else 101,
        "contrast": 106,
        "saturation": 94,
        "warmth": 2 if "twilight" in photo_meta.get("mood", "") else 6,
        "vignette": 0.34 if archetype in ("cover", "reel_cover", "story_poll") else 0.18,
        "grain": 0.055,
        "scrim_opacity": 0.68 if archetype == "reel_cover" else 0.62,
    }

    secondary_photo = (
        {"src": "assets/raw/hero-balcony.jpg"}
        if archetype == "before_after"
        else None
    )

    design_spec: Dict[str, Any] = {
        "aspect_ratio": aspect_ratio,
        "archetype": archetype,
        "theme": tpl.get("theme", "ivory"),
        "show_frame": archetype in ("cover", "data_dispatch", "before_after"),
        "show_safe_zones": False,
        "photo": photo_spec,
        "secondary_photo": secondary_photo,
        "text": {
            "brand_name": "AANGAN STUDIO",
            "kicker": tpl.get("kicker", f"DISPATCH / {pillar.upper()}"),
            "eyebrow": tpl.get("eyebrow", "PORTABLE BALCONY ARCHITECTURE"),
            "headline": headline,
            "subline": subline,
            "stat": stat,
            "stat_label": stat_label,
            "source": source,
            "badge": tpl.get("badge", ""),
            "cta": cta,
            "folio": "@aanganstudio",
            "poll_a": tpl.get("poll_a", "Teak Slats + Linen"),
            "poll_b": tpl.get("poll_b", "Terracotta + Cane"),
            "left_label": tpl.get("left_label", "CONFIG A / NARROW"),
            "right_label": tpl.get("right_label", "CONFIG B / LOUNGE"),
            "offset_y": -220 if archetype == "story_poll" else 0,
            "headline_scale": 1.0,
        },
        "callout_pins": tpl.get("callout_pins", []),
    }

    return {
        "pillar": pillar,
        "aspect_ratio": aspect_ratio,
        "archetype": archetype,
        "caption": caption,
        "alt_text": alt_text,
        "hashtags": hashtags,
        "ai_disclosure_required": bool(brief.get("ai_disclosure_required")),
        "source_citation": fact.get("source") if pillar == "Urban Dispatch" else None,
        "reels_pipeline": brief.get("reels_pipeline"),
        "design_spec": design_spec,
        "platforms": ["instagram", "facebook"],
    }
