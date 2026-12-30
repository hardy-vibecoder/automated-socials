import { NextResponse } from "next/server";
import { listQueueItems } from "@/lib/github";
import { publishQueuePost } from "@/lib/meta";

export const dynamic = "force-dynamic";

function isStoryItem(archetype?: string, aspectRatio?: string, format?: unknown): boolean {
  if (format === "story") return true;
  if (archetype === "story_poll") return true;
  if (aspectRatio === "9:16" && archetype !== "reel_cover") return true;
  return false;
}

export async function GET(req: Request) {
  const cronSecret = process.env.CRON_SECRET || "";
  if (cronSecret) {
    const authHeader = req.headers.get("authorization") || "";
    if (authHeader !== `Bearer ${cronSecret}`) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }
  }

  const { searchParams } = new URL(req.url);
  const dryRun = searchParams.get("dryRun") === "true";
  const idsParam = (searchParams.get("ids") || "").trim();
  const explicitIds = idsParam
    ? idsParam.split(",").map((s) => s.trim()).filter(Boolean)
    : [];

  try {
    const { items } = await listQueueItems();

    let picked: typeof items = [];
    if (explicitIds.length > 0) {
      picked = explicitIds
        .map((id) => items.find((it) => it.id === id))
        .filter((x): x is NonNullable<typeof x> => Boolean(x))
        .filter((item) => item.status !== "published" && Boolean(item.rendered_image));
    } else {
      // Candidates: approved first, then high-quality drafts (Critic >= 85)
      const eligible = items
        .filter((item) => {
          if (item.status === "approved") return true;
          if (item.status === "draft" && (item.critic_score ?? 0) >= 85) return true;
          return false;
        })
        .filter((item) => {
          // Never auto-publish a 9:16 Reel cover as a static photo without a video_url
          if (item.archetype === "reel_cover" && !item.raw.video_url) return false;
          return Boolean(item.rendered_image);
        })
        .sort((a, b) => {
          // Approved before draft, then oldest first (FIFO queue)
          if (a.status !== b.status) return a.status === "approved" ? -1 : 1;
          return a.id.localeCompare(b.id);
        });

      const nextFeed = eligible.find((it) => !isStoryItem(it.archetype, it.aspect_ratio, it.raw.format));
      const nextStory = eligible.find((it) => isStoryItem(it.archetype, it.aspect_ratio, it.raw.format));
      picked = [nextFeed, nextStory].filter((x): x is NonNullable<typeof x> => Boolean(x));
    }

    if (picked.length === 0) {
      return NextResponse.json({
        ok: true,
        dryRun,
        message: "Queue is clear. No eligible posts or stories waiting to publish.",
        published: [],
      });
    }

    if (dryRun) {
      return NextResponse.json({
        ok: true,
        dryRun: true,
        wouldPublish: picked.map((p) => ({
          id: p.id,
          type: isStoryItem(p.archetype, p.aspect_ratio, p.raw.format) ? "story" : "feed",
          status: p.status,
          critic_score: p.critic_score,
        })),
      });
    }

    const summary = [];
    for (const candidate of picked) {
      const outcome = await publishQueuePost(candidate.id);
      summary.push({
        id: candidate.id,
        ok: outcome.ok,
        platforms: outcome.publishedPlatforms,
        warnings: outcome.failedMessages,
        error: outcome.error,
      });
    }

    return NextResponse.json({
      ok: true,
      dryRun: false,
      ranAt: new Date().toISOString(),
      published: summary,
    });
  } catch (err) {
    return NextResponse.json(
      { ok: false, error: err instanceof Error ? err.message : "Autopublish cron failed." },
      { status: 500 }
    );
  }
}
