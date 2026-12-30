import { NextResponse } from "next/server";
import { isAuthenticated } from "@/lib/auth";
import { updateQueueItemStatus } from "@/lib/github";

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
    // Fall back to original token
  }
  return token;
}

export async function POST(
  _req: Request,
  context: { params: Promise<{ id: string }> }
) {
  if (!(await isAuthenticated())) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { id } = await context.params;
  if (!/^[a-zA-Z0-9._-]+$/.test(id)) {
    return NextResponse.json({ error: "Invalid post id." }, { status: 400 });
  }

  const metaToken = (process.env.META_ACCESS_TOKEN || "").trim();
  const igId = (process.env.INSTAGRAM_BUSINESS_ACCOUNT_ID || "").trim();
  const fbId = (process.env.FACEBOOK_PAGE_ID || "").trim();

  if (!metaToken) {
    return NextResponse.json(
      {
        error:
          "META_ACCESS_TOKEN is missing in Vercel Environment Variables. Add META_ACCESS_TOKEN, INSTAGRAM_BUSINESS_ACCOUNT_ID, and FACEBOOK_PAGE_ID in Vercel Settings and redeploy.",
      },
      { status: 400 }
    );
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
    return NextResponse.json({ error: `Could not load ${filePath}` }, { status: 404 });
  }

  const fileData = (await getRes.json()) as { content: string; sha: string };
  const post = JSON.parse(
    Buffer.from(fileData.content, "base64").toString("utf-8")
  ) as Record<string, unknown>;

  const renderedPng = typeof post.rendered_image === "string" ? post.rendered_image : "";
  if (!renderedPng) {
    return NextResponse.json({ error: "Post has no rendered image." }, { status: 400 });
  }
  const renderedJpg = renderedPng.replace(/\.png$/i, ".jpg");
  const publicBase = (process.env.PUBLIC_MEDIA_BASE_URL || DEFAULT_PUBLIC_BASE).replace(/\/$/, "");
  const imageUrl =
    publicBase.includes("aangan-render")
      ? `${DEFAULT_PUBLIC_BASE}/${renderedJpg}`
      : `${publicBase}/${renderedJpg}`;

  const rawCaption = typeof post.caption === "string" ? post.caption.trim() : "";
  const hashtags = Array.isArray(post.hashtags) ? (post.hashtags as string[]) : [];
  const caption = hashtags.length > 0 ? `${rawCaption}\n\n${hashtags.join(" ")}` : rawCaption;
  const archetype = typeof post.archetype === "string" ? post.archetype : "";
  const isStory = archetype === "story_poll";
  const platforms = Array.isArray(post.platforms)
    ? (post.platforms as string[])
    : ["instagram", "facebook"];

  const results: Record<string, unknown> = {};
  const errors: Record<string, string> = {};

  if (platforms.includes("instagram") && igId) {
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

      // Wait for Instagram to finish fetching & processing the image container
      const creationId = createJson.id;
      for (let attempt = 0; attempt < 10; attempt++) {
        await new Promise((r) => setTimeout(r, 2500));
        const statusRes = await fetch(
          `${GRAPH_BASE}/${creationId}?fields=status_code,status&access_token=${encodeURIComponent(metaToken)}`,
          { cache: "no-store" }
        );
        if (statusRes.ok) {
          const statusJson = (await statusRes.json()) as { status_code?: string; status?: string };
          if (statusJson.status_code === "FINISHED") break;
          if (statusJson.status_code === "ERROR") {
            throw new Error(statusJson.status || "Instagram media processing failed.");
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
      results.instagram = pubJson;
    } catch (err) {
      errors.instagram = err instanceof Error ? err.message : String(err);
    }
  }

  if (platforms.includes("facebook") && fbId && !isStory) {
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
      results.facebook = fbJson;
    } catch (err) {
      errors.facebook = err instanceof Error ? err.message : String(err);
    }
  }

  if (Object.keys(results).length === 0) {
    return NextResponse.json(
      { error: "Publish failed.", errors, imageUrl },
      { status: 502 }
    );
  }

  // Persist published status back to GitHub
  post.status = "published";
  post.published_at = new Date().toISOString();
  post.publish_results = results;
  post.public_image_url = imageUrl;
  if (Object.keys(errors).length > 0) post.publish_errors = errors;

  const updatedContent = Buffer.from(JSON.stringify(post, null, 2) + "\n", "utf-8").toString(
    "base64"
  );
  if (ghToken) {
    await fetch(`https://api.github.com/repos/${repo}/contents/${filePath}`, {
      method: "PUT",
      headers: { ...ghHeaders(ghToken), "Content-Type": "application/json" },
      body: JSON.stringify({
        message: `chore(portal): publish ${id} live`,
        content: updatedContent,
        sha: fileData.sha,
        branch,
      }),
    });
  } else {
    // Keep TS import happy if ghToken is absent
    void updateQueueItemStatus;
  }

  return NextResponse.json({
    ok: true,
    results,
    errors,
    imageUrl,
  });
}
