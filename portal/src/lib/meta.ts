import type { QueueItem } from "@/lib/github";

const GRAPH_VERSION = process.env.META_GRAPH_VERSION || "v21.0";
const GRAPH_BASE = `https://graph.facebook.com/${GRAPH_VERSION}`;
const DEFAULT_PUBLIC_BASE = "https://aangan-approval-portal.vercel.app/public-media";

function ghHeaders(token: string): HeadersInit {
  const headers: Record<string, string> = {
    Accept: "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
  };
  if (token) headers.Authorization = `Bearer ${token}`;
  return headers;
}

async function getPageToken(pageId: string, token: string): Promise<string> {
  try {
    const r = await fetch(
      `${GRAPH_BASE}/${pageId}?fields=access_token&access_token=${encodeURIComponent(token)}`,
      { cache: "no-store" }
    );
    if (r.ok) {
      const data = (await r.json()) as { access_token?: string };
      if (data.access_token) return data.access_token;
    }
  } catch {
    // Fall back to supplied token
  }
  return token;
}

function friendlyMetaError(platform: "Instagram" | "Facebook", rawMsg: string): string {
  const lower = rawMsg.toLowerCase();
  if (lower.includes("expired") || lower.includes("invalid oauth") || lower.includes("session has expired")) {
    return `${platform} token expired. Refresh META_ACCESS_TOKEN in Vercel Settings.`;
  }
  if (lower.includes("permission") || lower.includes("authorized")) {
    return `${platform} permission missing. Re-check app scopes in Meta Explorer.`;
  }
  if (lower.includes("aspect ratio")) {
    return `${platform} rejected the image ratio. Feed posts require 4:5 to 1.91:1.`;
  }
  if (lower.includes("media id is not available")) {
    return `${platform} was still processing the image. Try again in a moment.`;
  }
  return `${platform}: ${rawMsg}`;
}

export interface PublishOutcome {
  ok: boolean;
  publishedPlatforms: string[];
  failedMessages: string[];
  imageUrl?: string;
  item?: QueueItem;
  error?: string;
}

export async function publishQueuePost(id: string): Promise<PublishOutcome> {
  const metaToken = (process.env.META_ACCESS_TOKEN || "").trim();
  const igId = (process.env.INSTAGRAM_BUSINESS_ACCOUNT_ID || "").trim();
  const fbId = (process.env.FACEBOOK_PAGE_ID || "").trim();

  if (!metaToken) {
    return {
      ok: false,
      publishedPlatforms: [],
      failedMessages: [],
      error: "Meta publishing is not configured yet. Add META_ACCESS_TOKEN in Vercel Environment Variables.",
    };
  }

  const repo = process.env.GITHUB_REPO || "hardy-vibecoder/automated-socials";
  const branch = process.env.GITHUB_BRANCH || "main";
  const ghToken = process.env.GITHUB_TOKEN || "";
  const filePath = `content/queue/${id}.json`;

  const getRes = await fetch(
    `https://api.github.com/repos/${repo}/contents/${filePath}?ref=${encodeURIComponent(branch)}`,
    { headers: ghHeaders(ghToken), cache: "no-store" }
  );
  if (!getRes.ok) {
    return {
      ok: false,
      publishedPlatforms: [],
      failedMessages: [],
      error: `Could not find post ${id} in GitHub.`,
    };
  }

  const fileData = (await getRes.json()) as { content: string; sha: string };
  const post = JSON.parse(
    Buffer.from(fileData.content, "base64").toString("utf-8")
  ) as Record<string, unknown>;

  const renderedPng = typeof post.rendered_image === "string" ? post.rendered_image : "";
  if (!renderedPng) {
    return {
      ok: false,
      publishedPlatforms: [],
      failedMessages: [],
      error: "This post does not have a rendered image yet.",
    };
  }

  const renderedJpg = renderedPng.replace(/\.png$/i, ".jpg");
  const publicBase = (process.env.PUBLIC_MEDIA_BASE_URL || DEFAULT_PUBLIC_BASE).replace(/\/$/, "");
  const imageUrl = publicBase.includes("aangan-render")
    ? `${DEFAULT_PUBLIC_BASE}/${renderedJpg}`
    : `${publicBase}/${renderedJpg}`;

  const rawCaption = typeof post.caption === "string" ? post.caption.trim() : "";
  const hashtags = Array.isArray(post.hashtags) ? (post.hashtags as string[]) : [];
  const caption = hashtags.length > 0 ? `${rawCaption}\n\n${hashtags.join(" ")}` : rawCaption;
  const archetype = typeof post.archetype === "string" ? post.archetype : "";
  const aspectRatio = typeof post.aspect_ratio === "string" ? post.aspect_ratio : "";
  const isStory =
    post.format === "story" ||
    archetype === "story_poll" ||
    archetype === "story_editorial_list" ||
    (aspectRatio === "9:16" && archetype !== "reel_cover");
  const platforms = Array.isArray(post.platforms)
    ? (post.platforms as string[])
    : isStory
      ? ["instagram"]
      : ["instagram", "facebook"];

  const existingResults =
    post.publish_results && typeof post.publish_results === "object"
      ? { ...(post.publish_results as Record<string, unknown>) }
      : {};
  const existingErrors =
    post.publish_errors && typeof post.publish_errors === "object"
      ? { ...(post.publish_errors as Record<string, string>) }
      : {};

  const newlyPublished: string[] = [];
  const failedMessages: string[] = [];

  if (platforms.includes("instagram") && igId && !existingResults.instagram) {
    try {
      const createParams = new URLSearchParams({
        image_url: imageUrl,
        access_token: metaToken,
      });
      if (isStory) {
        createParams.set("media_type", "STORIES");
      } else {
        createParams.set("caption", caption);
      }

      const createRes = await fetch(`${GRAPH_BASE}/${igId}/media`, {
        method: "POST",
        body: createParams,
      });
      const createJson = (await createRes.json()) as { id?: string; error?: { message?: string } };
      if (!createRes.ok || !createJson.id) {
        throw new Error(createJson.error?.message || `HTTP ${createRes.status}`);
      }

      const creationId = createJson.id;
      for (let attempt = 0; attempt < 12; attempt++) {
        await new Promise((r) => setTimeout(r, 2500));
        const statusRes = await fetch(
          `${GRAPH_BASE}/${creationId}?fields=status_code,status&access_token=${encodeURIComponent(metaToken)}`,
          { cache: "no-store" }
        );
        if (statusRes.ok) {
          const statusJson = (await statusRes.json()) as { status_code?: string; status?: string };
          if (statusJson.status_code === "FINISHED") break;
          if (statusJson.status_code === "ERROR") {
            throw new Error(statusJson.status || "Instagram failed to process image.");
          }
        }
      }

      const pubRes = await fetch(`${GRAPH_BASE}/${igId}/media_publish`, {
        method: "POST",
        body: new URLSearchParams({
          creation_id: creationId,
          access_token: metaToken,
        }),
      });
      const pubJson = (await pubRes.json()) as { id?: string; error?: { message?: string } };
      if (!pubRes.ok || !pubJson.id) {
        throw new Error(pubJson.error?.message || `HTTP ${pubRes.status}`);
      }

      existingResults.instagram = pubJson;
      delete existingErrors.instagram;
      newlyPublished.push("Instagram");
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      existingErrors.instagram = msg;
      failedMessages.push(friendlyMetaError("Instagram", msg));
    }
  }

  if (platforms.includes("facebook") && fbId && !isStory && !existingResults.facebook) {
    try {
      const fbToken = await getPageToken(fbId, metaToken);
      const fbRes = await fetch(`${GRAPH_BASE}/${fbId}/photos`, {
        method: "POST",
        body: new URLSearchParams({
          url: imageUrl,
          caption,
          access_token: fbToken,
        }),
      });
      const fbJson = (await fbRes.json()) as { id?: string; error?: { message?: string } };
      if (!fbRes.ok || !fbJson.id) {
        throw new Error(fbJson.error?.message || `HTTP ${fbRes.status}`);
      }

      existingResults.facebook = fbJson;
      delete existingErrors.facebook;
      newlyPublished.push("Facebook");
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      existingErrors.facebook = msg;
      failedMessages.push(friendlyMetaError("Facebook", msg));
    }
  }

  const allLive = Object.keys(existingResults);
  if (allLive.length === 0) {
    return {
      ok: false,
      publishedPlatforms: [],
      failedMessages,
      imageUrl,
      error: failedMessages[0] || "Could not publish to any platform.",
    };
  }

  const publishedAt =
    typeof post.published_at === "string" && post.published_at
      ? post.published_at
      : new Date().toISOString();

  post.status = "published";
  post.published_at = publishedAt;
  post.publish_results = existingResults;
  post.public_image_url = imageUrl;
  if (Object.keys(existingErrors).length > 0) {
    post.publish_errors = existingErrors;
  } else {
    delete post.publish_errors;
  }

  let nextSha = fileData.sha;
  if (ghToken) {
    const updatedContent = Buffer.from(JSON.stringify(post, null, 2) + "\n", "utf-8").toString(
      "base64"
    );
    const putRes = await fetch(`https://api.github.com/repos/${repo}/contents/${filePath}`, {
      method: "PUT",
      headers: { ...ghHeaders(ghToken), "Content-Type": "application/json" },
      body: JSON.stringify({
        message: `chore(portal): publish ${id} live`,
        content: updatedContent,
        sha: fileData.sha,
        branch,
      }),
    });
    if (putRes.ok) {
      const putData = (await putRes.json()) as { content: { sha: string } };
      nextSha = putData.content.sha;
    }
  }

  const item: QueueItem = {
    id,
    path: filePath,
    sha: nextSha,
    status: "published",
    pillar: typeof post.pillar === "string" ? post.pillar : undefined,
    aspect_ratio: typeof post.aspect_ratio === "string" ? post.aspect_ratio : undefined,
    archetype: archetype || undefined,
    headline: typeof post.headline === "string" ? post.headline : undefined,
    caption: typeof post.caption === "string" ? post.caption : undefined,
    hashtags,
    recommended_audio:
      post.recommended_audio && typeof post.recommended_audio === "object"
        ? (post.recommended_audio as QueueItem["recommended_audio"])
        : null,
    location_tag: typeof post.location_tag === "string" ? post.location_tag : null,
    source_citation: typeof post.source_citation === "string" ? post.source_citation : null,
    ai_disclosure_required: Boolean(post.ai_disclosure_required),
    rendered_image: renderedPng,
    image_url: `/api/media?path=${encodeURIComponent(renderedPng)}`,
    scheduled_for: typeof post.scheduled_for === "string" ? post.scheduled_for : null,
    published_at: publishedAt,
    publish_results: existingResults,
    publish_errors: Object.keys(existingErrors).length > 0 ? existingErrors : undefined,
    critic_score: typeof post.critic_score === "number" ? post.critic_score : undefined,
    critic_verdict: typeof post.critic_verdict === "string" ? post.critic_verdict : undefined,
    raw: post,
  };

  return {
    ok: true,
    publishedPlatforms: newlyPublished.length > 0 ? newlyPublished : allLive.map((p) => p[0].toUpperCase() + p.slice(1)),
    failedMessages,
    imageUrl,
    item,
  };
}
