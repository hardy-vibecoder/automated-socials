# Aanganस — Daily Agent Playbook (`"work"` / `"today"` / `"work for today"`)

Whenever the user sends **`"work"`**, **`"today"`**, or **`"work for today"`**, execute this complete editorial loop end-to-end without unnecessary follow-up questions:

## Brand Snapshot
- **Brand**: Aanganस (`@aangans.com_`) · Website: `https://aangan-seven.vercel.app/`
- **Aesthetic**: *Condé Nast Traveller* × *Architectural Digest India*. Forest `#183D32`, Ivory `#F7F5EF`, Terracotta `#8E5A42`, Sage `#A5B39B`. Fonts: `Cormorant Garamond` + `DM Sans`. **Zero emojis** in UI chrome, overlays, or default copy.
- **Core Angle**: **STRICTLY DELHI NCR** (South Delhi, Gurugram, Noida, Greater Noida, Faridabad, Indirapuram). Warm, unmistakably Indian home balconies (terracotta, marigold, tulsi, brass, handloom dhurrie, kulhad chai, sheesham jhula) — modular, zero-drill, portable decor around 50 sq. ft. built to drive calls & followers.
- **Portal**: `https://aangan-approval-portal.vercel.app` (password-protected editorial desk + Highlights view + direct Download JPG button + public JPEG proxy).
- **Auto-Post Schedule**: Daily Vercel Cron at **`19:30 IST` (`0 14 * * *` UTC)** — publishes **4 items per day** with a shuffled non-zero split (`1 Feed + 3 Stories`, `2 Feed + 2 Stories`, or `3 Feed + 1 Story`) from `content/queue/`.

## Daily Execution Steps
1. **Sync repo**: Run `git pull --rebase origin main`. Confirm git author is `hardy-vibecoder <amanmauryaftp90@gmail.com>` so Vercel hobby deploys never block.
2. **Check history & adaptation**: Inspect `content/queue/`, `analytics/playbook.md`, and `strategy/adaptive_weights.json` so today's posts rotate visual archetype, color theme, and photo (never duplicate recent silhouettes or photos).
3. **Research today's news & rising audio**:
   - Search the web for **current Indian real estate, architecture, monsoon/seasonal living, or Tier 1 urban lifestyle news** (cite real sources — never invent stats).
   - Check current rising/trending calm ambient audio suited to Indian home-decor Reels/Stories and refresh `strategy/audio_and_hashtags.json` when needed.
4. **Generate today's editorial package** (via `scripts/loop.py` using your own copywriting — **no `GEMINI_API_KEY` required**):
   - **Feed Posts (`4:5`)**: Maintain runway for **1–3 Feed posts/day** rendered at **2x Retina (`2160x2700`)** with crisp 4:4:4 `.jpg` sibling (grain strictly behind text), 5 India-specific hashtags (Instagram 2026 cap), city location tag, and Critic score `>= 85`.
   - **Instagram Stories (`9:16`)**: Maintain runway for **1–3 Stories/day** tagged with `"format": "story"` and `"highlight_group"` (`"Portable"`, `"50 Sq. Ft."`, `"Dispatches"`, or `"Inquire"`) so they publish strictly as Stories (`media_type="STORIES"`) and appear grouped in the Portal's **Highlights** tab.
   - *(Optional Friday Reel)*: Only generate a `reel_cover` with a Higgsfield storyboard + prompt + `ai_disclosure_required: true`. **Never auto-publish a `reel_cover` as a static Feed post without `video_url`.**
5. **Visually inspect**: Open every rendered PNG/JPG with `view_file` and verify mobile legibility, contrast, alignment, pin placement, and zero text/photo collisions before committing.
6. **Commit & push**: Commit to `main` as `hardy-vibecoder <amanmauryaftp90@gmail.com>` and push. Vercel Cron automatically picks up 4 queued items (shuffled non-zero Feed + Story split) at **`19:30 IST`** (or the user can review/approve/disapprove early on `https://aangan-approval-portal.vercel.app`).
7. **Brief summary**: Report what was created, its Critic score, news source cited, suggested rising audio, Highlight group, and target IST slot.

## Known Platform Limitations (Respect Always)
- **Instagram Highlights & Poll/Link stickers**: Meta's official Graph API does not allow creating Highlight albums or attaching interactive stickers programmatically. Publish clean Stories automatically, then file them into Highlights from Instagram's Archive using the Portal's **Highlights** tab.
- **Meta Token Renewal**: Refresh `META_ACCESS_TOKEN` every 60 days in Vercel Environment Variables.
- **No Automated Engagement Bots**: Do not automate comments, likes, or cold DMs (risks Meta spam restriction).
- **Reel Video**: Higgsfield Reels require attaching a generated MP4 `video_url` and toggling Meta's **AI-generated content label** (Dec 2026 mandate).
