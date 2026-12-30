import { NextResponse } from "next/server";
import { listQueueItems } from "@/lib/github";
import { publishQueuePost } from "@/lib/meta";

export const dynamic = "force-dynamic";
export const maxDuration = 300;

const DAILY_TOTAL = 4;
const VALID_SPLITS: ReadonlyArray<readonly [number, number]> = [
  [1, 3], // 1 feed, 3 stories
  [2, 2], // 2 feeds, 2 stories
  [3, 1], // 3 feeds, 1 story
];

function isStoryItem(archetype?: string, aspectRatio?: string, format?: unknown): boolean {
  if (format === "story") return true;
  if (archetype === "story_poll" || archetype === "story_editorial_list") return true;
  if (aspectRatio === "9:16" && archetype !== "reel_cover") return true;
  return false;
}

function getIstDateKey(date = new Date()): string {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(date);
}

function seededHash(str: string): number {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function pickDailySplit(dateKey: string): [number, number] {
  // Shuffle the 3 valid [feed, story] splits per 3-day block so days vary naturally
  // while keeping both Feed and Story strictly non-zero (always summing to 4).
  const epochDays = Math.floor(Date.parse(`${dateKey}T00:00:00Z`) / 86_400_000);
  const blockIndex = Math.floor(epochDays / VALID_SPLITS.length);
  const slotInBlock = ((epochDays % VALID_SPLITS.length) + VALID_SPLITS.length) % VALID_SPLITS.length;
  const order = [...VALID_SPLITS];
  let seed = seededHash(`aangans-split-block-${blockIndex}`);
  for (let i = order.length - 1; i > 0; i--) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const j = seed % (i + 1);
    [order[i], order[j]] = [order[j], order[i]];
  }
  return [order[slotInBlock][0], order[slotInBlock][1]];
}

function seededShuffle<T>(arr: T[], seedInput: string): T[] {
  const out = [...arr];
  let seed = seededHash(seedInput);
  for (let i = out.length - 1; i > 0; i--) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const j = seed % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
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

  const dateKey = searchParams.get("date") || getIstDateKey();

  try {
    const { items } = await listQueueItems();

    let picked: typeof items = [];
    let dailyPlan: Record<string, unknown> | undefined;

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

      const feedPool = eligible.filter((it) => !isStoryItem(it.archetype, it.aspect_ratio, it.raw.format));
      const storyPool = eligible.filter((it) => isStoryItem(it.archetype, it.aspect_ratio, it.raw.format));

      const [targetFeed, targetStory] = pickDailySplit(dateKey);

      let takeFeed = Math.min(targetFeed, feedPool.length);
      let takeStory = Math.min(targetStory, storyPool.length);

      // Guarantee neither is 0 when both pools have stock
      if (takeFeed === 0 && feedPool.length > 0) {
        takeFeed = 1;
        if (takeStory > 1) takeStory -= 1;
      }
      if (takeStory === 0 && storyPool.length > 0) {
        takeStory = 1;
        if (takeFeed > 1) takeFeed -= 1;
      }

      // Backfill up to DAILY_TOTAL (4) if one pool runs short
      let remaining = DAILY_TOTAL - (takeFeed + takeStory);
      while (remaining > 0 && takeFeed < feedPool.length) {
        takeFeed += 1;
        remaining -= 1;
      }
      while (remaining > 0 && takeStory < storyPool.length) {
        takeStory += 1;
        remaining -= 1;
      }

      const selected = [
        ...feedPool.slice(0, takeFeed),
        ...storyPool.slice(0, takeStory),
      ];
      picked = seededShuffle(selected, `aangans-order-${dateKey}`);

      const notes: string[] = [];
      if (storyPool.length === 0) notes.push("No queued Stories left; backfill only used Feed posts.");
      if (feedPool.length === 0) notes.push("No queued Feed posts left; backfill only used Stories.");
      if (picked.length < DAILY_TOTAL) {
        notes.push(`Only ${picked.length} eligible items remaining in queue (target ${DAILY_TOTAL}).`);
      }

      dailyPlan = {
        dateIst: dateKey,
        dailyTarget: DAILY_TOTAL,
        targetFeed,
        targetStory,
        actualFeed: takeFeed,
        actualStory: takeStory,
        remainingFeedAfter: Math.max(0, feedPool.length - takeFeed),
        remainingStoryAfter: Math.max(0, storyPool.length - takeStory),
        notes,
      };
    }

    if (picked.length === 0) {
      return NextResponse.json({
        ok: true,
        dryRun,
        dailyPlan,
        message: "Queue is clear. No eligible posts or stories waiting to publish.",
        published: [],
      });
    }

    if (dryRun) {
      return NextResponse.json({
        ok: true,
        dryRun: true,
        dailyPlan,
        wouldPublish: picked.map((p) => ({
          id: p.id,
          type: isStoryItem(p.archetype, p.aspect_ratio, p.raw.format) ? "story" : "feed",
          status: p.status,
          archetype: p.archetype,
          critic_score: p.critic_score,
        })),
      });
    }

    const summary = [];
    for (const candidate of picked) {
      const outcome = await publishQueuePost(candidate.id);
      summary.push({
        id: candidate.id,
        type: isStoryItem(candidate.archetype, candidate.aspect_ratio, candidate.raw.format) ? "story" : "feed",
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
      dailyPlan,
      published: summary,
    });
  } catch (err) {
    return NextResponse.json(
      { ok: false, error: err instanceof Error ? err.message : "Autopublish cron failed." },
      { status: 500 }
    );
  }
}
