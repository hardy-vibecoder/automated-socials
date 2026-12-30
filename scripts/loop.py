#!/usr/bin/env python3
"""
Aanganस — Multi-Agent Closed-Loop Orchestrator.

Pipeline per post:
  Researcher -> Art Director -> Critic -> (Auto-Revise loop) -> Studio Renderer -> content/queue/*.json

Supports:
  --batch weekly-pilot   Generates a 5-piece cross-format pilot batch using real Aangan photos
  --pillar "..."         Generates a single targeted post
  --render-spec path     Re-renders any edited Canva-like design_spec JSON directly
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.agents.researcher import build_brief
from scripts.agents.art_director import create_draft
from scripts.agents.critic import evaluate_draft
from studio.renderer import render_design_spec

QUEUE_DIR = ROOT / "content" / "queue"
RENDERED_DIR = ROOT / "assets" / "rendered"


def _recent_archetypes(limit: int = 8) -> List[str]:
    files = sorted(QUEUE_DIR.glob("*.json"))
    out = []
    for path in files[-limit:]:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            arch = data.get("archetype") or (data.get("design_spec") or {}).get("archetype")
            if arch:
                out.append(arch)
        except Exception:
            continue
    return out


def _recent_photos(limit: int = 6) -> List[str]:
    files = sorted(QUEUE_DIR.glob("*.json"))
    out: List[str] = []
    for path in files[-limit:]:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            spec = data.get("design_spec") or {}
            for key in ("background_image", "secondary_image", "tertiary_image"):
                val = spec.get(key)
                if isinstance(val, str) and val:
                    out.append(val)
        except Exception:
            continue
    return out


def run_single(
    post_id: str,
    pillar: str,
    aspect_ratio: str,
    archetype: str | None = None,
    fact_id: str | None = None,
    photo_file: str | None = None,
    scheduled_for: str | None = None,
    use_gemini: bool = False,
    skip_render: bool = False,
    max_rounds: int = 2,
    recent: List[str] | None = None,
    recent_photos: List[str] | None = None,
) -> Path:
    recent = recent if recent is not None else _recent_archetypes()
    recent_photos = recent_photos if recent_photos is not None else _recent_photos()
    brief = build_brief(
        pillar=pillar,
        aspect_ratio=aspect_ratio,
        archetype=archetype,
        fact_id=fact_id,
        photo_file=photo_file,
        recent_archetypes=recent,
        recent_photos=recent_photos,
    )

    trace: List[Dict[str, Any]] = []
    revisions: List[str] = []
    draft: Dict[str, Any] = {}
    critique: Dict[str, Any] = {}

    for round_num in range(1, max_rounds + 1):
        draft = create_draft(brief, revision_notes=revisions or None, use_gemini=use_gemini)
        critique = evaluate_draft(draft, recent_archetypes=recent)
        trace.append({
            "round": round_num,
            "score": critique["total_score"],
            "verdict": critique["verdict"],
            "issues": critique["issues"],
        })
        if critique["verdict"] == "pass":
            break
        revisions = critique["revisions"]

    suffix = "9x16" if aspect_ratio == "9:16" else "4x5"
    rendered_rel = f"assets/rendered/{post_id}-{suffix}.png"
    if not skip_render:
        out_png = RENDERED_DIR / f"{post_id}-{suffix}.png"
        render_design_spec(draft["design_spec"], out_png)
        print(f"Rendered {rendered_rel} (score={critique['total_score']}/100, verdict={critique['verdict']})")
    else:
        print(f"Drafted {post_id} (render skipped, score={critique['total_score']}/100)")

    record = {
        "id": post_id,
        "status": "draft",
        "pillar": draft["pillar"],
        "aspect_ratio": draft["aspect_ratio"],
        "archetype": draft["archetype"],
        "headline": draft["design_spec"]["text"]["headline"].replace("*", ""),
        "caption": draft["caption"],
        "alt_text": draft["alt_text"],
        "hashtags": draft["hashtags"],
        "source_citation": draft.get("source_citation"),
        "ai_disclosure_required": draft.get("ai_disclosure_required", False),
        "reels_pipeline": draft.get("reels_pipeline"),
        "rendered_image": rendered_rel if not skip_render else None,
        "platforms": draft["platforms"],
        "scheduled_for": scheduled_for,
        "critic_score": critique["total_score"],
        "critic_verdict": critique["verdict"],
        "critic_breakdown": critique["breakdown"],
        "agent_trace": trace,
        "design_spec": draft["design_spec"],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    out_json = QUEUE_DIR / f"{post_id}.json"
    out_json.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    recent.append(draft["archetype"])
    return out_json


def run_weekly_pilot(use_gemini: bool = False, skip_render: bool = False) -> None:
    base_date = datetime(2026, 12, 31, tzinfo=timezone(timedelta(hours=5, minutes=30)))
    batch = [
        {
            "id": "pilot-01-urban-dispatch",
            "pillar": "Urban Dispatch",
            "aspect_ratio": "4:5",
            "archetype": "data_dispatch",
            "fact_id": "mb-semi-furnished-55",
            "photo_file": "assets/raw/approach-retreat.jpg",
            "scheduled_for": (base_date + timedelta(days=0)).replace(hour=8, minute=30).isoformat(),
        },
        {
            "id": "pilot-02-portable-plate",
            "pillar": "Portable Design System",
            "aspect_ratio": "4:5",
            "archetype": "material_plate",
            "fact_id": "mb-2bhk-45",
            "photo_file": "assets/raw/hero-balcony.jpg",
            "scheduled_for": (base_date + timedelta(days=1)).replace(hour=19, minute=30).isoformat(),
        },
        {
            "id": "pilot-03-50sqft-challenge",
            "pillar": "50 Sq. Ft. Challenge",
            "aspect_ratio": "4:5",
            "archetype": "split_editorial",
            "photo_file": "assets/raw/work-compact-apartment.jpg",
            "scheduled_for": (base_date + timedelta(days=2)).replace(hour=8, minute=30).isoformat(),
        },
        {
            "id": "pilot-04-twilight-reel",
            "pillar": "Evening Light Reel",
            "aspect_ratio": "9:16",
            "archetype": "reel_cover",
            "photo_file": "assets/raw/work-luxury-makeover.jpg",
            "scheduled_for": (base_date + timedelta(days=3)).replace(hour=19, minute=30).isoformat(),
        },
        {
            "id": "pilot-05-sunday-story",
            "pillar": "Ask Aangan Story Series",
            "aspect_ratio": "9:16",
            "archetype": "story_poll",
            "photo_file": "assets/raw/approach-coffee.jpg",
            "scheduled_for": (base_date + timedelta(days=4)).replace(hour=9, minute=0).isoformat(),
        },
    ]
    recent: List[str] = []
    for item in batch:
        run_single(
            post_id=item["id"],
            pillar=item["pillar"],
            aspect_ratio=item["aspect_ratio"],
            archetype=item["archetype"],
            fact_id=item.get("fact_id"),
            photo_file=item.get("photo_file"),
            scheduled_for=item["scheduled_for"],
            use_gemini=use_gemini,
            skip_render=skip_render,
            recent=recent,
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Aanganस multi-agent content loop.")
    parser.add_argument("--batch", choices=["weekly-pilot"], help="Run a curated multi-format batch.")
    parser.add_argument("--pillar", default="Urban Dispatch", help="Single post pillar.")
    parser.add_argument("--aspect-ratio", choices=["4:5", "9:16"], default="4:5")
    parser.add_argument("--archetype", help="Override layout archetype.")
    parser.add_argument("--photo", help="Path to raw photo in assets/raw/.")
    parser.add_argument("--render-spec", help="Re-render an existing queue JSON or design_spec JSON.")
    parser.add_argument("--use-gemini", action="store_true", help="Call Gemini API when GEMINI_API_KEY is set.")
    parser.add_argument("--skip-render", action="store_true")
    args = parser.parse_args()

    if args.render_spec:
        spec_path = Path(args.render_spec)
        if not spec_path.is_absolute():
            spec_path = ROOT / spec_path
        payload = json.loads(spec_path.read_text(encoding="utf-8"))
        spec = payload.get("design_spec", payload)
        post_id = payload.get("id", spec_path.stem)
        suffix = "9x16" if spec.get("aspect_ratio") == "9:16" else "4x5"
        out_png = RENDERED_DIR / f"{post_id}-{suffix}.png"
        render_design_spec(spec, out_png)
        print(f"Re-rendered: {out_png.relative_to(ROOT)}")
        return 0

    if args.batch == "weekly-pilot":
        run_weekly_pilot(use_gemini=args.use_gemini, skip_render=args.skip_render)
        return 0

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d-%H%M%S")
    slug = args.pillar.lower().replace(" ", "-")
    run_single(
        post_id=f"{stamp}-{slug}",
        pillar=args.pillar,
        aspect_ratio=args.aspect_ratio,
        archetype=args.archetype,
        photo_file=args.photo,
        use_gemini=args.use_gemini,
        skip_render=args.skip_render,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
