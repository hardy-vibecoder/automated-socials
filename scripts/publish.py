#!/usr/bin/env python3
"""
Publish approved posts from content/queue/ using the official Meta Graph API.

Features:
- Strict human-in-the-loop: only posts with "status": "approved" are eligible.
- Automatically prefers crisp 4:4:4 .jpg siblings for Instagram JPEG compliance.
- Supports Instagram Feed (4:5) and Stories (9:16, media_type="STORIES").
- Skips 9:16 Reel cover images on IG Feed until a Higgsfield video is attached
  (so we never fail with an aspect-ratio error).
- Checks PUBLIC_MEDIA_BASE_URL reachability and automatically falls back to
  https://aangan-approval-portal.vercel.app/public-media if the primary returns 404.
- Supports --limit N and --post-id <id> to prevent dumping multiple posts at once.
"""

from __future__ import annotations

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
VERCEL_MEDIA_FALLBACK = "https://aangan-approval-portal.vercel.app/public-media"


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


def preferred_media_path(rendered_rel: str) -> str:
    """Use crisp 4:4:4 JPEG sibling for Meta Graph API compatibility when present."""
    if not rendered_rel:
        return ""
    p = ROOT / rendered_rel
    jpg_rel = str(Path(rendered_rel).with_suffix(".jpg"))
    if (ROOT / jpg_rel).exists():
        return jpg_rel
    if p.exists():
        return rendered_rel
    return rendered_rel


def resolve_public_url(rendered_rel: str, configured_base: str) -> str:
    if not rendered_rel:
        return ""
    candidates: List[str] = []
    if configured_base:
        candidates.append(f"{configured_base.rstrip('/')}/{rendered_rel.lstrip('/')}")
    fallback_url = f"{VERCEL_MEDIA_FALLBACK}/{rendered_rel.lstrip('/')}"
    if fallback_url not in candidates:
        candidates.append(fallback_url)

    for url in candidates:
        try:
            r = requests.head(url, allow_redirects=True, timeout=15)
            if r.status_code == 200:
                return url
            # Some CDNs/servers reject HEAD; try quick GET stream
            if r.status_code in (403, 405):
                rg = requests.get(url, stream=True, timeout=15)
                code = rg.status_code
                rg.close()
                if code == 200:
                    return url
        except Exception:
            continue
    return candidates[0] if candidates else ""


def _raise_with_body(resp: requests.Response, label: str) -> None:
    if resp.status_code >= 400:
        raise RuntimeError(f"{label} failed (HTTP {resp.status_code}): {resp.text}")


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
    _raise_with_body(resp, "Facebook photo publish")
    return resp.json()


def get_page_access_token(page_id: str, user_or_page_token: str) -> str:
    """
    Facebook Page photo publishing requires a Page Access Token.
    If given a User Access Token, exchange it automatically via /{page_id}?fields=access_token.
    """
    try:
        r = requests.get(
            f"{GRAPH_BASE}/{page_id}",
            params={"fields": "access_token", "access_token": user_or_page_token},
            timeout=20,
        )
        if r.status_code == 200:
            pt = (r.json() or {}).get("access_token")
            if pt:
                return pt
    except Exception:
        pass
    return user_or_page_token


def publish_to_instagram(
    ig_user_id: str,
    access_token: str,
    image_url: str,
    caption: str,
    is_story: bool = False,
) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "image_url": image_url,
        "access_token": access_token,
    }
    if is_story:
        payload["media_type"] = "STORIES"
    else:
        payload["caption"] = caption

    create_resp = requests.post(
        f"{GRAPH_BASE}/{ig_user_id}/media",
        data=payload,
        timeout=60,
    )
    _raise_with_body(create_resp, "Instagram media container create")
    creation_id = create_resp.json()["id"]

    # Wait for Instagram to finish fetching & processing the image container
    import time

    for _ in range(12):
        time.sleep(2.5)
        st = requests.get(
            f"{GRAPH_BASE}/{creation_id}",
            params={"fields": "status_code,status", "access_token": access_token},
            timeout=20,
        )
        if st.status_code == 200:
            code = (st.json() or {}).get("status_code")
            if code == "FINISHED":
                break
            if code == "ERROR":
                raise RuntimeError((st.json() or {}).get("status", "Instagram media processing failed."))

    publish_resp = requests.post(
        f"{GRAPH_BASE}/{ig_user_id}/media_publish",
        data={
            "creation_id": creation_id,
            "access_token": access_token,
        },
        timeout=60,
    )
    _raise_with_body(publish_resp, "Instagram media publish")
    return publish_resp.json()


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish approved posts via Meta Graph API.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--post-id", help="Publish only a specific post ID.")
    parser.add_argument("--limit", type=int, default=1, help="Max posts to publish per run (default 1).")
    parser.add_argument(
        "--public-base-url",
        default=os.environ.get("PUBLIC_MEDIA_BASE_URL", ""),
        help="Public HTTPS base URL where rendered assets are hosted.",
    )
    args = parser.parse_args()

    token = os.environ.get("META_ACCESS_TOKEN", "").strip()
    ig_id = os.environ.get("INSTAGRAM_BUSINESS_ACCOUNT_ID", "").strip()
    fb_id = os.environ.get("FACEBOOK_PAGE_ID", "").strip()

    queue_files: List[Path] = sorted(QUEUE_DIR.glob("*.json"))
    approved = []
    for path in queue_files:
        post = load_json(path)
        if post.get("status") != "approved":
            continue
        if args.post_id and post.get("id") != args.post_id:
            continue
        # Skip 9:16 Reel covers without video_url in automatic queue selection
        if (
            not args.post_id
            and post.get("archetype") == "reel_cover"
            and not post.get("video_url")
        ):
            print(f"Skipping {post['id']}: 9:16 Reel cover awaiting Higgsfield video_url.")
            continue
        approved.append((path, post))

    if not approved:
        print("No eligible posts with status='approved' found in content/queue/.")
        return 0

    selected = approved[: max(1, args.limit)]
    fb_page_token = get_page_access_token(fb_id, token) if (token and fb_id and not args.dry_run) else token

    for path, post in selected:
        caption = format_caption(post)
        rendered_rel = preferred_media_path(post.get("rendered_image") or "")
        image_url = (
            post.get("public_image_url")
            or resolve_public_url(rendered_rel, args.public_base_url)
        )
        archetype = post.get("archetype", "")
        aspect_ratio = post.get("aspect_ratio", "")
        is_story = (
            post.get("format") == "story"
            or archetype in ("story_poll", "story_editorial_list")
            or (aspect_ratio == "9:16" and archetype != "reel_cover")
        )

        if args.dry_run:
            print(f"[DRY RUN] Would publish {post['id']} ({post.get('aspect_ratio')}, {archetype})")
            print(f"  Platforms: {', '.join(post.get('platforms', []))}")
            print(f"  Media: {rendered_rel or 'none'}")
            print(f"  Public URL: {image_url or 'NOT SET'}")
            print(f"  IG mode: {'STORIES' if is_story else 'FEED'}")
            continue

        if not token:
            print("ERROR: META_ACCESS_TOKEN is missing.", file=sys.stderr)
            return 1
        if not image_url:
            print(f"ERROR: Public HTTPS image URL unavailable for {post['id']}.", file=sys.stderr)
            return 1

        results: Dict[str, Any] = {}
        errors: Dict[str, str] = {}
        platforms = post.get("platforms", ["instagram", "facebook"])

        print(f"Publishing {post['id']} using {image_url}")

        if "instagram" in platforms and ig_id:
            try:
                results["instagram"] = publish_to_instagram(
                    ig_id, token, image_url, caption, is_story=is_story
                )
                print(f"  Instagram OK: {results['instagram']}")
            except Exception as exc:
                errors["instagram"] = str(exc)
                print(f"  Instagram ERROR: {exc}", file=sys.stderr)

        if "facebook" in platforms and fb_id and not is_story:
            try:
                results["facebook"] = publish_to_facebook(
                    fb_id, fb_page_token, image_url, caption
                )
                print(f"  Facebook OK: {results['facebook']}")
            except Exception as exc:
                errors["facebook"] = str(exc)
                print(f"  Facebook ERROR: {exc}", file=sys.stderr)

        if results:
            post["status"] = "published"
            post["published_at"] = datetime.now(timezone.utc).isoformat()
            post["publish_results"] = results
            if errors:
                post["publish_errors"] = errors
            post["public_image_url"] = image_url
            save_json(path, post)
            print(f"Marked {post['id']} as published.")
        else:
            print(f"ERROR: All target platforms failed for {post['id']}: {errors}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
