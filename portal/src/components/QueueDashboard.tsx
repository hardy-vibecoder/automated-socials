"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import type { QueueItem } from "@/lib/github";

type TabKey = "queue" | "posts" | "stories" | "ad-banners" | "published" | "scratched" | "highlights" | "rejected" | "all";

function formatIST(iso?: string | null): string {
  if (!iso) return "";
  try {
    return new Intl.DateTimeFormat("en-IN", {
      day: "numeric",
      month: "short",
      hour: "numeric",
      minute: "2-digit",
      hour12: true,
      timeZone: "Asia/Kolkata",
    }).format(new Date(iso)) + " IST";
  } catch {
    return "";
  }
}

function isStory(item: QueueItem): boolean {
  return (
    item.raw.format === "story" ||
    item.archetype === "story_poll" ||
    item.archetype === "story_editorial_list" ||
    item.archetype === "conversion_ad_story" ||
    (item.aspect_ratio === "9:16" && item.archetype !== "reel_cover")
  );
}

function isAdBanner(item: QueueItem): boolean {
  const arch = (item.archetype || "").toLowerCase();
  const pillar = (item.pillar || "").toLowerCase();
  const campaign = typeof item.raw.campaign === "string" ? item.raw.campaign.toLowerCase() : "";
  return (
    arch.startsWith("conversion_ad_") ||
    pillar.includes("conversion ad") ||
    pillar.includes("coming soon") ||
    campaign.includes("delhi_ncr_conversion") ||
    campaign.includes("coming_soon") ||
    item.id.startsWith("ncr-ad-") ||
    item.id.startsWith("soon-")
  );
}

function isScratched(item: QueueItem): boolean {
  return item.status === "published" || Boolean(item.raw.scratched);
}

function highlightGroup(item: QueueItem): string {
  if (typeof item.raw.highlight_group === "string" && item.raw.highlight_group.trim()) {
    return item.raw.highlight_group.trim();
  }
  const pillar = (item.pillar || "").toLowerCase();
  if (pillar.includes("portable")) return "Portable";
  if (pillar.includes("50 sq")) return "50 Sq. Ft.";
  if (pillar.includes("coming soon")) return "Coming Soon";
  if (pillar.includes("story") || pillar.includes("clinic")) return "Dispatches";
  return "Dispatches";
}

function formatPlatformList(platforms: string[]): string {
  if (platforms.length === 0) return "";
  if (platforms.length === 1) return platforms[0];
  return `${platforms.slice(0, -1).join(", ")} and ${platforms[platforms.length - 1]}`;
}

export function QueueDashboard({
  initialItems,
  canWrite,
}: {
  initialItems: QueueItem[];
  canWrite: boolean;
  repo: string;
}) {
  const router = useRouter();
  const [items, setItems] = useState<QueueItem[]>(initialItems);
  const [tab, setTab] = useState<TabKey>(() => {
    const hasQueue = initialItems.some((i) => i.status === "draft" || i.status === "approved");
    return hasQueue ? "queue" : "published";
  });
  const [busyId, setBusyId] = useState<string | null>(null);
  const [banner, setBanner] = useState<{ tone: "ok" | "warn" | "error"; text: string } | null>(null);

  const queueItems = items.filter((i) => i.status === "draft" || i.status === "approved");
  const publishedItems = items
    .filter((i) => i.status === "published")
    .sort((a, b) => (b.published_at || b.id).localeCompare(a.published_at || a.id));
  const scratchedItems = items
    .filter((i) => isScratched(i))
    .sort((a, b) => (b.published_at || b.id).localeCompare(a.published_at || a.id));
  const rejectedItems = items.filter((i) => i.status === "rejected");
  const storyItems = items.filter((i) => isStory(i));
  const adBannerItems = items.filter((i) => isAdBanner(i));
  const postItems = items.filter((i) => !isStory(i) && !isAdBanner(i));

  const visible =
    tab === "queue"
      ? queueItems
      : tab === "posts"
      ? postItems
      : tab === "stories"
      ? storyItems
      : tab === "ad-banners"
      ? adBannerItems
      : tab === "published"
      ? publishedItems
      : tab === "scratched"
      ? scratchedItems
      : tab === "rejected"
      ? rejectedItems
      : tab === "highlights"
      ? storyItems
      : items;

  const groupedHighlights = storyItems.reduce<Record<string, QueueItem[]>>((acc, item) => {
    const g = highlightGroup(item);
    acc[g] = acc[g] || [];
    acc[g].push(item);
    return acc;
  }, {});

  async function setStatus(id: string, status: "draft" | "approved" | "rejected") {
    setBusyId(id);
    setBanner(null);
    try {
      const res = await fetch(`/api/queue/${encodeURIComponent(id)}/status`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status }),
      });
      const data = (await res.json()) as { item?: QueueItem; error?: string };
      if (!res.ok || !data.item) {
        setBanner({ tone: "error", text: data.error || "Could not update this item right now." });
        return;
      }
      setItems((prev) => prev.map((it) => (it.id === id ? data.item! : it)));
      if (status === "approved") {
        await publishNow(id);
      } else if (status === "rejected") {
        setBanner({ tone: "ok", text: "Moved to Rejected." });
      } else {
        setBanner({ tone: "ok", text: "Restored to Queue." });
      }
    } catch {
      setBanner({ tone: "error", text: "Connection interrupted. Please try again." });
    } finally {
      setBusyId(null);
    }
  }

  async function publishNow(id: string) {
    setBusyId(id);
    setBanner(null);
    try {
      const res = await fetch(`/api/queue/${encodeURIComponent(id)}/publish`, {
        method: "POST",
      });
      const data = (await res.json()) as {
        ok?: boolean;
        publishedPlatforms?: string[];
        warnings?: string[];
        error?: string;
        item?: QueueItem;
      };
      if (!res.ok || !data.ok || !data.item) {
        setBanner({
          tone: "error",
          text: data.error || "Could not publish this item right now.",
        });
        return;
      }
      setItems((prev) => prev.map((it) => (it.id === id ? data.item! : it)));
      const where = formatPlatformList(data.publishedPlatforms || []);
      const warnList = (data.warnings || []).filter(Boolean);
      if (warnList.length > 0) {
        setBanner({
          tone: "warn",
          text: `Live on ${where}. One platform needs attention: ${warnList.join(" ")}`,
        });
      } else {
        setBanner({
          tone: "ok",
          text: `Published live on ${where}. Moved to Published Archive.`,
        });
      }
    } catch {
      setBanner({ tone: "error", text: "Connection interrupted while publishing." });
    } finally {
      setBusyId(null);
    }
  }

  async function copyCaption(item: QueueItem) {
    const text = [
      item.caption || "",
      item.hashtags && item.hashtags.length > 0 ? `\n${item.hashtags.join(" ")}` : "",
    ]
      .join("\n")
      .trim();
    try {
      await navigator.clipboard.writeText(text);
      setBanner({ tone: "ok", text: "Caption and hashtags copied." });
    } catch {
      setBanner({ tone: "warn", text: "Long-press the caption text to copy it." });
    }
  }

  async function handleLogout() {
    await fetch("/api/auth/logout", { method: "POST" });
    router.push("/login");
    router.refresh();
  }

  return (
    <>
      <header className="topbar">
        <div className="brand-mark">
          <strong>Aanganस</strong>
          <span>Editorial Desk</span>
        </div>
        <div className="topbar-right">
          <button type="button" className="btn btn-ghost-light" onClick={handleLogout}>
            Sign Out
          </button>
        </div>
      </header>

      <section className="status-strip" aria-label="Autopilot status">
        <div className="status-inner">
          <div className="stat-chip">
            <span>Queue</span>
            <strong>{queueItems.length}</strong>
          </div>
          <div className="stat-chip">
            <span>Published</span>
            <strong>{publishedItems.length}</strong>
          </div>
          <div className="stat-chip">
            <span>Stories</span>
            <strong>{storyItems.length}</strong>
          </div>
          <div className="stat-chip schedule">
            <span>Auto-Post</span>
            <strong>4/day · 19:30 IST</strong>
          </div>
        </div>
      </section>

      <main className="container">
        {!canWrite ? (
          <div className="banner banner-warn">
            Read-only mode. Add your GitHub token in Vercel settings to save approvals and publish posts.
          </div>
        ) : null}

        {banner ? (
          <div className={`banner banner-${banner.tone}`} role="status">
            <span>{banner.text}</span>
            <button
              type="button"
              className="banner-close"
              aria-label="Dismiss message"
              onClick={() => setBanner(null)}
            >
              Close
            </button>
          </div>
        ) : null}

        <div className="tabs" role="tablist" aria-label="Editorial views">
          <button type="button" role="tab" className="tab-btn" data-active={tab === "queue"} onClick={() => setTab("queue")}>
            Queue ({queueItems.length})
          </button>
          <button type="button" role="tab" className="tab-btn" data-active={tab === "posts"} onClick={() => setTab("posts")}>
            Posts ({postItems.length})
          </button>
          <button type="button" role="tab" className="tab-btn" data-active={tab === "stories"} onClick={() => setTab("stories")}>
            Stories ({storyItems.length})
          </button>
          <button type="button" role="tab" className="tab-btn" data-active={tab === "ad-banners"} onClick={() => setTab("ad-banners")}>
            Ad Banners ({adBannerItems.length})
          </button>
          <button type="button" role="tab" className="tab-btn" data-active={tab === "published"} onClick={() => setTab("published")}>
            Published ({publishedItems.length})
          </button>
          <button type="button" role="tab" className="tab-btn" data-active={tab === "scratched"} onClick={() => setTab("scratched")}>
            Scratched ({scratchedItems.length})
          </button>
          <button type="button" role="tab" className="tab-btn" data-active={tab === "all"} onClick={() => setTab("all")}>
            All ({items.length})
          </button>
          <button type="button" role="tab" className="tab-btn" data-active={tab === "highlights"} onClick={() => setTab("highlights")}>
            Highlights ({storyItems.length})
          </button>
          <button type="button" role="tab" className="tab-btn" data-active={tab === "rejected"} onClick={() => setTab("rejected")}>
            Rejected ({rejectedItems.length})
          </button>
        </div>

        <div className="filter-meta">
          <span>
            Showing {tab === "highlights" ? storyItems.length : visible.length} of {items.length} assets
          </span>
          <button
            type="button"
            className="btn"
            style={{ padding: "6px 12px", fontSize: 10 }}
            onClick={() => window.location.reload()}
          >
            Refresh
          </button>
        </div>

        {tab === "highlights" ? (
          <section className="highlights-wrap">
            <p className="highlights-note">
              Stories publish automatically as 9:16 Instagram Stories. Instagram does not allow external apps to create Highlight albums directly, so tap any published Story in your Instagram Archive and file it under its matching Highlight below.
            </p>
            {Object.keys(groupedHighlights).length === 0 ? (
              <div className="empty-state">
                <h2>No Stories Yet</h2>
                <p>When you say &ldquo;work for today&rdquo; in Antigravity, today&rsquo;s Story sequence will appear grouped here by Highlight album.</p>
              </div>
            ) : (
              Object.entries(groupedHighlights).map(([group, groupItems]) => (
                <div className="highlight-group" key={group}>
                  <div className="highlight-head">
                    <h2>{group}</h2>
                    <span>{groupItems.length} {groupItems.length === 1 ? "Story" : "Stories"}</span>
                  </div>
                  <div className="grid">
                    {groupItems.map((item) => (
                      <PostCard
                        key={item.id}
                        item={item}
                        busyId={busyId}
                        onApprove={() => setStatus(item.id, "approved")}
                        onReject={() => setStatus(item.id, "rejected")}
                        onRestore={() => setStatus(item.id, "draft")}
                        onPublish={() => publishNow(item.id)}
                        onCopy={() => copyCaption(item)}
                      />
                    ))}
                  </div>
                </div>
              ))
            )}
          </section>
        ) : visible.length === 0 ? (
          <div className="empty-state">
            <h2>{tab === "queue" ? "Queue Is Clear" : `No ${tab} items yet`}</h2>
            <p>
              {tab === "queue"
                ? "All current drafts are live. Send \"work for today\" in Antigravity to research fresh news, design tomorrow's post and Stories, and line them up for the 19:30 IST auto-post."
                : "Items will appear here automatically as you review and publish."}
            </p>
          </div>
        ) : (
          <section className="grid">
            {visible.map((item) => (
              <PostCard
                key={item.id}
                item={item}
                busyId={busyId}
                onApprove={() => setStatus(item.id, "approved")}
                onReject={() => setStatus(item.id, "rejected")}
                onRestore={() => setStatus(item.id, "draft")}
                onPublish={() => publishNow(item.id)}
                onCopy={() => copyCaption(item)}
              />
            ))}
          </section>
        )}
      </main>
    </>
  );
}

function PostCard({
  item,
  busyId,
  onApprove,
  onReject,
  onRestore,
  onPublish,
  onCopy,
}: {
  item: QueueItem;
  busyId: string | null;
  onApprove: () => void;
  onReject: () => void;
  onRestore: () => void;
  onPublish: () => void;
  onCopy: () => void;
}) {
  const story = isStory(item);
  const adBanner = isAdBanner(item);
  const scratched = isScratched(item);
  const igLive = Boolean(item.publish_results?.instagram);
  const fbLive = Boolean(item.publish_results?.facebook);
  const igMissingOnPublished =
    item.status === "published" && !igLive && (item.raw.platforms as string[] | undefined)?.includes("instagram") !== false;
  const fbMissingOnPublished =
    item.status === "published" && !story && !fbLive && (item.raw.platforms as string[] | undefined)?.includes("facebook") !== false;
  const isReelCoverOnly = item.archetype === "reel_cover" && !item.raw.video_url;
  const busy = busyId === item.id;

  return (
    <article className={`card${scratched ? " card-scratched" : ""}`}>
      <div className="card-media" data-story={story ? "true" : "false"}>
        {item.image_url ? (
          <img src={item.image_url} alt={item.headline || item.id} />
        ) : (
          <div className="card-media-empty">
            Preview pending
            <br />
            {item.aspect_ratio || "4:5"}
          </div>
        )}
        <span className="media-type-pill">
          {story ? `Story • ${highlightGroup(item)}` : adBanner ? "Ad Banner" : isReelCoverOnly ? "Reel Cover" : "Feed Post"}
        </span>
        {scratched ? <span className="scratched-pill">Scratched</span> : null}
      </div>

      <div className="card-body">
        <div className="meta-row">
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            {item.status === "published" ? (
              <>
                <span className="badge badge-scratched">Scratched</span>
                {igLive ? <span className="badge badge-live">Instagram Live</span> : null}
                {fbLive ? <span className="badge badge-live">Facebook Live</span> : null}
                {!igLive && !fbLive ? <span className="badge badge-live">Published</span> : null}
              </>
            ) : (
              <span
                className={`badge ${
                  item.status === "approved"
                    ? "badge-approved"
                    : item.status === "rejected"
                    ? "badge-rejected"
                    : ""
                }`}
              >
                {item.status}
              </span>
            )}
          </div>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            {typeof item.critic_score === "number" ? (
              <span className="badge">Score {item.critic_score}</span>
            ) : null}
            {item.ai_disclosure_required ? (
              <span className="badge badge-ai">AI Label</span>
            ) : null}
          </div>
        </div>

        <p className="eyebrow-line">
          {item.pillar || "Editorial"}
          {item.location_tag ? ` / ${item.location_tag}` : ""}
        </p>

        <h2 className={`card-title${scratched ? " title-scratched" : ""}`}>{item.headline || item.id}</h2>

        {item.status === "published" && item.published_at ? (
          <p className="published-meta">Published {formatIST(item.published_at)}</p>
        ) : item.scheduled_for ? (
          <p className="published-meta">Target slot {formatIST(item.scheduled_for)}</p>
        ) : null}

        {item.caption ? <p className="caption">{item.caption}</p> : null}

        {item.hashtags && item.hashtags.length > 0 ? (
          <p className="tag-line">{item.hashtags.join(" ")}</p>
        ) : null}

        {item.recommended_audio ? (
          <div className="info-box">
            <strong>Suggested Audio</strong>
            {item.recommended_audio.track}
            {item.recommended_audio.artist ? ` — ${item.recommended_audio.artist}` : ""}
          </div>
        ) : null}

        {isReelCoverOnly && item.status !== "published" ? (
          <div className="info-box info-box-warn">
            <strong>Video Needed</strong>
            Attach your Higgsfield clip before publishing to Reels.
          </div>
        ) : null}

        <div className="actions">
          {item.status === "draft" ? (
            <>
              <button type="button" className="btn btn-primary" disabled={busy} onClick={onApprove}>
                {busy ? "Publishing..." : "Approve & Post"}
              </button>
              <button type="button" className="btn btn-danger" disabled={busy} onClick={onReject}>
                Disapprove
              </button>
            </>
          ) : null}

          {item.status === "approved" ? (
            <>
              <button type="button" className="btn btn-primary" disabled={busy} onClick={onPublish}>
                {busy ? "Publishing..." : "Publish Now"}
              </button>
              <button type="button" className="btn btn-danger" disabled={busy} onClick={onReject}>
                Disapprove
              </button>
            </>
          ) : null}

          {item.status === "published" && (igMissingOnPublished || fbMissingOnPublished) ? (
            <button type="button" className="btn btn-primary" disabled={busy} onClick={onPublish}>
              {busy ? "Retrying..." : igMissingOnPublished ? "Retry Instagram" : "Retry Facebook"}
            </button>
          ) : null}

          {item.status === "rejected" ? (
            <button type="button" className="btn" disabled={busy} onClick={onRestore}>
              Restore to Queue
            </button>
          ) : null}

          {item.rendered_image ? (
            <a
              className="btn"
              href={`/api/media?path=${encodeURIComponent(item.rendered_image.replace(/\.png$/i, ".jpg"))}&download=1`}
              download
            >
              Download JPG
            </a>
          ) : null}

          <button type="button" className="btn" onClick={onCopy}>
            Copy Text
          </button>
        </div>
      </div>
    </article>
  );
}
