#!/usr/bin/env python3
"""
Aanganस — Editorial & Design Critic Agent.

Audits every draft against 7 weighted quality dimensions:
1. Brand Voice & Zero-Emoji Restraint
2. Factual Grounding (source attribution on data cards)
3. 2026 Algorithm Compliance (hashtag count, caption clarity, silent-viewing hook)
4. AI Disclosure Compliance (Dec 2026 Meta rule for Higgsfield reels)
5. Visual Consistency & Word Budget (headline/subline caps, safe archetype match)
6. Portability & Brand Integration
7. Grid Variety (prevents consecutive identical silhouettes)
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent.parent

EMOJI_PATTERN = re.compile(
    "["
    "\U0001F300-\U0001F5FF"
    "\U0001F600-\U0001F64F"
    "\U0001F680-\U0001F6FF"
    "\U0001F700-\U0001F77F"
    "\U0001F780-\U0001F7FF"
    "\U0001F800-\U0001F8FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002700-\U000027BF"
    "]+"
)

BANNED_HYPE = ["buy now", "link in bio!!", "hurry", "dm asap", "like if", "share to win", "tag 3 friends"]


def evaluate_draft(
    draft: Dict[str, Any],
    recent_archetypes: List[str] | None = None,
) -> Dict[str, Any]:
    recent_archetypes = recent_archetypes or []
    spec = draft.get("design_spec") or {}
    text = spec.get("text") or {}
    photo = spec.get("photo") or {}

    issues: List[str] = []
    revisions: List[str] = []
    scores: Dict[str, int] = {}

    full_text = " ".join([
        str(text.get("headline", "")),
        str(text.get("subline", "")),
        str(draft.get("caption", "")),
        str(text.get("cta", "")),
    ])

    # 1. Brand voice & zero emoji (20 pts)
    voice_score = 20
    if EMOJI_PATTERN.search(full_text):
        voice_score -= 12
        issues.append("Detected emoji character in copy or overlay (violates zero-emoji rule).")
        revisions.append("Strip all emojis from headline, caption, and CTA.")
    lower_text = full_text.lower()
    for phrase in BANNED_HYPE:
        if phrase in lower_text:
            voice_score -= 6
            issues.append(f"Engagement bait or hype phrase detected: '{phrase}'.")
            revisions.append(f"Remove '{phrase}' and rewrite with understated editorial tone.")
    if full_text.count("!") > 1:
        voice_score -= 4
        issues.append("Excessive exclamation marks weaken Traveller-magazine restraint.")
        revisions.append("Replace exclamation marks with crisp periods or em-dashes.")
    scores["brand_voice"] = max(0, voice_score)

    # 2. Factual grounding (15 pts)
    fact_score = 15
    if draft.get("archetype") == "data_dispatch":
        if not text.get("stat"):
            fact_score -= 8
            issues.append("Data dispatch card is missing a lead statistic.")
            revisions.append("Populate text.stat from strategy/research_facts.json.")
        if not text.get("source"):
            fact_score -= 7
            issues.append("Data dispatch card lacks a cited source attribution.")
            revisions.append("Add verified source citation to text.source.")
    scores["factual_grounding"] = max(0, fact_score)

    # 3. Algorithm fit (15 pts)
    algo_score = 15
    hashtags = draft.get("hashtags") or []
    if not (3 <= len(hashtags) <= 5):
        algo_score -= 6
        issues.append(f"Hashtag count is {len(hashtags)}; 2026 optimal range is 3 to 5.")
        revisions.append("Trim or adjust hashtags to 3-5 clean topic-specific tags.")
    if not text.get("headline"):
        algo_score -= 6
        issues.append("Missing on-frame hook headline (fails Facebook 85% silent-viewing rule).")
        revisions.append("Add crisp editorial hook headline directly onto frame 1.")
    if not draft.get("alt_text"):
        algo_score -= 3
        issues.append("Missing accessibility alt text.")
        revisions.append("Add descriptive alt text for IG/FB SEO and accessibility.")
    scores["algorithm_fit"] = max(0, algo_score)

    # 4. AI disclosure compliance (10 pts)
    ai_score = 10
    is_reel = draft.get("archetype") == "reel_cover" or bool(draft.get("reels_pipeline"))
    photo_name = str(photo.get("src") or "")
    is_ai_photo = "/gen-" in photo_name or photo_name.startswith("assets/raw/gen-")
    if (is_reel or is_ai_photo) and not draft.get("ai_disclosure_required"):
        ai_score = 0
        issues.append("Realistic AI photo or Reel missing ai_disclosure_required=true (Dec 2026 Meta mandate).")
        revisions.append("Set ai_disclosure_required=true so Meta AI label is applied on publish.")
    scores["ai_compliance"] = ai_score

    # 5. Visual consistency & word budget (20 pts)
    visual_score = 20
    headline_words = len(str(text.get("headline", "")).replace("*", "").split())
    if headline_words > 16:
        visual_score -= 6
        issues.append(f"Headline has {headline_words} words (max 16 for magazine cover legibility).")
        revisions.append("Shorten headline to 14 words or fewer.")
    subline_words = len(str(text.get("subline", "")).split())
    if subline_words > 30:
        visual_score -= 4
        issues.append(f"Subline has {subline_words} words (recommended max 28).")
        revisions.append("Tighten subline copy to preserve editorial breathing room.")
    photo_src = photo.get("src") or ""
    if not photo_src or not (ROOT / photo_src).exists():
        visual_score -= 8
        issues.append(f"Photo asset missing or invalid path: {photo_src}.")
        revisions.append("Assign a valid photograph from assets/raw/manifest.json.")
    if spec.get("theme") not in ("ivory", "forest", "sand", "photo_bleed"):
        visual_score -= 4
        issues.append(f"Non-brand theme token: {spec.get('theme')}.")
        revisions.append("Use one of ivory, forest, sand, or photo_bleed.")
    scores["visual_consistency"] = max(0, visual_score)

    # 6. Portability & brand integration (10 pts)
    port_score = 10
    keywords = ("portable", "move", "lease", "modular", "zero-drill", "pack", "travel", "renter", "50 sq", "aangan")
    if not any(k in lower_text for k in keywords):
        port_score -= 5
        issues.append("Draft does not subtly reinforce Aangan's portable/modular balcony differentiator.")
        revisions.append("Bridge naturally to portable, lease-friendly modular decor.")
    scores["brand_integration"] = max(0, port_score)

    # 7. Grid variety (10 pts)
    variety_score = 10
    if recent_archetypes and draft.get("archetype") == recent_archetypes[-1]:
        variety_score -= 6
        issues.append(f"Consecutive duplicate layout archetype: {draft.get('archetype')}.")
        revisions.append("Rotate to a contrasting archetype for Instagram 3-column rhythm.")
    scores["grid_variety"] = max(0, variety_score)

    total = sum(scores.values())
    if scores["ai_compliance"] == 0:
        verdict = "revise"
    elif total >= 85:
        verdict = "pass"
    elif total >= 70:
        verdict = "revise"
    else:
        verdict = "reject"

    return {
        "total_score": total,
        "verdict": verdict,
        "breakdown": scores,
        "issues": issues,
        "revisions": revisions,
    }
