#!/usr/bin/env python3
"""
Aanganस — Research & Strategy Agent.

Selects high-leverage content briefs by combining:
- Verified Indian urban housing facts (strategy/research_facts.json)
- 2026 IG/FB algorithm rules (strategy/algorithm_rules.json)
- Adaptive performance weights (strategy/adaptive_weights.json)
- Full 19-photo catalog (10 real website photos + 9 bespoke city scenes)
- Anti-repetition shuffle across ALL 22 editorial archetypes
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent.parent

FEED_ARCHETYPES = [
    "cover",
    "split_editorial",
    "data_dispatch",
    "material_plate",
    "before_after",
    "masthead_frame",
    "diptych_vertical",
    "quote_monolith",
    "checklist_index",
    "arch_window",
    "mosaic_triptych",
    "swatch_palette",
    "postcard_dispatch",
    "floorplan_diagram",
    "magazine_toc",
    "polaroid_stack",
    "timeline_strip",
    "editorial_qa",
    "comparison_ledger",
]

STORY_ARCHETYPES = ["story_poll", "story_editorial_list"]


def _load(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def pick_photo(
    manifest: Dict[str, Any],
    archetype: str,
    aspect_ratio: str,
    preferred_file: Optional[str] = None,
    recent_photos: Optional[List[str]] = None,
) -> Dict[str, Any]:
    assets = manifest.get("assets", [])
    if preferred_file:
        for asset in assets:
            if asset["file"] == preferred_file:
                return asset

    recent_set = set(recent_photos or [])
    fresh_assets = [a for a in assets if a["file"] not in recent_set] or assets
    candidates = [a for a in fresh_assets if archetype in a.get("best_archetypes", [])]
    if aspect_ratio == "9:16":
        portrait_first = [a for a in candidates if a.get("orientation") == "portrait"]
        if portrait_first:
            candidates = portrait_first
    if not candidates:
        candidates = fresh_assets
    return random.choice(candidates) if candidates else {}


def choose_shuffled_archetype(
    aspect_ratio: str,
    weights: Dict[str, Any],
    recent_archetypes: List[str],
    is_reel: bool = False,
) -> str:
    if is_reel:
        return "reel_cover"
    pool = STORY_ARCHETYPES if aspect_ratio == "9:16" else FEED_ARCHETYPES
    recent_window = set(recent_archetypes[-8:])
    fresh = [a for a in pool if a not in recent_window]
    if not fresh:
        recent_window = set(recent_archetypes[-3:])
        fresh = [a for a in pool if a not in recent_window] or list(pool)

    arch_w = weights.get("archetype_weights", {})
    w_list = [max(0.2, float(arch_w.get(a, 1.0))) for a in fresh]
    return random.choices(fresh, weights=w_list, k=1)[0]


def build_brief(
    pillar: str,
    aspect_ratio: str = "4:5",
    archetype: Optional[str] = None,
    fact_id: Optional[str] = None,
    photo_file: Optional[str] = None,
    recent_archetypes: Optional[List[str]] = None,
    recent_photos: Optional[List[str]] = None,
) -> Dict[str, Any]:
    facts_data = _load(ROOT / "strategy" / "research_facts.json")
    algo_rules = _load(ROOT / "strategy" / "algorithm_rules.json")
    weights = _load(ROOT / "strategy" / "adaptive_weights.json")
    manifest = _load(ROOT / "assets" / "raw" / "manifest.json")

    facts = facts_data.get("facts", [])
    chosen_fact = None
    if fact_id:
        chosen_fact = next((f for f in facts if f["id"] == fact_id), None)
    if not chosen_fact:
        matching = [f for f in facts if f.get("recommended_pillar") == pillar]
        chosen_fact = random.choice(matching) if matching else (random.choice(facts) if facts else None)

    recent_archetypes = recent_archetypes or []
    is_reel = pillar == "Evening Light Reel" and aspect_ratio == "9:16"
    chosen_arch = archetype or choose_shuffled_archetype(
        aspect_ratio=aspect_ratio,
        weights=weights,
        recent_archetypes=recent_archetypes,
        is_reel=is_reel,
    )

    photo = pick_photo(
        manifest,
        chosen_arch,
        aspect_ratio,
        preferred_file=photo_file,
        recent_photos=recent_photos,
    )
    is_ai_asset = bool(photo.get("ai_generated", False))
    is_ai_reel = chosen_arch == "reel_cover" or pillar == "Evening Light Reel"
    ai_disclosure_required = is_ai_reel or is_ai_asset

    return {
        "pillar": pillar,
        "aspect_ratio": aspect_ratio,
        "archetype": chosen_arch,
        "fact": chosen_fact,
        "photo": photo,
        "ai_disclosure_required": ai_disclosure_required,
        "adaptive_weight_pillar": weights.get("pillar_weights", {}).get(pillar, 1.0),
        "adaptive_weight_archetype": weights.get("archetype_weights", {}).get(chosen_arch, 1.0),
        "algorithm_goal": (
            "non-follower discovery + 50% retention + seamless loop"
            if is_ai_reel
            else "sends per reach (DM shares) + saves"
        ),
        "algorithm_notes": [
            algo_rules["instagram"]["compliance"]["ai_label_note"]
            if ai_disclosure_required
            else "Original Aanganस photography composite (April 2026 originality compliant).",
            "Frame 1 carries readable editorial hook for Facebook silent viewing (85%+ muted).",
        ],
        "reels_pipeline": (
            {
                "video_tool": "Higgsfield",
                "duration_seconds": 18,
                "audio_strategy": "Use Higgsfield native ambient audio (evening breeze, distant city hum, subtle rustling palm leaves). Skip ElevenLabs unless spoken narration is added.",
                "ai_label": "REQUIRED — tag AI-generated motion clip in Meta publisher before posting.",
                "storyboard": [
                    "0-3s: Slow push-in across fluted teak and glowing brass lanterns (hook text on frame 1).",
                    "3-10s: Gentle breeze moves palm fronds; twilight skyline lights shimmer.",
                    "10-15s: Subtle pan to travertine table and ivory modular sofa.",
                    "15-18s: Hold serene dusk frame matching opening exposure for seamless loop.",
                ],
                "higgsfield_prompt": (
                    "Slow architectural dolly-in across a luxury Indian high-rise apartment balcony at blue hour. "
                    "Fluted teak wall, warm cove lighting, glowing brass floor lanterns, travertine coffee table, "
                    "ivory modular sofa, gentle evening breeze moving tropical palm leaves, crisp city skyline in background. "
                    "Shot on 35mm cinema lens, subtle film grain, tranquil ambience, zero people, zero text."
                ),
            }
            if is_ai_reel
            else None
        ),
    }


def list_weekly_plan() -> List[Dict[str, str]]:
    return [
        {"day": "Monday", "pillar": "Urban Dispatch", "aspect_ratio": "4:5"},
        {"day": "Tuesday", "pillar": "Portable Design System", "aspect_ratio": "4:5"},
        {"day": "Wednesday", "pillar": "50 Sq. Ft. Challenge", "aspect_ratio": "4:5"},
        {"day": "Thursday", "pillar": "Before & After Editorial", "aspect_ratio": "4:5"},
        {"day": "Friday", "pillar": "Evening Light Reel", "aspect_ratio": "9:16"},
        {"day": "Saturday", "pillar": "Weekend Coffee Ritual", "aspect_ratio": "4:5"},
        {"day": "Sunday", "pillar": "Ask Aangan Story Series", "aspect_ratio": "9:16"},
    ]
