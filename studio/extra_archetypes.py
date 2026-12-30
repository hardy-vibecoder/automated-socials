"""
Aanganस — 15 Extended Editorial Layout Archetypes.

Complements the 7 core archetypes in studio/renderer.py to give 22 visually
distinct Condé Nast Traveller × Architectural Digest India × Kinfolk silhouettes.
All sizes tuned for crisp mobile-phone legibility at 2x Retina (2160x2700 / 2160x3840).
"""

from __future__ import annotations

import html
from typing import Any, Callable, Dict, List


EXTRA_ARCHETYPES: List[str] = [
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
    "story_editorial_list",
]


EXTRA_CSS = """
    /* --- 08. masthead_frame (Kinfolk / Cereal matte border) --- */
    .mat-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 58px 72px 54px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .mat-photo-wrap {
      flex: 1; min-height: 0; margin: 30px 0 32px;
      border: 1px solid var(--rule); overflow: hidden; position: relative;
    }
    .mat-photo-wrap img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .mat-caption { text-align: center; padding: 0 28px; }
    .mat-caption h1 { font-size: 56px; line-height: 1.06; }
    .mat-caption p.subline { margin: 14px auto 0; max-width: 88%; font-size: 26px; }

    /* --- 09. diptych_vertical (tall split + vertical issue spine) --- */
    .diptych-wrap {
      position: relative; width: 100%; height: 100%;
      display: grid; grid-template-columns: 56% 44%; z-index: 10;
    }
    .diptych-photo { position: relative; overflow: hidden; height: 100%; }
    .diptych-photo img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .diptych-side {
      padding: 56px 46px 52px; display: flex; flex-direction: column;
      justify-content: space-between; border-left: 1px solid var(--rule);
    }
    .diptych-spine {
      writing-mode: vertical-rl; transform: rotate(180deg);
      font-size: 16px; letter-spacing: 0.24em; text-transform: uppercase;
      opacity: 0.72; align-self: flex-start; margin-top: 8px;
    }
    .diptych-copy h1 { font-size: 58px; line-height: 1.04; }
    .diptych-copy p.subline { font-size: 25px; line-height: 1.44; margin-top: 22px; }

    /* --- 10. quote_monolith (pure manifesto poster) --- */
    .quote-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 68px 76px 58px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .quote-mark {
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 210px; line-height: 0.52; font-style: italic; opacity: 0.42;
      margin-bottom: 18px;
    }
    .quote-body { margin: auto 0; padding: 12px 0; }
    .quote-body h1 { font-size: 72px; line-height: 1.06; font-weight: 400; }
    .quote-attr {
      margin-top: 38px; display: flex; align-items: center; gap: 22px;
      padding-top: 26px; border-top: 1px solid var(--rule);
    }
    .quote-thumb { width: 118px; height: 118px; overflow: hidden; border: 1px solid var(--rule); flex-shrink: 0; }
    .quote-thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }

    /* --- 11. checklist_index (save-bait numbered list) --- */
    .check-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 54px 66px 50px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .check-banner {
      height: 280px; width: 100%; overflow: hidden; border: 1px solid var(--rule);
      margin: 22px 0 26px; position: relative; flex-shrink: 0;
    }
    .check-banner img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .check-list { display: flex; flex-direction: column; margin: 18px 0 auto; }
    .check-row {
      display: grid; grid-template-columns: 74px 1fr; gap: 16px;
      padding: 18px 0; border-top: 1px solid var(--rule); align-items: baseline;
    }
    .check-row:last-child { border-bottom: 1px solid var(--rule); }
    .check-num {
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 40px; font-style: italic; font-weight: 500;
    }
    .check-row strong { display: block; font-size: 22px; font-weight: 600; letter-spacing: 0.01em; margin-bottom: 4px; }
    .check-row span { display: block; font-size: 20px; line-height: 1.38; opacity: 0.84; }

    /* --- 12. arch_window (signature Aanganस courtyard arch) --- */
    .arch-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 56px 76px 52px; display: flex; flex-direction: column;
      justify-content: space-between; align-items: stretch; z-index: 10;
    }
    .arch-stage {
      flex: 1; min-height: 0; display: flex; align-items: center; justify-content: center;
      padding: 28px 0;
    }
    .arch-portal {
      width: 680px; height: 100%; max-height: 760px;
      border-radius: 360px 360px 0 0; overflow: hidden;
      border: 1px solid var(--rule); position: relative;
      box-shadow: 0 0 0 12px rgba(247, 245, 239, 0.06);
    }
    .arch-portal img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .arch-caption { text-align: center; }
    .arch-caption h1 { font-size: 56px; line-height: 1.05; }
    .arch-caption p.subline { font-size: 25px; margin: 12px auto 0; max-width: 86%; }

    /* --- 13. mosaic_triptych (3-photo editorial collage) --- */
    .mosaic-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 50px 56px 46px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .mosaic-grid {
      display: grid; grid-template-columns: 1.35fr 1fr; grid-template-rows: 1fr 1fr;
      gap: 14px; flex: 1; min-height: 0; margin: 22px 0 26px;
    }
    .mosaic-cell { overflow: hidden; border: 1px solid var(--rule); position: relative; }
    .mosaic-cell.hero { grid-row: 1 / 3; }
    .mosaic-cell img { width: 100%; height: 100%; object-fit: cover; display: block; }

    /* --- 14. swatch_palette (AD India material board) --- */
    .swatch-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 54px 62px 50px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .swatch-hero {
      height: 500px; width: 100%; overflow: hidden;
      border: 1px solid var(--rule); margin: 22px 0 26px; position: relative; flex-shrink: 0;
    }
    .swatch-hero img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .swatch-row {
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 24px 0 14px;
    }
    .swatch-card { display: flex; flex-direction: column; gap: 10px; }
    .swatch-chip { height: 112px; width: 100%; border: 1px solid rgba(37,40,34,0.18); }
    .swatch-card strong { font-size: 17px; letter-spacing: 0.08em; text-transform: uppercase; display: block; }
    .swatch-card span { font-size: 15px; opacity: 0.78; letter-spacing: 0.06em; }

    /* --- 15. postcard_dispatch (Condé Nast airmail coordinates) --- */
    .post-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 64px 68px 56px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .post-canvas::before {
      content: ""; position: absolute; inset: 26px; border: 1px solid var(--rule); pointer-events: none;
    }
    .post-canvas::after {
      content: ""; position: absolute; inset: 34px; border: 1px solid var(--rule); opacity: 0.55; pointer-events: none;
    }
    .post-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 20px; }
    .stamp-box {
      border: 1px dashed var(--rule); padding: 12px 16px; text-align: right;
      font-size: 15px; letter-spacing: 0.14em; text-transform: uppercase; line-height: 1.5;
    }
    .post-photo {
      height: 560px; width: 100%; overflow: hidden; border: 1px solid var(--rule);
      margin: 24px 0; position: relative; flex-shrink: 0;
    }
    .post-photo img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .coord-line {
      font-size: 18px; letter-spacing: 0.18em; text-transform: uppercase; margin-bottom: 12px;
    }

    /* --- 16. floorplan_diagram (50 sq. ft. SVG schematic) --- */
    .fp-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 56px 66px 50px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .fp-diagram-box {
      flex: 1; min-height: 0; margin: 24px 0; border: 1px solid var(--rule);
      background: rgba(255,255,255,0.45); display: flex; align-items: center; justify-content: center;
      padding: 28px;
    }
    .fp-specs {
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px;
      padding-top: 18px; border-top: 1px solid var(--rule);
    }
    .fp-spec strong { display: block; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 38px; line-height: 1; }
    .fp-spec span { display: block; font-size: 16px; letter-spacing: 0.12em; text-transform: uppercase; opacity: 0.78; margin-top: 6px; }

    /* --- 17. magazine_toc (Monocle / AD Contents) --- */
    .toc-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 58px 64px 52px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .toc-hero-row {
      display: grid; grid-template-columns: 44% 56%; gap: 34px;
      flex: 1; min-height: 0; margin: 28px 0; align-items: stretch;
    }
    .toc-left { display: flex; flex-direction: column; justify-content: space-between; }
    .toc-issue-num {
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 184px; line-height: 0.8; font-weight: 400; letter-spacing: -0.05em;
    }
    .toc-inset { height: 470px; width: 100%; overflow: hidden; border: 1px solid var(--rule); margin-top: 20px; }
    .toc-inset img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .toc-right { display: flex; flex-direction: column; justify-content: space-between; border-left: 1px solid var(--rule); padding-left: 32px; }
    .toc-item { padding: 18px 0; border-top: 1px solid var(--rule); }
    .toc-item:last-child { border-bottom: 1px solid var(--rule); }
    .toc-pg { font-size: 16px; letter-spacing: 0.18em; text-transform: uppercase; opacity: 0.75; margin-bottom: 6px; }
    .toc-item strong { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 32px; font-weight: 500; line-height: 1.1; display: block; }
    .toc-item span { font-size: 19px; opacity: 0.82; display: block; margin-top: 5px; line-height: 1.35; }

    /* --- 18. polaroid_stack (two offset archival prints) --- */
    .polar-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 58px 64px 52px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .polar-stage {
      position: relative; flex: 1; min-height: 0; margin: 18px 0;
    }
    .polar-card {
      position: absolute; background: #FAF8F2; padding: 18px 18px 54px;
      border: 1px solid rgba(37,40,34,0.14);
      box-shadow: 0 24px 54px rgba(17,23,20,0.16);
    }
    .polar-card.back { top: 24px; left: 26px; width: 520px; height: 590px; transform: rotate(-3.2deg); }
    .polar-card.front { bottom: 18px; right: 20px; width: 500px; height: 550px; transform: rotate(2.6deg); }
    .polar-img { width: 100%; height: 100%; overflow: hidden; }
    .polar-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .polar-note {
      font-family: 'Cormorant Garamond', Georgia, serif; font-style: italic;
      font-size: 24px; color: #252822; margin-top: 10px; text-align: center;
    }

    /* --- 19. timeline_strip (Morning -> Breeze -> Brass Glow) --- */
    .time-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 50px 56px 46px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .time-stack {
      display: flex; flex-direction: column; gap: 14px;
      flex: 1; min-height: 0; margin: 22px 0;
    }
    .time-band {
      flex: 1; position: relative; overflow: hidden; border: 1px solid var(--rule); min-height: 0;
    }
    .time-band img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .time-band-scrim {
      position: absolute; inset: 0;
      background: linear-gradient(90deg, rgba(17,23,20,0.72) 0%, rgba(17,23,20,0.18) 55%, rgba(17,23,20,0.08) 100%);
    }
    .time-overlay {
      position: absolute; left: 28px; bottom: 22px; color: #F7F5EF; z-index: 5;
    }
    .time-overlay strong { display: block; font-size: 18px; letter-spacing: 0.2em; text-transform: uppercase; color: #D9DFD3; }
    .time-overlay span { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 38px; line-height: 1.05; display: block; margin-top: 4px; }

    /* --- 20. editorial_qa (Reader Clinic Q&A) --- */
    .qa-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 60px 68px 52px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .qa-block { display: flex; gap: 22px; align-items: flex-start; padding: 20px 0; }
    .qa-glyph {
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 88px; line-height: 0.78; font-style: italic; flex-shrink: 0; width: 76px;
    }
    .qa-block h1 { font-size: 48px; line-height: 1.1; }
    .qa-block p { font-size: 26px; line-height: 1.46; }
    .qa-photo {
      height: 360px; width: 100%; overflow: hidden; border: 1px solid var(--rule); margin-top: 16px;
    }
    .qa-photo img { width: 100%; height: 100%; object-fit: cover; display: block; }

    /* --- 21. comparison_ledger (Permanent vs Portable) --- */
    .ledger-canvas {
      position: relative; width: 100%; height: 100%;
      padding: 56px 62px 50px; display: flex; flex-direction: column;
      justify-content: space-between; z-index: 10;
    }
    .ledger-table { margin: 26px 0 auto; border-top: 2px solid var(--fg); }
    .ledger-head, .ledger-row {
      display: grid; grid-template-columns: 1.05fr 1fr 1fr; gap: 18px;
      padding: 20px 0; border-bottom: 1px solid var(--rule); align-items: baseline;
    }
    .ledger-head {
      font-size: 16px; letter-spacing: 0.16em; text-transform: uppercase; font-weight: 600;
    }
    .ledger-row div:first-child { font-size: 18px; letter-spacing: 0.12em; text-transform: uppercase; opacity: 0.75; }
    .ledger-row div:nth-child(2) { font-size: 22px; opacity: 0.8; line-height: 1.32; }
    .ledger-row div:nth-child(3) { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 29px; font-weight: 600; line-height: 1.12; }
    .ledger-strip {
      display: grid; grid-template-columns: 1fr 1fr; gap: 16px; height: 280px; margin-top: 24px;
    }
    .ledger-strip div { overflow: hidden; border: 1px solid var(--rule); position: relative; }
    .ledger-strip img { width: 100%; height: 100%; object-fit: cover; display: block; }

    /* --- 22. story_editorial_list (9:16 Highlight tip card) --- */
    .slist-card {
      margin-top: 34px; border: 1px solid rgba(247,245,239,0.42);
      background: rgba(17,23,20,0.68); backdrop-filter: blur(8px);
      padding: 30px 30px 26px; display: flex; flex-direction: column; gap: 18px;
    }
    .slist-row {
      display: grid; grid-template-columns: 46px 1fr; gap: 14px; align-items: baseline;
      border-top: 1px solid rgba(247,245,239,0.22); padding-top: 14px;
    }
    .slist-row:first-child { border-top: none; padding-top: 0; }
    .slist-num { font-family: 'Cormorant Garamond', Georgia, serif; font-style: italic; font-size: 32px; color: #D9DFD3; }
    .slist-row strong { font-size: 24px; font-weight: 500; color: #F7F5EF; display: block; }
    .slist-row span { font-size: 20px; color: rgba(247,245,239,0.82); display: block; margin-top: 2px; line-height: 1.35; }
"""


def render_extra_archetype(
    archetype: str,
    spec: Dict[str, Any],
    t: Dict[str, str],
    palette: Dict[str, str],
    img_uri: str | None,
    secondary_img_uri: str | None,
    tertiary_img_uri: str | None,
    img_style: str,
    warmth_tint: float,
    vignette: float,
    scrim_opacity: float,
    aspect_ratio: str,
    format_editorial_text: Callable[[str], str],
    resolve_image_uri: Callable[[str | None], str | None],
) -> str | None:
    text = spec.get("text") or {}
    brand_name = html.escape(str(text.get("brand_name", "Aanganस")))
    kicker = html.escape(str(text.get("kicker", "ISSUE / DISPATCH")))
    eyebrow = html.escape(str(text.get("eyebrow", "PORTABLE BALCONY ARCHITECTURE")))
    headline_html = format_editorial_text(text.get("headline", ""))
    subline_html = format_editorial_text(text.get("subline", ""))
    cta = html.escape(str(text.get("cta", "Save for your next move.")))
    folio = html.escape(str(text.get("folio", "@aangans.com_")))
    coords = html.escape(str(text.get("coords", "19.0760° N · 72.8777° E")))
    stamp_top = html.escape(str(text.get("stamp_top", "MUMBAI")))
    stamp_bottom = html.escape(str(text.get("stamp_bottom", "50 SQ. FT.")))
    headline_scale = float(text.get("headline_scale", 1.0))
    offset_y = int(text.get("offset_y", 0))

    list_items = spec.get("items") or [
        {"num": "01", "title": "Interlocking Teak Tiles", "note": "Clicks flat over builder tile with zero adhesive."},
        {"num": "02", "title": "Railing Herb Planters", "note": "Lifts plants off the narrow 50 sq. ft. floor."},
        {"num": "03", "title": "Washable Linen Seating", "note": "Monsoon-ready covers that travel between leases."},
        {"num": "04", "title": "Clamp Brass Lighting", "note": "Warm dusk ambience without drilling into concrete."},
    ]
    swatches = spec.get("swatches") or [
        {"name": "Oiled Teak", "hex": "#8A5A36", "note": "Decking"},
        {"name": "Raw Linen", "hex": "#EDE6D8", "note": "Upholstery"},
        {"name": "Sage Leaf", "hex": "#A5B39B", "note": "Accents"},
        {"name": "Aged Brass", "hex": "#B48E54", "note": "Lanterns"},
    ]
    rows = spec.get("ledger_rows") or [
        {"label": "Deposit Risk", "old": "Drilling & glue", "new": "Zero-drill lift"},
        {"label": "Install Time", "old": "2–3 weeks", "new": "One afternoon"},
        {"label": "Moving Day", "old": "Left behind", "new": "Packs intact"},
        {"label": "Monsoon Care", "old": "Peeling paint", "new": "Oiled teak + drain"},
    ]

    sec = secondary_img_uri or img_uri
    ter = tertiary_img_uri or sec

    if archetype == "masthead_frame":
        return f"""
        <div class="mat-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="mat-photo-wrap">
            {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
            <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
          </div>
          <div class="mat-caption" style="transform:translateY({offset_y}px);">
            <p class="eyebrow" style="color:{t['accent']};">{eyebrow}</p>
            <h1 class="display" style="font-size:{int(56*headline_scale)}px;">{headline_html}</h1>
            <p class="subline" style="color:{t['muted']};">{subline_html}</p>
          </div>
          <footer class="folio">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "diptych_vertical":
        return f"""
        <div class="diptych-wrap" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <div class="diptych-photo">
            {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
            <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
            <div class="vignette" style="opacity:{vignette*0.5:.2f};"></div>
          </div>
          <div class="diptych-side">
            <div>
              <div class="masthead compact"><span class="brand">{brand_name}</span></div>
              <p class="diptych-spine" style="color:{t['accent']};">{kicker}</p>
            </div>
            <div class="diptych-copy" style="transform:translateY({offset_y}px);">
              <p class="eyebrow" style="color:{t['accent']};">{eyebrow}</p>
              <h1 class="display" style="font-size:{int(58*headline_scale)}px;">{headline_html}</h1>
              <p class="subline" style="color:{t['muted']};">{subline_html}</p>
            </div>
            <footer class="folio compact" style="flex-direction:column;align-items:flex-start;gap:8px;">
              <span class="cta">{cta}</span>
              <span style="opacity:0.75;">{folio}</span>
            </footer>
          </div>
        </div>
        """

    if archetype == "quote_monolith":
        return f"""
        <div class="quote-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="quote-body" style="transform:translateY({offset_y}px);">
            <div class="quote-mark" style="color:{t['accent']};">&ldquo;</div>
            <h1 class="display" style="font-size:{int(72*headline_scale)}px;">{headline_html}</h1>
            <div class="quote-attr">
              {f'<div class="quote-thumb"><img src="{img_uri}" style="{img_style}" alt="" /></div>' if img_uri else ''}
              <div>
                <p class="eyebrow" style="color:{t['accent']};margin-bottom:6px;">{eyebrow}</p>
                <p class="subline" style="color:{t['muted']};margin-top:0;font-size:24px;">{subline_html}</p>
              </div>
            </div>
          </div>
          <footer class="folio">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "checklist_index":
        rows_html = "".join(
            f"""
            <div class="check-row">
              <span class="check-num" style="color:{t['accent']};">{html.escape(str(it.get('num', f'0{i}')))}</span>
              <div>
                <strong>{html.escape(str(it.get('title', '')))}</strong>
                <span>{html.escape(str(it.get('note', '')))}</span>
              </div>
            </div>
            """
            for i, it in enumerate(list_items[:5], start=1)
        )
        return f"""
        <div class="check-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="check-banner">
            {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
          </div>
          <div>
            <p class="eyebrow" style="color:{t['accent']};margin-bottom:8px;">{eyebrow}</p>
            <h1 class="display" style="font-size:{int(50*headline_scale)}px;">{headline_html}</h1>
          </div>
          <div class="check-list">{rows_html}</div>
          <footer class="folio compact">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "arch_window":
        return f"""
        <div class="arch-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="arch-stage">
            <div class="arch-portal">
              {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
              <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
            </div>
          </div>
          <div class="arch-caption" style="transform:translateY({offset_y}px);">
            <p class="eyebrow" style="color:{t['accent']};margin-bottom:10px;">{eyebrow}</p>
            <h1 class="display" style="font-size:{int(56*headline_scale)}px;">{headline_html}</h1>
            <p class="subline" style="color:{t['muted']};">{subline_html}</p>
          </div>
          <footer class="folio">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "mosaic_triptych":
        return f"""
        <div class="mosaic-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="mosaic-grid">
            <div class="mosaic-cell hero">{f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}</div>
            <div class="mosaic-cell">{f'<img src="{sec}" style="width:100%;height:100%;object-fit:cover;" alt="" />' if sec else ''}</div>
            <div class="mosaic-cell">{f'<img src="{ter}" style="width:100%;height:100%;object-fit:cover;" alt="" />' if ter else ''}</div>
          </div>
          <div style="transform:translateY({offset_y}px);">
            <p class="eyebrow" style="color:{t['accent']};margin-bottom:8px;">{eyebrow}</p>
            <h1 class="display" style="font-size:{int(52*headline_scale)}px;">{headline_html}</h1>
            <p class="subline" style="color:{t['muted']};margin-top:10px;font-size:24px;">{subline_html}</p>
          </div>
          <footer class="folio compact">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "swatch_palette":
        sw_html = "".join(
            f"""
            <div class="swatch-card">
              <div class="swatch-chip" style="background:{html.escape(str(s.get('hex', '#D8D1C4')))};"></div>
              <strong>{html.escape(str(s.get('name', '')))}</strong>
              <span>{html.escape(str(s.get('note', '')))} · {html.escape(str(s.get('hex', '')))}</span>
            </div>
            """
            for s in swatches[:4]
        )
        return f"""
        <div class="swatch-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="swatch-hero">
            {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
          </div>
          <div style="transform:translateY({offset_y}px);">
            <p class="eyebrow" style="color:{t['accent']};margin-bottom:8px;">{eyebrow}</p>
            <h1 class="display" style="font-size:{int(52*headline_scale)}px;">{headline_html}</h1>
            <p class="subline" style="color:{t['muted']};margin-top:10px;font-size:24px;">{subline_html}</p>
          </div>
          <div class="swatch-row">{sw_html}</div>
          <footer class="folio compact">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "postcard_dispatch":
        return f"""
        <div class="post-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <div class="post-top">
            <div>
              <p class="brand" style="font-size:22px;letter-spacing:0.22em;text-transform:uppercase;">{brand_name}</p>
              <p class="kicker" style="font-size:17px;letter-spacing:0.18em;text-transform:uppercase;margin-top:6px;">{kicker}</p>
            </div>
            <div class="stamp-box" style="color:{t['accent']};">
              <div>{stamp_top}</div>
              <div style="font-weight:600;color:{t['fg']};">{stamp_bottom}</div>
            </div>
          </div>
          <div class="post-photo">
            {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
            <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
          </div>
          <div style="transform:translateY({offset_y}px);">
            <p class="coord-line" style="color:{t['accent']};">{coords}</p>
            <h1 class="display" style="font-size:{int(54*headline_scale)}px;">{headline_html}</h1>
            <p class="subline" style="color:{t['muted']};margin-top:12px;">{subline_html}</p>
          </div>
          <footer class="folio compact">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "floorplan_diagram":
        stroke = t["fg"]
        accent = t["accent"]
        return f"""
        <div class="fp-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div style="margin-top:20px;">
            <p class="eyebrow" style="color:{accent};margin-bottom:8px;">{eyebrow}</p>
            <h1 class="display" style="font-size:{int(52*headline_scale)}px;">{headline_html}</h1>
          </div>
          <div class="fp-diagram-box">
            <svg viewBox="0 0 760 440" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="50 square foot modular balcony plan">
              <!-- Outer wall / railing -->
              <rect x="60" y="60" width="640" height="310" fill="none" stroke="{stroke}" stroke-width="3"/>
              <!-- Teak deck slats -->
              <g stroke="{stroke}" stroke-opacity="0.25" stroke-width="1.5">
                {''.join(f'<line x1="{x}" y1="62" x2="{x}" y2="368"/>' for x in range(100, 700, 40))}
              </g>
              <!-- Railing herb planters -->
              <rect x="85" y="42" width="170" height="30" fill="{accent}" fill-opacity="0.24" stroke="{accent}" stroke-width="2"/>
              <rect x="290" y="42" width="170" height="30" fill="{accent}" fill-opacity="0.24" stroke="{accent}" stroke-width="2"/>
              <rect x="495" y="42" width="170" height="30" fill="{accent}" fill-opacity="0.24" stroke="{accent}" stroke-width="2"/>
              <text x="375" y="28" text-anchor="middle" font-size="16" letter-spacing="3" fill="{stroke}" font-family="DM Sans">RAILING HERB PLANTERS — 10 FT</text>
              <!-- Folding teak table -->
              <rect x="315" y="255" width="130" height="100" fill="{palette['sand']}" stroke="{stroke}" stroke-width="2.2"/>
              <text x="380" y="311" text-anchor="middle" font-size="14" letter-spacing="2" fill="{palette['obsidian']}" font-family="DM Sans">FOLD TABLE</text>
              <!-- Cane chairs -->
              <rect x="135" y="220" width="120" height="120" rx="6" fill="none" stroke="{stroke}" stroke-width="2.2"/>
              <text x="195" y="286" text-anchor="middle" font-size="14" letter-spacing="2" fill="{stroke}" font-family="DM Sans">CANE 01</text>
              <rect x="505" y="220" width="120" height="120" rx="6" fill="none" stroke="{stroke}" stroke-width="2.2"/>
              <text x="565" y="286" text-anchor="middle" font-size="14" letter-spacing="2" fill="{stroke}" font-family="DM Sans">CANE 02</text>
              <!-- Corner planters -->
              <circle cx="115" cy="128" r="36" fill="{accent}" fill-opacity="0.28" stroke="{accent}" stroke-width="2"/>
              <text x="115" y="133" text-anchor="middle" font-size="12" letter-spacing="1.5" fill="{stroke}" font-family="DM Sans">PALM</text>
              <circle cx="645" cy="128" r="32" fill="{accent}" fill-opacity="0.28" stroke="{accent}" stroke-width="2"/>
              <text x="645" y="133" text-anchor="middle" font-size="12" letter-spacing="1.5" fill="{stroke}" font-family="DM Sans">OLIVE</text>
              <!-- Clamp sconce callout -->
              <circle cx="380" cy="368" r="10" fill="{accent}"/>
              <!-- Sliding door bar -->
              <line x1="200" y1="370" x2="560" y2="370" stroke="{accent}" stroke-width="7"/>
              <text x="380" y="405" text-anchor="middle" font-size="15" letter-spacing="2.5" fill="{stroke}" font-family="DM Sans">SLIDING GLASS DOOR (ZERO DRILL)</text>
              <!-- Dimension marker -->
              <text x="34" y="220" text-anchor="middle" transform="rotate(-90 34 220)" font-size="16" letter-spacing="3" fill="{stroke}" font-family="DM Sans">5 FT DEPTH</text>
            </svg>
          </div>
          <div class="fp-specs">
            <div class="fp-spec"><strong>50 sq. ft.</strong><span>10 ft × 5 ft grid</span></div>
            <div class="fp-spec"><strong>0 drills</strong><span>Rental deposit safe</span></div>
            <div class="fp-spec"><strong>1 day</strong><span>Install or pack up</span></div>
          </div>
          <footer class="folio compact">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "magazine_toc":
        toc_entries = spec.get("toc_entries") or [
            {"pg": "01 / DATA", "title": "The Rental Shift", "desc": "Why 55% of Tier 1 flats arrive half-finished."},
            {"pg": "02 / SYSTEM", "title": "Four Portable Layers", "desc": "Teak, linen, vessels, and clamp lighting."},
            {"pg": "03 / CLIMATE", "title": "Monsoon Proofing", "desc": "Keeping timber calm through coastal rain."},
            {"pg": "04 / EDIT", "title": "Reader Makeovers", "desc": "Narrow 50 sq. ft. corners transformed."},
        ]
        entries_html = "".join(
            f"""
            <div class="toc-item">
              <div class="toc-pg" style="color:{t['accent']};">{html.escape(str(e.get('pg', '')))}</div>
              <strong>{html.escape(str(e.get('title', '')))}</strong>
              <span>{html.escape(str(e.get('desc', '')))}</span>
            </div>
            """
            for e in toc_entries[:4]
        )
        return f"""
        <div class="toc-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="toc-hero-row">
            <div class="toc-left">
              <div>
                <p class="eyebrow" style="color:{t['accent']};margin-bottom:6px;">{eyebrow}</p>
                <div class="toc-issue-num" style="color:{t['fg']};">{html.escape(str(text.get('stat', '04')))}</div>
              </div>
              <div class="toc-inset">
                {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
              </div>
            </div>
            <div class="toc-right">
              <h1 class="display" style="font-size:{int(46*headline_scale)}px;margin-bottom:16px;">{headline_html}</h1>
              {entries_html}
            </div>
          </div>
          <footer class="folio compact">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "polaroid_stack":
        left_note = html.escape(str(text.get("left_label", "Morning light, Bandra")))
        right_note = html.escape(str(text.get("right_label", "Evening breeze, Indiranagar")))
        return f"""
        <div class="polar-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="polar-stage">
            <div class="polar-card back">
              <div class="polar-img">{f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}</div>
              <p class="polar-note">{left_note}</p>
            </div>
            <div class="polar-card front">
              <div class="polar-img">{f'<img src="{sec}" style="width:100%;height:100%;object-fit:cover;" alt="" />' if sec else ''}</div>
              <p class="polar-note">{right_note}</p>
            </div>
          </div>
          <div style="text-align:center;transform:translateY({offset_y}px);">
            <p class="eyebrow" style="color:{t['accent']};margin-bottom:8px;">{eyebrow}</p>
            <h1 class="display" style="font-size:{int(50*headline_scale)}px;">{headline_html}</h1>
          </div>
          <footer class="folio compact">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "timeline_strip":
        bands = spec.get("timeline_bands") or [
            {"time": "07:00 IST", "title": "First light & filter coffee", "src": img_uri},
            {"time": "16:30 IST", "title": "Afternoon breeze through linen", "src": sec},
            {"time": "20:00 IST", "title": "Brass glow over the skyline", "src": ter},
        ]
        band_html = ""
        for b in bands[:3]:
            b_src = b.get("src")
            b_uri = b_src if (isinstance(b_src, str) and b_src.startswith("file://")) else resolve_image_uri(b_src) or img_uri
            band_html += f"""
            <div class="time-band">
              {f'<img src="{b_uri}" alt="" />' if b_uri else ''}
              <div class="time-band-scrim"></div>
              <div class="time-overlay">
                <strong>{html.escape(str(b.get('time', '')))}</strong>
                <span>{html.escape(str(b.get('title', '')))}</span>
              </div>
            </div>
            """
        return f"""
        <div class="time-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div style="margin-top:16px;">
            <p class="eyebrow" style="color:{t['accent']};margin-bottom:6px;">{eyebrow}</p>
            <h1 class="display" style="font-size:{int(48*headline_scale)}px;">{headline_html}</h1>
          </div>
          <div class="time-stack">{band_html}</div>
          <footer class="folio compact">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "editorial_qa":
        return f"""
        <div class="qa-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div style="margin:auto 0;transform:translateY({offset_y}px);">
            <p class="eyebrow" style="color:{t['accent']};margin-bottom:10px;">{eyebrow}</p>
            <div class="qa-block" style="border-top:1px solid var(--rule);">
              <span class="qa-glyph" style="color:{t['fg']};">Q.</span>
              <h1 class="display" style="font-size:{int(48*headline_scale)}px;">{headline_html}</h1>
            </div>
            <div class="qa-block" style="border-top:1px solid var(--rule);">
              <span class="qa-glyph" style="color:{t['accent']};">A.</span>
              <div>
                <p style="color:{t['muted']};">{subline_html}</p>
                {f'<div class="qa-photo"><img src="{img_uri}" style="{img_style}" alt="" /></div>' if img_uri else ''}
              </div>
            </div>
          </div>
          <footer class="folio">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "comparison_ledger":
        left_h = html.escape(str(text.get("left_label", "Permanent Build")))
        right_h = html.escape(str(text.get("right_label", "Aanganस Kit")))
        r_html = "".join(
            f"""
            <div class="ledger-row">
              <div>{html.escape(str(r.get('label', '')))}</div>
              <div>{html.escape(str(r.get('old', '')))}</div>
              <div style="color:{t['accent']};">{html.escape(str(r.get('new', '')))}</div>
            </div>
            """
            for r in rows[:4]
        )
        return f"""
        <div class="ledger-canvas" style="background:{t['bg']};color:{t['fg']};--rule:{t['rule']};">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div style="margin-top:20px;">
            <p class="eyebrow" style="color:{t['accent']};margin-bottom:8px;">{eyebrow}</p>
            <h1 class="display" style="font-size:{int(50*headline_scale)}px;">{headline_html}</h1>
          </div>
          <div class="ledger-table">
            <div class="ledger-head">
              <div>Detail</div>
              <div>{left_h}</div>
              <div style="color:{t['accent']};">{right_h}</div>
            </div>
            {r_html}
          </div>
          <div class="ledger-strip">
            <div>{f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}</div>
            <div>{f'<img src="{sec}" style="width:100%;height:100%;object-fit:cover;" alt="" />' if sec else ''}</div>
          </div>
          <footer class="folio compact">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    if archetype == "story_editorial_list":
        rows_html = "".join(
            f"""
            <div class="slist-row">
              <span class="slist-num">{html.escape(str(it.get('num', f'0{i}')))}</span>
              <div>
                <strong>{html.escape(str(it.get('title', '')))}</strong>
                <span>{html.escape(str(it.get('note', '')))}</span>
              </div>
            </div>
            """
            for i, it in enumerate(list_items[:3], start=1)
        )
        return f"""
        <div class="bleed-bg">
          {f'<img src="{img_uri}" style="{img_style}" alt="" />' if img_uri else ''}
          <div class="warmth-wash" style="opacity:{warmth_tint:.3f};"></div>
          <div class="vignette" style="opacity:{vignette:.2f};"></div>
          <div class="scrim-story" style="--scrim:{scrim_opacity:.2f};"></div>
        </div>
        <div class="shell story-safe" style="color:{palette['ivory']};--rule:rgba(247,245,239,0.34);">
          <header class="masthead">
            <span class="brand">{brand_name}</span>
            <span class="kicker">{kicker}</span>
          </header>
          <div class="story-center" style="transform:translateY({offset_y}px);">
            <p class="eyebrow" style="color:{palette['sage_tint']};">{eyebrow}</p>
            <h1 class="display" style="font-size:{int(74*headline_scale)}px;color:{palette['ivory']};">{headline_html}</h1>
            <div class="slist-card">{rows_html}</div>
          </div>
          <footer class="folio">
            <span class="cta">{cta}</span>
            <span>{folio}</span>
          </footer>
        </div>
        """

    return None
