#!/usr/bin/env python3
"""
Generate editorial Instagram and Facebook draft posts for Aangan Studio.

Features:
- Reads brand tokens from config/brand.json and learnings from analytics/playbook.md
- Optionally calls Gemini API (via GEMINI_API_KEY) to author fresh Traveller-magazine copy
- Renders crisp 4:5 (1080x1350) and 9:16 (1080x1920) PNG templates via HTML/CSS + headless Chromium
- Writes draft JSON files to content/queue/ with status="draft" (strict human-in-the-loop)
"""

import argparse
import html
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

import requests

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "brand.json"
PLAYBOOK_PATH = ROOT / "analytics" / "playbook.md"
QUEUE_DIR = ROOT / "content" / "queue"
RAW_DIR = ROOT / "assets" / "raw"
RENDERED_DIR = ROOT / "assets" / "rendered"


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def generate_copy_with_gemini(
    brand: Dict[str, Any],
    playbook_text: str,
    pillar: str,
    aspect_ratio: str,
) -> Optional[Dict[str, Any]]:
    """Call Gemini REST API if GEMINI_API_KEY is configured."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    )
    prompt = f"""
You are the editorial director for {brand['brand']['name']} ({brand['brand']['handle']}).
Positioning: {brand['brand']['positioning']}
Tone rules: {'; '.join(brand['brand']['voice']['rules'])}
Zero emojis anywhere.

Use this playbook to guide hooks and tone:
{playbook_text}

Create one {aspect_ratio} social post draft for the content pillar: "{pillar}".
Return STRICT JSON with these keys only:
- "kicker": short uppercase editorial label (e.g. "ISSUE 02 / URBAN DISPATCH")
- "headline": magazine-cover headline (max 16 words)
- "subline": supporting sentence (max 28 words)
- "caption": full Instagram/Facebook caption (2-4 short paragraphs, calm Traveller-magazine voice, ending with a subtle save/share prompt)
- "alt_text": descriptive accessibility alt text
- "cta": short editorial call to action
- "hashtags": array of 4 to 6 clean hashtags
- "theme": either "ivory" or "forest"
- "reel_prompt": short Higgsfield motion prompt if aspect_ratio is "9:16", else null
"""

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    resp = requests.post(
        url,
        params={"key": api_key},
        json=payload,
        timeout=45,
    )
    resp.raise_for_status()
    raw_text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(raw_text)


def build_editorial_html(
    brand: Dict[str, Any],
    post: Dict[str, Any],
    raw_image_uri: Optional[str] = None,
) -> str:
    colors = brand["visual_system"]["colors"]
    fonts_url = brand["visual_system"]["typography"]["google_fonts_url"]
    display_font = brand["visual_system"]["typography"]["display_font"]
    body_font = brand["visual_system"]["typography"]["body_font"]

    aspect_ratio = post.get("aspect_ratio", "4:5")
    width, height = (1080, 1920) if aspect_ratio == "9:16" else (1080, 1350)

    is_forest = post.get("theme", "ivory") == "forest"
    bg = colors["forest"] if is_forest else colors["ivory"]
    fg = colors["ivory"] if is_forest else colors["obsidian"]
    muted = colors["sage_tint"] if is_forest else colors["muted"]
    rule = "rgba(247, 245, 239, 0.24)" if is_forest else colors["stone"]
    accent = colors["sage"] if is_forest else colors["terracotta"]

    kicker = html.escape(post.get("kicker", "AANGAN STUDIO / DISPATCH"))
    headline = html.escape(post.get("headline", ""))
    subline = html.escape(post.get("subline", ""))
    cta = html.escape(post.get("cta", ""))
    handle = html.escape(brand["brand"]["handle"])
    brand_name = html.escape(brand["brand"]["name"].upper())

    image_block = ""
    if raw_image_uri:
        img_h = "860px" if aspect_ratio == "9:16" else "600px"
        image_block = f"""
        <div class="photo-frame" style="height: {img_h};">
          <img src="{raw_image_uri}" alt="{html.escape(post.get('alt_text', ''))}" />
        </div>
        """

    headline_size = "76px" if aspect_ratio == "9:16" else "68px"
    if raw_image_uri:
        headline_size = "56px" if aspect_ratio == "9:16" else "48px"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{fonts_url}" rel="stylesheet" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: {width}px;
      height: {height}px;
      overflow: hidden;
      background: {bg};
      color: {fg};
      font-family: '{body_font}', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    .frame {{
      width: 100%;
      height: 100%;
      padding: 72px 76px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      border: 1px solid {rule};
    }}
    .top-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 24px;
      border-bottom: 1px solid {rule};
      font-size: 16px;
      letter-spacing: 0.2em;
      text-transform: uppercase;
      color: {muted};
    }}
    .brand-mark {{
      color: {fg};
      font-weight: 500;
    }}
    .content {{
      display: flex;
      flex-direction: column;
      gap: 32px;
      margin: auto 0;
      padding: 40px 0;
    }}
    .kicker {{
      font-size: 15px;
      letter-spacing: 0.24em;
      text-transform: uppercase;
      color: {accent};
      font-weight: 500;
    }}
    .photo-frame {{
      width: 100%;
      overflow: hidden;
      border: 1px solid {rule};
    }}
    .photo-frame img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }}
    h1 {{
      font-family: '{display_font}', Georgia, serif;
      font-weight: 400;
      font-size: {headline_size};
      line-height: 1.08;
      letter-spacing: -0.015em;
      color: {fg};
    }}
    .subline {{
      font-size: 26px;
      line-height: 1.48;
      color: {muted};
      max-width: 92%;
      font-weight: 400;
    }}
    .footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-top: 26px;
      border-top: 1px solid {rule};
      font-size: 16px;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: {muted};
    }}
    .cta {{
      color: {fg};
      font-weight: 500;
    }}
  </style>
</head>
<body>
  <main class="frame">
    <header class="top-bar">
      <span class="brand-mark">{brand_name}</span>
      <span>{kicker}</span>
    </header>

    <section class="content">
      {image_block}
      <p class="kicker">PORTABLE BALCONY ARCHITECTURE</p>
      <h1>{headline}</h1>
      <p class="subline">{subline}</p>
    </section>

    <footer class="footer">
      <span class="cta">{cta}</span>
      <span>{handle}</span>
    </footer>
  </main>
</body>
</html>
"""


def render_post_image(brand: Dict[str, Any], post: Dict[str, Any]) -> Path:
    from playwright.sync_api import sync_playwright

    aspect_ratio = post.get("aspect_ratio", "4:5")
    width, height = (1080, 1920) if aspect_ratio == "9:16" else (1080, 1350)
    suffix = "9x16" if aspect_ratio == "9:16" else "4x5"

    out_path = RENDERED_DIR / f"{post['id']}-{suffix}.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    raw_image_uri = None
    raw_media = post.get("raw_media")
    if raw_media:
        raw_path = ROOT / raw_media
        if raw_path.exists():
            raw_image_uri = raw_path.as_uri()

    html_content = build_editorial_html(brand, post, raw_image_uri=raw_image_uri)
    temp_html = out_path.with_suffix(".html")
    temp_html.write_text(html_content, encoding="utf-8")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(temp_html.as_uri(), wait_until="networkidle")
            page.wait_for_timeout(400)
            page.screenshot(path=str(out_path), full_page=False)
            browser.close()
    finally:
        if temp_html.exists():
            temp_html.unlink()

    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Aangan Studio draft posts.")
    parser.add_argument(
        "--pillar",
        default="Urban Dispatch",
        help="Content pillar for new draft generation.",
    )
    parser.add_argument(
        "--aspect-ratio",
        choices=["4:5", "9:16"],
        default="4:5",
        help="Target aspect ratio for rendered template.",
    )
    parser.add_argument(
        "--render-only",
        help="Path to an existing queue JSON file to render without calling AI.",
    )
    parser.add_argument(
        "--skip-render",
        action="store_true",
        help="Generate/update JSON draft without launching Chromium.",
    )
    args = parser.parse_args()

    brand = load_json(CONFIG_PATH)
    playbook_text = (
        PLAYBOOK_PATH.read_text(encoding="utf-8") if PLAYBOOK_PATH.exists() else ""
    )

    if args.render_only:
        post_path = Path(args.render_only)
        if not post_path.is_absolute():
            post_path = ROOT / post_path
        post = load_json(post_path)
        if not args.skip_render:
            rendered = render_post_image(brand, post)
            post["rendered_image"] = str(rendered.relative_to(ROOT))
            save_json(post_path, post)
            print(f"Rendered: {post['rendered_image']}")
        return 0

    ai_draft = generate_copy_with_gemini(
        brand=brand,
        playbook_text=playbook_text,
        pillar=args.pillar,
        aspect_ratio=args.aspect_ratio,
    )

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d-%H%M%S")
    slug = args.pillar.lower().replace(" ", "-")
    post_id = f"{stamp}-{slug}"

    if ai_draft is None:
        print(
            "GEMINI_API_KEY not set. Creating structured editorial fallback draft.",
            file=sys.stderr,
        )
        ai_draft = {
            "kicker": f"DISPATCH / {args.pillar.upper()}",
            "headline": "Fifty square feet of calm, engineered to move with your next lease.",
            "subline": "Modular teak decking, ivory linen, and botanical planters designed for Indian apartment balconies.",
            "caption": (
                "Most Tier 1 apartment balconies are treated as afterthoughts. "
                "Aangan Studio designs modular, portable systems that install without permanent damage "
                "and travel effortlessly when you relocate.\n\n"
                "Save this post for your next balcony reset."
            ),
            "alt_text": "Aangan Studio editorial card in ivory and deep forest green.",
            "cta": "Save for your next move.",
            "hashtags": [
                "#AanganStudio",
                "#BalconyLivingIndia",
                "#PortableInteriors",
                "#UrbanRetreat",
            ],
            "theme": "forest" if args.aspect_ratio == "9:16" else "ivory",
            "reel_prompt": (
                "Slow editorial pan across a 50 sq. ft. Indian apartment balcony at golden hour, "
                "teak decking, ivory linen chair, gentle wind in tropical leaves, ambient city breeze."
                if args.aspect_ratio == "9:16"
                else None
            ),
        }

    post_data: Dict[str, Any] = {
        "id": post_id,
        "status": "draft",
        "pillar": args.pillar,
        "aspect_ratio": args.aspect_ratio,
        "theme": ai_draft.get("theme", "ivory"),
        "kicker": ai_draft.get("kicker", f"DISPATCH / {args.pillar.upper()}"),
        "headline": ai_draft.get("headline", ""),
        "subline": ai_draft.get("subline", ""),
        "caption": ai_draft.get("caption", ""),
        "alt_text": ai_draft.get("alt_text", ""),
        "cta": ai_draft.get("cta", "Save this dispatch."),
        "hashtags": ai_draft.get("hashtags", []),
        "reel_prompt": ai_draft.get("reel_prompt"),
        "raw_media": None,
        "rendered_image": None,
        "platforms": ["instagram", "facebook"],
        "scheduled_for": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    post_path = QUEUE_DIR / f"{post_id}.json"
    if not args.skip_render:
        rendered = render_post_image(brand, post_data)
        post_data["rendered_image"] = str(rendered.relative_to(ROOT))
        print(f"Rendered: {post_data['rendered_image']}")

    save_json(post_path, post_data)
    print(f"Created draft: {post_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
