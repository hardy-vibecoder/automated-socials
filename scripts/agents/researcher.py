#!/usr/bin/env python3
"""
Aangan Studio — Research & Strategy Agent.

Selects high-leverage content briefs by combining:
- Verified Indian urban housing facts (strategy/research_facts.json)
- 2026 IG/FB algorithm rules (strategy/algorithm_rules.json)
- Adaptive performance weights (strategy/adaptive_weights.json)
- Real Aangan Studio photograph catalog (assets/raw/manifest.json)
- Grid rotation history (content/queue/*.json)
"""

from __future__ import annotations

import json
import os
import random
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent.parent


def _load(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def pick_photo(
    manifest: Dict[str, Any],
    archetype: str,
    aspect_ratio: str,
    preferred_file: Optional[str] = None,
) -> Dict[str, Any]:
    assets = manifest.get("assets", [])
    if preferred_file:
        for asset in assets:
            if asset["file"] == preferred_file:
                return asset

    candidates = [a for a in assets if archetype in a.get("best_archetypes", [])]
    if aspect_ratio == "9:16":
        portrait_first = [a for a in candidates if a.get("orientation") == "portrait"]
        if portrait_first:
            candidates = portrait_first
    if not candidates:
        candidates = assets
    return candidates[0] if candidates else {}


def build_brief(
    pillar: str,
    aspect_ratio: str = "4:5",
    archetype: Optional[str] = None,
    fact_id: Optional[str] = None,
    photo_file: Optional[str] = None,
    recent_archetypes: Optional[List[str]] = None,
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
        chosen_fact = matching[0] if matching else (facts[0] if facts else None)

    recent_archetypes = recent_archetypes or []
    default_arch = {
        "Urban Dispatch": "data_dispatch",
        "Portable Design System": "material_plate",
        "50 Sq. Ft. Challenge": "split_editorial",
        "Before & After Editorial": "before_after",
        "Evening Light Reel": "reel_cover",
        "Weekend Coffee Ritual": "cover",
        "Ask Aangan Story Series": "story_poll",
    }.get(pillar, "cover")

    chosen_arch = archetype or default_arch
    if not archetype and recent_archetypes and chosen_arch == recent_archetypes[-1]:
        # Grid variety rule: rotate away from repeating the immediately preceding silhouette
        arch_weights = weights.get("archetype_weights", {})
        options = [k for k in arch_weights if k != recent_archetypes[-1] and (aspect_ratio == "9:16" or k not in ("story_poll", "reel_cover"))]
        if options:
            chosen_arch = max(options, key=lambda k: arch_weights.get(k, 1.0))

    photo = pick_photo(manifest, chosen_arch, aspect_ratio, preferred_file=photo_file)
    is_ai_reel = chosen_arch == "reel_cover" or pillar == "Evening Light Reel"

    return {
        "pillar": pillar,
        "aspect_ratio": aspect_ratio,
        "archetype": chosen_arch,
        "fact": chosen_fact,
        "photo": photo,
        "ai_disclosure_required": is_ai_reel,
        "adaptive_weight_pillar": weights.get("pillar_weights", {}).get(pillar, 1.0),
        "adaptive_weight_archetype": weights.get("archetype_weights", {}).get(chosen_arch, 1.0),
        "algorithm_goal": (
            "non-follower discovery + 50% retention + seamless loop"
            if is_ai_reel
            else "sends per reach (DM shares) + saves"
        ),
        "algorithm_notes": [
            algo_rules["instagram"]["compliance"]["ai_label_note"]
            if is_ai_reel
            else "Original photo composite (complies with April 2026 originality rules).",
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
        {"day": "Monday", "pillar": "Urban Dispatch", "aspect_ratio": "4:5", "archetype": "data_dispatch"},
        {"day": "Tuesday", "pillar": "Portable Design System", "aspect_ratio": "4:5", "archetype": "material_plate"},
        {"day": "Wednesday", "pillar": "50 Sq. Ft. Challenge", "aspect_ratio": "4:5", "archetype": "split_editorial"},
        {"day": "Thursday", "pillar": "Before & After Editorial", "aspect_ratio": "4:5", "archetype": "before_after"},
        {"day": "Friday", "pillar": "Evening Light Reel", "aspect_ratio": "9:16", "archetype": "reel_cover"},
        {"day": "Saturday", "pillar": "Weekend Coffee Ritual", "aspect_ratio": "4:5", "archetype": "cover"},
        {"day": "Sunday", "pillar": "Ask Aangan Story Series", "aspect_ratio": "9:16", "archetype": "story_poll"},
    ]
