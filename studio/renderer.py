#!/usr/bin/env python3
"""
Aanganस — Deterministic Canva-like Layered Design Renderer.

Takes a structured design_spec JSON (background photo, focal point, zoom,
Lightroom-style color grading, scrim, grain, layout archetype, editable text
layers, and callout pins) and renders a pixel-accurate 4:5 (1080x1350) or
9:16 (1080x1920) PNG via headless Chromium / Playwright.
"""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent

PALETTE = {
    "forest": "#183D32",
    "forest_dark": "#112D25",
    "ivory": "#F7F5EF",
    "sand": "#E8E1D5",
    "stone": "#D8D1C4",
    "terracotta": "#8E5A42",
    "sage": "#A5B39B",
    "sage_tint": "#D9DFD3",
    "charcoal": "#252822",
    "obsidian": "#111714",
    "muted": "#4E534A",
    "caption_muted": "#676C62",
}

GOOGLE_FONTS_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&"
    "family=DM+Sans:wght@400;500;600&"
    "family=Noto+Sans+Devanagari:wght@400;500;600&display=swap"
)

from studio.extra_archetypes import EXTRA_CSS, render_extra_archetype


def format_editorial_text(raw: str) -> str:
    """Safely escape HTML then convert *italic* markers into <em> spans."""
    escaped = html.escape(str(raw or ""))
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)


def resolve_image_uri(src: Optional[str]) -> Optional[str]:
    if not src:
        return None
    if src.startswith("data:") or src.startswith("http://") or src.startswith("https://"):
        return src
    path = Path(src)
    if not path.is_absolute():
        path = ROOT / src
    if path.exists():
        return path.as_uri()
    return None


def get_theme_tokens(theme: str) -> Dict[str, str]:
    if theme == "forest":
        return {
            "bg": PALETTE["forest"],
            "bg_alt": PALETTE["forest_dark"],
            "fg": PALETTE["ivory"],
            "muted": PALETTE["sage_tint"],
            "accent": PALETTE["sage"],
            "rule": "rgba(247, 245, 239, 0.24)",
            "chip_bg": "rgba(17, 45, 37, 0.82)",
        }
    if theme == "sand":
        return {
            "bg": PALETTE["sand"],
            "bg_alt": PALETTE["ivory"],
            "fg": PALETTE["obsidian"],
            "muted": PALETTE["muted"],
            "accent": PALETTE["terracotta"],
            "rule": "rgba(37, 40, 34, 0.18)",
            "chip_bg": "rgba(247, 245, 239, 0.88)",
        }
    if theme == "photo_bleed":
        return {
            "bg": PALETTE["obsidian"],
            "bg_alt": PALETTE["forest_dark"],
            "fg": PALETTE["ivory"],
            "muted": "rgba(247, 245, 239, 0.82)",
            "accent": PALETTE["sage_tint"],
            "rule": "rgba(247, 245, 239, 0.34)",
            "chip_bg": "rgba(17, 23, 20, 0.62)",
        }
    return {
        "bg": PALETTE["ivory"],
        "bg_alt": PALETTE["sand"],
        "fg": PALETTE["obsidian"],
        "muted": PALETTE["muted"],
        "accent": PALETTE["terracotta"],
        "rule": PALETTE["stone"],
        "chip_bg": "rgba(247, 245, 239, 0.9)",
    }


def _photo_style(photo: Dict[str, Any]) -> str:
    fx = float(photo.get("focal_x", 50))
    fy = float(photo.get("focal_y", 50))
    zoom = float(photo.get("zoom", 1.0))
    brightness = float(photo.get("brightness", 100))
    contrast = float(photo.get("contrast", 104))
    saturation = float(photo.get("saturation", 96))
    warmth = float(photo.get("warmth", 4))
    sepia = max(0.0, warmth * 0.6)
    return (
        f"object-position:{fx}% {fy}%;"
        f"transform:scale({zoom});transform-origin:{fx}% {fy}%;"
        f"filter:brightness({brightness}%) contrast({contrast}%) "
        f"saturate({saturation}%) sepia({sepia:.1f}%);"
    )


def _render_pins(pins: List[Dict[str, Any]], tokens: Dict[str, str]) -> str:
    if not pins:
        return ""
    nodes = []
    for i, pin in enumerate(pins, start=1):
        x = float(pin.get("x", 50))
        y = float(pin.get("y", 50))
        num = html.escape(str(pin.get("num", f"0{i}")))
        label = html.escape(str(pin.get("label", "")))
        side = pin.get("side") or ("left" if x > 62 else "right")
        align_css = "right:40px;text-align:right;" if side == "left" else "left:40px;text-align:left;"
        nodes.append(
            f"""
            <div class="pin" style="left:{x}%;top:{y}%;">
              <span class="pin-dot">{num}</span>
              <span class="pin-label" style="{align_css}">{label}</span>
            </div>
            """
        )
    return "\n".join(nodes)


def build_design_html(spec: Dict[str, Any]) -> str:
    aspect_ratio = spec.get("aspect_ratio", "4:5")
    width, height = (1080, 1920) if aspect_ratio == "9:16" else (1080, 1350)
    archetype = spec.get("archetype", "cover")
    theme = spec.get("theme", "photo_bleed" if archetype in ("cover", "reel_cover") else "ivory")
    t = get_theme_tokens(theme)

    photo = spec.get("photo") or {}
    img_uri = resolve_image_uri(photo.get("src"))
    img_style = _photo_style(photo)
    vignette = float(photo.get("vignette", 0.28))
    grain = float(photo.get("grain", 0.05))
    scrim_opacity = float(photo.get("scrim_opacity", 0.62))
    warmth_tint = max(0.0, float(photo.get("warmth", 4)) * 0.008)

    text = spec.get("text") or {}
    kicker = html.escape(str(text.get("kicker", "ISSUE 01 / DISPATCH")))
    eyebrow = html.escape(str(text.get("eyebrow", "PORTABLE BALCONY ARCHITECTURE")))
    headline_html = format_editorial_text(text.get("headline", ""))
    subline_html = format_editorial_text(text.get("subline", ""))
    stat = html.escape(str(text.get("stat", "")))
    stat_label = html.escape(str(text.get("stat_label", "")))
    source = html.escape(str(text.get("source", "")))
    cta = html.escape(str(text.get("cta", "Save this dispatch.")))
    folio = html.escape(str(text.get("folio", "@aangans.com_")))
    brand_name = html.escape(str(text.get("brand_name", "Aanganस")))
    badge = html.escape(str(text.get("badge", "")))
    poll_a = html.escape(str(text.get("poll_a", "Teak Slats + Linen")))
    poll_b = html.escape(str(text.get("poll_b", "Terracotta + Cane")))
    left_label = html.escape(str(text.get("left_label", "LEASE ONE / UNUSED CONCRETE")))
    right_label = html.escape(str(text.get("right_label", "LEASE TWO / MOVED INTACT")))
    headline_offset_y = int(text.get("offset_y", 0))
    headline_scale = float(text.get("headline_scale", 1.0))

    show_frame = bool(spec.get("show_frame", True))
    show_safe_zones = bool(spec.get("show_safe_zones", False))
    pins = spec.get("callout_pins") or []
    secondary_img_uri = resolve_image_uri((spec.get("secondary_photo") or {}).get("src"))
    tertiary_img_uri = resolve_image_uri((spec.get("tertiary_photo") or {}).get("src"))

    safe_zone_html = ""
    if show_safe_zones and aspect_ratio == "9:16":
        safe_zone_html = """
        <div class="safe-top">TOP UI SAFE ZONE (200PX)</div>
        <div class="safe-bottom">BOTTOM CAPTION / REPLY SAFE ZONE (300PX)</div>
        <div class="safe-right">REEL<br/>ICONS</div>
        """

    grain_svg = (
        "url(\"data:image/svg+xml,%3Csvg viewBox='0 0 200 200' "
        "xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E"
        "%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='3' "
        "stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' "
        "filter='url(%23n)' opacity='1'/%3E%3C/svg%3E\")"
    )

    # Archetype-specific layout body
    body_html = ""
    if archetype == "cover":
        h_size = int((84 if aspect_ratio == "9:16" else 74) * headline_scale)
        body_html = f"""
        <div class="bleed-bg">
          {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
          <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
          <div class="vignette" style="opacity:{vignette:.2f};"></div>
          <div class="scrim-cover" style="--scrim:{scrim_opacity:.2f};"></div>
        </div>
        <div class="shell {'framed' if show_frame else ''}" style="color:{PALETTE['ivory']};--rule:rgba(247,245,239,0.34);">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="cover-bottom" style="transform:translateY({headline_offset_y}px);">
            <p class="eyebrow" style="color:{PALETTE['sage_tint']};">{eyebrow}</p>
            <h1 class="display" style="font-size:{h_size}px;color:{PALETTE['ivory']};">{headline_html}</h1>
            <p class="subline" style="color:rgba(247,245,239,0.88);max-width:86%;">{subline_html}</p>
            <footer class="folio">
              <span class="cta">{cta}</span>
              <span>{folio}</span>
            </footer>
          </div>
        </div>
        """

    elif archetype == "split_editorial":
        h_size = int((62 if aspect_ratio == "9:16" else 56) * headline_scale)
        photo_h = "58%" if aspect_ratio == "9:16" else "57%"
        body_html = f"""
        <div class="split-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <div class="split-photo" style="height:{photo_h};">
            {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
            <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
            <div class="vignette" style="opacity:{vignette * 0.7:.2f};"></div>
            {f'<span class="corner-badge">{badge}</span>' if badge else ''}
          </div>
          <div class="split-copy {'framed-inner' if show_frame else ''}">
            <div class="masthead compact">
              <span class="brand">{brand_name}</span>
              <span class="kicker">{kicker}</span>
            </div>
            <div class="split-text" style="transform:translateY({headline_offset_y}px);">
              <p class="eyebrow" style="color:{t['accent']};">{eyebrow}</p>
              <h1 class="display" style="font-size:{h_size}px;">{headline_html}</h1>
              <p class="subline" style="color:{t['muted']};">{subline_html}</p>
            </div>
            <footer class="folio compact">
              <span class="cta">{cta}</span>
              <span>{folio}</span>
            </footer>
          </div>
        </div>
        """

    elif archetype == "data_dispatch":
        h_size = int((50 if aspect_ratio == "9:16" else 46) * headline_scale)
        inset_h = "420px" if aspect_ratio == "9:16" else "320px"
        body_html = f"""
        <div class="paper-canvas {'framed' if show_frame else ''}" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="data-center" style="transform:translateY({headline_offset_y}px);">
            <div class="stat-row">
              <span class="big-stat" style="color:{t['accent']};">{stat or '55%'}</span>
              <div class="stat-meta">
                <p class="eyebrow" style="color:{t['accent']};">{eyebrow}</p>
                <p class="stat-label" style="color:{t['muted']};">{stat_label}</p>
              </div>
            </div>
            <div class="hairline"></div>
            <h1 class="display" style="font-size:{h_size}px;">{headline_html}</h1>
            <p class="subline" style="color:{t['muted']};max-width:94%;">{subline_html}</p>
            {f'''
            <div class="inset-photo" style="height:{inset_h};">
              <img src="{img_uri}" style="{img_style}" alt="" />
              <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
            </div>
            ''' if img_uri else ''}
            {f'<p class="source-note" style="color:{t["muted"]};">SOURCE: {source}</p>' if source else ''}
          </div>
          <footer class="folio">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    elif archetype == "material_plate":
        h_size = int((50 if aspect_ratio == "9:16" else 44) * headline_scale)
        img_h = "64%" if aspect_ratio == "9:16" else "62%"
        legend_items = "".join(
            f"""
            <div class="legend-item">
              <span class="legend-num" style="color:{t['accent']};">{html.escape(str(p.get('num', f'0{idx}')))}</span>
              <div>
                <strong>{html.escape(str(p.get('label', '')))}</strong>
                <span>{html.escape(str(p.get('note', '')))}</span>
              </div>
            </div>
            """
            for idx, p in enumerate(pins[:4], start=1)
        )
        body_html = f"""
        <div class="plate-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead plate-header">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="plate-stage" style="height:{img_h};">
            {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
            <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
            <div class="vignette" style="opacity:{vignette * 0.55:.2f};"></div>
            {_render_pins(pins[:4], t)}
          </div>
          <div class="plate-footer">
            <div class="plate-headline">
              <p class="eyebrow" style="color:{t['accent']};">{eyebrow}</p>
              <h1 class="display" style="font-size:{h_size}px;">{headline_html}</h1>
            </div>
            <div class="legend-grid">{legend_items}</div>
            <footer class="folio compact">
              <span class="cta">{cta}</span>
              <span>{folio}</span>
            </footer>
          </div>
        </div>
        """

    elif archetype == "before_after":
        h_size = int((52 if aspect_ratio == "9:16" else 46) * headline_scale)
        second_src = secondary_img_uri or img_uri
        body_html = f"""
        <div class="paper-canvas {'framed' if show_frame else ''}" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="ba-header" style="transform:translateY({headline_offset_y}px);">
            <p class="eyebrow" style="color:{t['accent']};">{eyebrow}</p>
            <h1 class="display" style="font-size:{h_size}px;">{headline_html}</h1>
          </div>
          <div class="ba-grid">
            <div class="ba-card">
              <div class="ba-img">
                {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
                <span class="ba-tag">{left_label}</span>
              </div>
            </div>
            <div class="ba-card">
              <div class="ba-img">
                {f'<img src="{second_src}" style="{img_style} filter:brightness(104%) contrast(106%) saturate(102%);" alt="" />' if second_src else ''}
                <span class="ba-tag accent" style="background:{PALETTE['forest']};color:{PALETTE['ivory']};">{right_label}</span>
              </div>
            </div>
          </div>
          <p class="subline" style="color:{t['muted']};margin-top:20px;">{subline_html}</p>
          <footer class="folio">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    elif archetype == "story_poll":
        h_size = int((76 if aspect_ratio == "9:16" else 62) * headline_scale)
        body_html = f"""
        <div class="bleed-bg">
          {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
          <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
          <div class="vignette" style="opacity:{vignette:.2f};"></div>
          <div class="scrim-story" style="--scrim:{scrim_opacity:.2f};"></div>
        </div>
        <div class="shell story-safe" style="color:{PALETTE['ivory']};--rule:rgba(247,245,239,0.3);">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="story-center" style="transform:translateY({headline_offset_y}px);">
            <p class="eyebrow" style="color:{PALETTE['sage_tint']};">{eyebrow}</p>
            <h1 class="display" style="font-size:{h_size}px;color:{PALETTE['ivory']};">{headline_html}</h1>
            <p class="subline" style="color:rgba(247,245,239,0.9);">{subline_html}</p>
            <div class="poll-box">
              <div class="poll-header">READER POLL — PLACE NATIVE STICKER HERE</div>
              <div class="poll-options">
                <div class="poll-opt"><span>A</span>{poll_a}</div>
                <div class="poll-opt"><span>B</span>{poll_b}</div>
              </div>
            </div>
          </div>
          <footer class="folio">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    elif archetype == "reel_cover":
        h_size = int((86 if aspect_ratio == "9:16" else 68) * headline_scale)
        body_html = f"""
        <div class="bleed-bg">
          {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
          <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
          <div class="vignette" style="opacity:{vignette + 0.08:.2f};"></div>
          <div class="scrim-reel" style="--scrim:{scrim_opacity:.2f};"></div>
        </div>
        <div class="shell story-safe reel-grid-safe" style="color:{PALETTE['ivory']};--rule:rgba(247,245,239,0.32);">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{badge or 'REEL / 00:18'}</span>
          </header>
          <div class="reel-center" style="transform:translateY({headline_offset_y}px);">
            <p class="eyebrow" style="color:{PALETTE['sage_tint']};">{kicker}</p>
            <h1 class="display" style="font-size:{h_size}px;color:{PALETTE['ivory']};">{headline_html}</h1>
            <div class="reel-rule"></div>
            <p class="subline" style="color:rgba(247,245,239,0.88);max-width:86%;">{subline_html}</p>
          </div>
          <footer class="folio">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    else:
        extra_html = render_extra_archetype(
            archetype=archetype,
            spec=spec,
            t=t,
            palette=PALETTE,
            img_uri=img_uri,
            secondary_img_uri=secondary_img_uri,
            tertiary_img_uri=tertiary_img_uri,
            img_style=img_style,
            warmth_tint=warmth_tint,
            vignette=vignette,
            scrim_opacity=scrim_opacity,
            aspect_ratio=aspect_ratio,
            format_editorial_text=format_editorial_text,
            resolve_image_uri=resolve_image_uri,
        )
        if extra_html:
            body_html = extra_html

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{GOOGLE_FONTS_URL}" rel="stylesheet" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: {width}px;
      height: {height}px;
      overflow: hidden;
      background: {t['bg']};
      font-family: 'DM Sans', 'Noto Sans Devanagari', -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .canvas {{
      position: relative;
      width: {width}px;
      height: {height}px;
      overflow: hidden;
    }}
    .bleed-bg {{
      position: absolute;
      inset: 0;
      overflow: hidden;
    }}
    .bleed-bg img, .split-photo img, .inset-photo img, .plate-stage img, .ba-img img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }}
    .warmth-wash {{
      position: absolute;
      inset: 0;
      background: linear-gradient(135deg, rgba(176,125,78,0.55), rgba(24,61,50,0.22));
      mix-blend-mode: soft-light;
      pointer-events: none;
    }}
    .vignette {{
      position: absolute;
      inset: 0;
      background: radial-gradient(circle at center, transparent 42%, rgba(17,23,20,0.85) 100%);
      pointer-events: none;
    }}
    .scrim-cover {{
      position: absolute;
      inset: 0;
      background: linear-gradient(
        180deg,
        rgba(17,23,20, calc(var(--scrim) * 0.62)) 0%,
        rgba(17,23,20, 0.08) 32%,
        rgba(17,23,20, 0.14) 50%,
        rgba(17,23,20, calc(var(--scrim) * 1.15)) 100%
      );
    }}
    .scrim-story {{
      position: absolute;
      inset: 0;
      background: linear-gradient(
        180deg,
        rgba(17,23,20, calc(var(--scrim) * 0.7)) 0%,
        rgba(17,23,20, calc(var(--scrim) * 0.45)) 38%,
        rgba(17,23,20, calc(var(--scrim) * 0.92)) 78%,
        rgba(17,23,20, calc(var(--scrim) * 0.98)) 100%
      );
    }}
    .scrim-reel {{
      position: absolute;
      inset: 0;
      background: linear-gradient(
        180deg,
        rgba(17,23,20, calc(var(--scrim) * 0.6)) 0%,
        rgba(17,23,20, calc(var(--scrim) * 0.48)) 50%,
        rgba(17,23,20, calc(var(--scrim) * 0.95)) 100%
      );
    }}
    .grain {{
      position: absolute;
      inset: 0;
      background-image: {grain_svg};
      opacity: {grain:.3f};
      mix-blend-mode: overlay;
      pointer-events: none;
      z-index: 5;
    }}
    .shell {{
      position: relative;
      z-index: 10;
      width: 100%;
      height: 100%;
      padding: 62px 66px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    .shell.framed::after {{
      content: "";
      position: absolute;
      inset: 34px;
      border: 1px solid var(--rule);
      pointer-events: none;
    }}
    .story-safe {{
      padding: 210px 72px 305px 72px;
    }}
    .story-safe.framed::after {{
      inset: 170px 42px 265px 42px;
    }}
    .reel-grid-safe {{
      padding: 230px 118px 320px 72px;
    }}
    .paper-canvas {{
      position: relative;
      z-index: 10;
      width: 100%;
      height: 100%;
      padding: 66px 70px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    .paper-canvas.framed::after {{
      content: "";
      position: absolute;
      inset: 34px;
      border: 1px solid var(--rule);
      pointer-events: none;
    }}
    .masthead {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--rule);
      font-size: 20px;
      letter-spacing: 0.16em;
      text-transform: uppercase;
    }}
    .masthead.compact {{
      padding-bottom: 16px;
      font-size: 18px;
    }}
    .brand {{
      font-weight: 600;
      letter-spacing: 0.2em;
    }}
    .kicker {{
      opacity: 0.92;
      font-weight: 500;
    }}
    .eyebrow {{
      font-size: 20px;
      letter-spacing: 0.18em;
      text-transform: uppercase;
      font-weight: 600;
      margin-bottom: 14px;
    }}
    h1.display {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-weight: 500;
      line-height: 1.04;
      letter-spacing: -0.015em;
    }}
    h1.display em {{
      font-style: italic;
      font-weight: 400;
    }}
    .subline {{
      font-size: 29px;
      line-height: 1.42;
      font-weight: 400;
      margin-top: 18px;
    }}
    .folio {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-top: 20px;
      border-top: 1px solid var(--rule);
      font-size: 19px;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      margin-top: 24px;
    }}
    .folio.compact {{
      padding-top: 14px;
      margin-top: 14px;
      font-size: 17px;
    }}
    .cta {{ font-weight: 500; }}
    .cover-bottom {{
      display: flex;
      flex-direction: column;
    }}
    .split-canvas {{
      width: 100%;
      height: 100%;
      display: flex;
      flex-direction: column;
    }}
    .split-photo {{
      position: relative;
      width: 100%;
      overflow: hidden;
      flex-shrink: 0;
    }}
    .corner-badge {{
      position: absolute;
      top: 30px;
      left: 30px;
      padding: 10px 18px;
      background: rgba(17,23,20,0.72);
      color: {PALETTE['ivory']};
      font-size: 12px;
      letter-spacing: 0.22em;
      text-transform: uppercase;
      border: 1px solid rgba(247,245,239,0.28);
    }}
    .split-copy {{
      flex: 1;
      padding: 38px 66px 46px 66px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      border-top: 1px solid var(--rule);
    }}
    .split-text {{
      margin: auto 0;
      padding: 18px 0;
    }}
    .data-center {{
      display: flex;
      flex-direction: column;
      gap: 20px;
      margin: auto 0;
      padding: 26px 0;
    }}
    .stat-row {{
      display: flex;
      align-items: flex-end;
      gap: 34px;
    }}
    .big-stat {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 164px;
      line-height: 0.84;
      font-weight: 500;
      letter-spacing: -0.04em;
    }}
    .stat-meta {{
      padding-bottom: 10px;
      max-width: 520px;
    }}
    .stat-label {{
      font-size: 19px;
      line-height: 1.4;
    }}
    .hairline {{
      width: 100%;
      height: 1px;
      background: var(--rule);
      margin: 6px 0;
    }}
    .inset-photo {{
      position: relative;
      width: 100%;
      overflow: hidden;
      border: 1px solid var(--rule);
      margin-top: 6px;
    }}
    .source-note {{
      font-size: 18px;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      opacity: 0.9;
    }}
    .plate-canvas {{
      width: 100%;
      height: 100%;
      display: flex;
      flex-direction: column;
    }}
    .plate-header {{
      padding: 32px 52px 18px 52px;
      border-bottom: 1px solid var(--rule);
    }}
    .plate-stage {{
      position: relative;
      width: 100%;
      overflow: hidden;
      flex-shrink: 0;
    }}
    .pin {{
      position: absolute;
      transform: translate(-50%, -50%);
      z-index: 15;
    }}
    .pin-dot {{
      display: flex;
      align-items: center;
      justify-content: center;
      width: 42px;
      height: 42px;
      border-radius: 999px;
      background: {PALETTE['ivory']};
      color: {PALETTE['forest']};
      font-size: 16px;
      font-weight: 600;
      letter-spacing: 0.04em;
      border: 2px solid {PALETTE['forest']};
    }}
    .pin-label {{
      position: absolute;
      top: 50%;
      transform: translateY(-50%);
      white-space: nowrap;
      padding: 7px 14px;
      background: rgba(17,23,20,0.86);
      color: {PALETTE['ivory']};
      font-size: 16px;
      font-weight: 500;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      border: 1px solid rgba(247,245,239,0.34);
    }}
    .plate-footer {{
      flex: 1;
      padding: 24px 52px 28px 52px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      border-top: 1px solid var(--rule);
    }}
    .legend-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px 26px;
      margin-top: 12px;
    }}
    .legend-item {{
      display: flex;
      gap: 12px;
      align-items: baseline;
      border-top: 1px solid var(--rule);
      padding-top: 8px;
    }}
    .legend-num {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 26px;
      font-weight: 600;
    }}
    .legend-item strong {{
      display: block;
      font-size: 17px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }}
    .legend-item span {{
      display: block;
      font-size: 16px;
      opacity: 0.84;
      margin-top: 2px;
    }}
    .ba-header {{
      margin: 22px 0 18px 0;
    }}
    .ba-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
      flex: 1;
      min-height: 0;
    }}
    .ba-card, .ba-img {{
      position: relative;
      height: 100%;
      overflow: hidden;
      border: 1px solid var(--rule);
    }}
    .ba-tag {{
      position: absolute;
      bottom: 20px;
      left: 20px;
      padding: 8px 14px;
      background: rgba(247,245,239,0.92);
      color: {PALETTE['obsidian']};
      font-size: 12px;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      font-weight: 500;
    }}
    .story-center {{
      display: flex;
      flex-direction: column;
      justify-content: center;
      margin: auto 0;
      text-align: left;
    }}
    .poll-box {{
      margin-top: 46px;
      border: 1px solid rgba(247,245,239,0.42);
      background: rgba(17,23,20,0.58);
      padding: 26px 28px;
    }}
    .poll-header {{
      font-size: 12px;
      letter-spacing: 0.22em;
      text-transform: uppercase;
      color: {PALETTE['sage_tint']};
      margin-bottom: 18px;
    }}
    .poll-options {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
    }}
    .poll-opt {{
      border: 1px solid rgba(247,245,239,0.52);
      background: rgba(247,245,239,0.92);
      color: {PALETTE['obsidian']};
      padding: 20px 18px;
      font-size: 18px;
      font-weight: 500;
      display: flex;
      align-items: center;
      gap: 12px;
    }}
    .poll-opt span {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-style: italic;
      font-size: 24px;
      color: {PALETTE['terracotta']};
    }}
    .reel-center {{
      margin: auto 0;
    }}
    .reel-rule {{
      width: 96px;
      height: 1px;
      background: {PALETTE['sage_tint']};
      margin: 26px 0;
    }}
    .safe-top, .safe-bottom, .safe-right {{
      position: absolute;
      z-index: 60;
      border: 2px dashed rgba(255, 255, 255, 0.72);
      background: rgba(142, 90, 66, 0.24);
      color: #fff;
      font-size: 14px;
      letter-spacing: 0.16em;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
      pointer-events: none;
    }}
    .safe-top {{ top: 0; left: 0; right: 0; height: 200px; }}
    .safe-bottom {{ bottom: 0; left: 0; right: 0; height: 300px; }}
    .safe-right {{ top: 200px; bottom: 300px; right: 0; width: 110px; }}
    {EXTRA_CSS}
  </style>
</head>
<body>
  <main class="canvas">
    {body_html}
    <div class="grain"></div>
    {safe_zone_html}
  </main>
</body>
</html>
"""


def render_design_spec(spec: Dict[str, Any], out_path: Path) -> Path:
    from playwright.sync_api import sync_playwright

    aspect_ratio = spec.get("aspect_ratio", "4:5")
    width, height = (1080, 1920) if aspect_ratio == "9:16" else (1080, 1350)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    html_content = build_design_html(spec)
    temp_html = out_path.with_suffix(".tmp.html")
    temp_html.write_text(html_content, encoding="utf-8")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path="/usr/bin/google-chrome"
                if Path("/usr/bin/google-chrome").exists()
                else None
            )
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
            page.goto(temp_html.as_uri(), wait_until="networkidle")
            page.evaluate("() => document.fonts.ready")
            page.wait_for_timeout(350)
            page.screenshot(path=str(out_path), full_page=False)
            browser.close()
        try:
            from PIL import Image

            jpg_path = out_path.with_suffix(".jpg")
            Image.open(out_path).convert("RGB").save(
                jpg_path, "JPEG", quality=95, subsampling=0, optimize=True
            )
        except Exception:
            pass
    finally:
        if temp_html.exists():
            temp_html.unlink()

    return out_path
