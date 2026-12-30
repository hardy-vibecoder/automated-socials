#!/usr/bin/env python3
"""
Publish approved posts from content/queue/ using the official Meta Graph API.

Strict human-in-the-loop rule:
- Only posts with "status": "approved" are eligible.
- All credentials are read strictly from environment variables / GitHub Secrets.
- Use --dry-run to validate payloads without making live API calls.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import requests

ROOT = Path(__file__).resolve().parent.parent
QUEUE_DIR = ROOT / "content" / "queue"
GRAPH_VERSION = os.environ.get("META_GRAPH_VERSION", "v21.0")
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_VERSION}"


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: Dict[str, Any]) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def format_caption(post: Dict[str, Any]) -> str:
    caption = (post.get("caption") or "").strip()
    hashtags = post.get("hashtags") or []
    if hashtags:
        return f"{caption}\n\n{' '.join(hashtags)}"
    return caption


def publish_to_facebook(
    page_id: str,
    access_token: str,
    image_url: str,
    message: str,
) -> Dict[str, Any]:
    endpoint = f"{GRAPH_BASE}/{page_id}/photos"
    resp = requests.post(
        endpoint,
        data={
            "url": image_url,
            "caption": message,
            "access_token": access_token,
        },
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()


def publish_to_instagram(
    ig_user_id: str,
    access_token: str,
    image_url: str,
    caption: str,
) -> Dict[str, Any]:
    create_resp = requests.post(
        f"{GRAPH_BASE}/{ig_user_id}/media",
        data={
            "image_url": image_url,
            "caption": caption,
            "access_token": access_token,
        },
        timeout=60,
    )
    create_resp.raise_for_status()
    creation_id = create_resp.json()["id"]

    publish_resp = requests.post(
        f"{GRAPH_BASE}/{ig_user_id}/media_publish",
        data={
            "creation_id": creation_id,
            "access_token": access_token,
        },
        timeout=60,
    )
    publish_resp.raise_for_status()
    return publish_resp.json()


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish approved posts via Meta Graph API.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be published without calling the Meta Graph API.",
    )
    parser.add_argument(
        "--public-base-url",
        default=os.environ.get("PUBLIC_MEDIA_BASE_URL", ""),
        help="Public HTTPS base URL where rendered assets are hosted (required by Meta Graph API).",
    )
    args = parser.parse_args()

    token = os.environ.get("META_ACCESS_TOKEN", "").strip()
    ig_id = os.environ.get("INSTAGRAM_BUSINESS_ACCOUNT_ID", "").strip()
    fb_id = os.environ.get("FACEBOOK_PAGE_ID", "").strip()

    queue_files: List[Path] = sorted(QUEUE_DIR.glob("*.json"))
    approved = []
    for path in queue_files:
        post = load_json(path)
        if post.get("status") == "approved":
            approved.append((path, post))

    if not approved:
        print("No posts with status='approved' found in content/queue/.")
        return 0

    for path, post in approved:
        caption = format_caption(post)
        rendered_rel = post.get("rendered_image") or ""
        image_url = (
            f"{args.public_base_url.rstrip('/')}/{rendered_rel.lstrip('/')}"
            if args.public_base_url and rendered_rel
            else post.get("public_image_url", "")
        )

        if args.dry_run:
            print(f"[DRY RUN] Would publish {post['id']} ({post.get('aspect_ratio')})")
            print(f"  Platforms: {', '.join(post.get('platforms', []))}")
            print(f"  Image: {rendered_rel or 'none'}")
            print(f"  Public URL: {image_url or 'NOT SET'}")
            print(f"  Caption preview: {caption[:120].replace(chr(10), ' ')}...")
            continue

        if not token:
            print("ERROR: META_ACCESS_TOKEN is missing.", file=sys.stderr)
            return 1
        if not image_url:
            print(
                f"ERROR: Public HTTPS image URL is required for Meta Graph API publishing ({post['id']}).",
                file=sys.stderr,
            )
            return 1

        results: Dict[str, Any] = {}
        platforms = post.get("platforms", ["instagram", "facebook"])

        if "instagram" in platforms and ig_id:
            results["instagram"] = publish_to_instagram(ig_id, token, image_url, caption)
        if "facebook" in platforms and fb_id:
            results["facebook"] = publish_to_facebook(fb_id, token, image_url, caption)

        post["status"] = "published"
        post["published_at"] = datetime.now(timezone.utc).isoformat()
        post["publish_results"] = results
        save_json(path, post)
        print(f"Published: {post['id']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
