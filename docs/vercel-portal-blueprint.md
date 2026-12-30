# Vercel Approval Portal & Studio Blueprint

Once Vercel is connected, we can deploy a dedicated **password-protected Aangan Editorial Portal** (`portal/` or separate Vercel project connected to `hardy-vibecoder/automated-socials`) so you can approve, disapprove, tweak copy/photo grading, and inspect critic scores from **any phone or laptop screen**.

## Security Model (Simple, Strong, Zero Database Required)
- Environment variables in Vercel Project Settings:
  - `APPROVAL_PORTAL_PASSWORD`: Master login passcode (hashed/compared via `crypto.timingSafeEqual`).
  - `SESSION_SECRET`: 32-byte random HMAC secret for signed `HttpOnly`, `Secure`, `SameSite=Lax` session cookies.
  - `GITHUB_TOKEN`: Fine-grained PAT scoped **only** to `contents:write` on `hardy-vibecoder/automated-socials`.
  - `GITHUB_REPO`: `hardy-vibecoder/automated-socials`
  - `GITHUB_BRANCH`: `main`
- Every API route (`/api/queue`, `/api/queue/[id]/status`, `/api/queue/[id]/spec`) verifies the signed session cookie before reading or mutating GitHub files.

## Screens & Flows
1. **Login Gate (`/login`)**: Minimal ivory-and-forest passcode screen (zero emojis, zero sign-up clutter).
2. **Editorial Queue (`/`)**:
   - Mobile-first cards showing rendered `4:5` / `9:16` preview from `assets/rendered/`, Critic Score badge (`96/100 PASS`), Pillar, Scheduled IST slot, Verified Source citation, AI Disclosure flag (for Higgsfield Reels), and 3-column Instagram grid preview tab.
   - One-tap actions: **Approve** (`status: "approved"`), **Disapprove / Archive** (`status: "rejected"`), **Edit in Studio**.
3. **Inline Canva-like Studio (`/edit/[id]`)**:
   - Embedded version of `studio/index.html` pre-loaded with the draft's `design_spec` JSON.
   - Save commits the updated `design_spec` back to `content/queue/<id>.json` and triggers `generate.yml` or re-render workflow on GitHub Actions.
4. **Insights & Playbook Tab (`/insights`)**:
   - Visualizes `analytics/insights.csv` and current `strategy/adaptive_weights.json` (save rate, send rate, winning pillars).

## Why GitHub as the Backend Works Well for a Pilot
- Zero database cost and full audit trail of every approval, disapproval, and design revision in Git history.
- `publish.yml` automatically picks up any file whose `"status"` changes to `"approved"`.
