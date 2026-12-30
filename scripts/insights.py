#!/usr/bin/env python3
"""
Pull Instagram/Facebook post insights into analytics/insights.csv,
compute weighted 2026 algorithm KPIs (sends > saves > comments > likes),
update strategy/adaptive_weights.json, and append weekly learnings to analytics/playbook.md.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
QUEUE_DIR = ROOT / "content" / "queue"
CSV_PATH = ROOT / "analytics" / "insights.csv"
PLAYBOOK_PATH = ROOT / "analytics" / "playbook.md"
WEIGHTS_PATH = ROOT / "strategy" / "adaptive_weights.json"
RULES_PATH = ROOT / "strategy" / "algorithm_rules.json"
GRAPH_VERSION = os.environ.get("META_GRAPH_VERSION", "v21.0")
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_VERSION}"


def fetch_ig_insights(media_id: str, access_token: str) -> Dict[str, int]:
    import requests

    resp = requests.get(
        f"{GRAPH_BASE}/{media_id}/insights",
        params={
            "metric": "reach,likes,saved,shares,comments",
            "access_token": access_token,
        },
        timeout=30,
    )
    resp.raise_for_status()
    metrics: Dict[str, int] = {}
    for item in resp.json().get("data", []):
        name = item.get("name", "")
        values = item.get("values") or [{}]
        metrics[name] = int(values[0].get("value", 0))
    return metrics


def load_csv_rows(csv_path: Path) -> List[Dict[str, str]]:
    if not csv_path.exists():
        return []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def append_csv_rows(rows: List[Dict[str, Any]], csv_path: Path = CSV_PATH) -> None:
    fieldnames = [
        "post_id",
        "published_at",
        "platform",
        "pillar",
        "aspect_ratio",
        "reach",
        "likes",
        "saves",
        "shares",
        "comments",
        "notes",
    ]
    file_exists = csv_path.exists() and csv_path.stat().st_size > 0
    with csv_path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        for row in rows:
            writer.writerow(row)


def compute_adaptation(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8")) if RULES_PATH.exists() else {}
    sw = rules.get("scoring_weights", {"send_rate": 3.0, "save_rate": 2.5, "comment_rate": 1.5, "like_rate": 1.0})
    existing_weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8")) if WEIGHTS_PATH.exists() else {}

    pillar_scores: Dict[str, List[float]] = defaultdict(list)
    total_reach = 0
    total_saves = 0
    total_shares = 0

    for row in rows:
        reach = max(1, int(row.get("reach") or 0))
        likes = int(row.get("likes") or 0)
        saves = int(row.get("saves") or 0)
        shares = int(row.get("shares") or 0)
        comments = int(row.get("comments") or 0)
        total_reach += reach
        total_saves += saves
        total_shares += shares

        weighted = (
            (shares / reach) * sw["send_rate"]
            + (saves / reach) * sw["save_rate"]
            + (comments / reach) * sw["comment_rate"]
            + (likes / reach) * sw["like_rate"]
        ) * 100
        pillar = row.get("pillar") or "Urban Dispatch"
        pillar_scores[pillar].append(round(weighted, 3))

    avg_by_pillar = {p: sum(vals) / len(vals) for p, vals in pillar_scores.items()}
    global_avg = (sum(avg_by_pillar.values()) / len(avg_by_pillar)) if avg_by_pillar else 1.0

    new_pillar_weights = dict(existing_weights.get("pillar_weights", {}))
    for p, score in avg_by_pillar.items():
        ratio = max(0.75, min(1.5, score / max(global_avg, 0.01)))
        new_pillar_weights[p] = round(ratio, 2)

    ranked = sorted(avg_by_pillar.items(), key=lambda x: x[1], reverse=True)
    top_label = f"{ranked[0][0]} (score {ranked[0][1]:.2f})" if ranked else "none yet"
    low_label = f"{ranked[-1][0]} (score {ranked[-1][1]:.2f})" if len(ranked) > 1 else "n/a"

    return {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "sample_size": len(rows),
        "mode": "measured",
        "total_reach": total_reach,
        "avg_save_rate_pct": round((total_saves / max(total_reach, 1)) * 100, 2),
        "avg_send_rate_pct": round((total_shares / max(total_reach, 1)) * 100, 2),
        "pillar_weights": new_pillar_weights,
        "archetype_weights": existing_weights.get("archetype_weights", {}),
        "theme_weights": existing_weights.get("theme_weights", {}),
        "learnings": [
            f"Top pillar by 2026 weighted engagement (sends > saves > comments > likes): {top_label}.",
            f"Lowest pillar to refine hook/visuals: {low_label}.",
            f"Measured save rate: {(total_saves / max(total_reach, 1)) * 100:.2f}%, send rate: {(total_shares / max(total_reach, 1)) * 100:.2f}%.",
        ],
    }


def update_playbook(summary: str) -> None:
    existing = PLAYBOOK_PATH.read_text(encoding="utf-8") if PLAYBOOK_PATH.exists() else ""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    entry = f"\n### {date_str}\n{summary}\n"
    PLAYBOOK_PATH.write_text(existing.rstrip() + "\n" + entry, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch Meta insights and adapt weights.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--recompute-only", action="store_true", help="Recompute adaptive_weights.json from analytics/insights.csv")
    args = parser.parse_args()

    if args.recompute_only:
        rows = load_csv_rows(CSV_PATH)
        if not rows:
            print("No rows in analytics/insights.csv yet.")
            return 0
        adapted = compute_adaptation(rows)
        WEIGHTS_PATH.write_text(json.dumps(adapted, indent=2) + "\n", encoding="utf-8")
        print(f"Updated adaptive_weights.json from {len(rows)} rows.")
        return 0

    token = os.environ.get("META_ACCESS_TOKEN", "").strip()
    published_posts = []
    for path in sorted(QUEUE_DIR.glob("*.json")):
        post = json.loads(path.read_text(encoding="utf-8"))
        if post.get("status") == "published":
            published_posts.append(post)

    if args.dry_run or not token:
        mode = "DRY RUN" if args.dry_run else "SKIPPED (META_ACCESS_TOKEN missing)"
        print(f"[{mode}] Found {len(published_posts)} published posts to analyze.")
        return 0

    rows: List[Dict[str, Any]] = []
    for post in published_posts:
        ig_result = (post.get("publish_results") or {}).get("instagram") or {}
        media_id = ig_result.get("id")
        if not media_id:
            continue
        metrics = fetch_ig_insights(media_id, token)
        rows.append(
            {
                "post_id": post.get("id"),
                "published_at": post.get("published_at", ""),
                "platform": "instagram",
                "pillar": post.get("pillar", ""),
                "aspect_ratio": post.get("aspect_ratio", ""),
                "reach": metrics.get("reach", 0),
                "likes": metrics.get("likes", 0),
                "saves": metrics.get("saved", 0),
                "shares": metrics.get("shares", 0),
                "comments": metrics.get("comments", 0),
                "notes": "auto-fetched",
            }
        )

    if rows:
        append_csv_rows(rows)
        all_rows = load_csv_rows(CSV_PATH)
        adapted = compute_adaptation(all_rows)
        WEIGHTS_PATH.write_text(json.dumps(adapted, indent=2) + "\n", encoding="utf-8")
        update_playbook("\n".join(f"- {line}" for line in adapted["learnings"]))
        print(f"Updated insights.csv, adaptive_weights.json, and playbook.md ({len(rows)} new rows).")
    else:
        print("No Instagram media IDs found on published posts.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
