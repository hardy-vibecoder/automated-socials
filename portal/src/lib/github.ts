export interface RecommendedAudio {
  track: string;
  artist?: string;
  stage?: string;
  mood?: string;
  note?: string;
}

export interface QueueItem {
  id: string;
  path: string;
  sha: string;
  status: "draft" | "approved" | "rejected" | "published";
  pillar?: string;
  aspect_ratio?: string;
  archetype?: string;
  headline?: string;
  caption?: string;
  hashtags?: string[];
  recommended_audio?: RecommendedAudio | null;
  location_tag?: string | null;
  source_citation?: string | null;
  ai_disclosure_required?: boolean;
  rendered_image?: string | null;
  image_url?: string | null;
  scheduled_for?: string | null;
  published_at?: string | null;
  publish_results?: Record<string, unknown>;
  publish_errors?: Record<string, string>;
  critic_score?: number;
  critic_verdict?: string;
  raw: Record<string, unknown>;
}

const DEFAULT_REPO = "hardy-vibecoder/automated-socials";
const DEFAULT_BRANCH = "main";

function ghConfig() {
  const repo = process.env.GITHUB_REPO || DEFAULT_REPO;
  const branch = process.env.GITHUB_BRANCH || DEFAULT_BRANCH;
  const token = process.env.GITHUB_TOKEN || "";
  return { repo, branch, token };
}

function ghHeaders(token: string): HeadersInit {
  const headers: Record<string, string> = {
    Accept: "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  return headers;
}

function mapItem(
  entryPath: string,
  entryName: string,
  sha: string,
  parsed: Record<string, unknown>
): QueueItem {
  const renderedPath = typeof parsed.rendered_image === "string" ? parsed.rendered_image : null;
  const imageUrl = renderedPath
    ? `/api/media?path=${encodeURIComponent(renderedPath)}`
    : null;

  const rawErrors =
    parsed.publish_errors && typeof parsed.publish_errors === "object"
      ? (parsed.publish_errors as Record<string, string>)
      : undefined;

  return {
    id: String(parsed.id || entryName.replace(/\.json$/, "")),
    path: entryPath,
    sha,
    status: (parsed.status as QueueItem["status"]) || "draft",
    pillar: typeof parsed.pillar === "string" ? parsed.pillar : undefined,
    aspect_ratio: typeof parsed.aspect_ratio === "string" ? parsed.aspect_ratio : undefined,
    archetype: typeof parsed.archetype === "string" ? parsed.archetype : undefined,
    headline: typeof parsed.headline === "string" ? parsed.headline : undefined,
    caption: typeof parsed.caption === "string" ? parsed.caption : undefined,
    hashtags: Array.isArray(parsed.hashtags) ? (parsed.hashtags as string[]) : [],
    recommended_audio:
      parsed.recommended_audio && typeof parsed.recommended_audio === "object"
        ? (parsed.recommended_audio as RecommendedAudio)
        : null,
    location_tag: typeof parsed.location_tag === "string" ? parsed.location_tag : null,
    source_citation: typeof parsed.source_citation === "string" ? parsed.source_citation : null,
    ai_disclosure_required: Boolean(parsed.ai_disclosure_required),
    rendered_image: renderedPath,
    image_url: imageUrl,
    scheduled_for: typeof parsed.scheduled_for === "string" ? parsed.scheduled_for : null,
    published_at: typeof parsed.published_at === "string" ? parsed.published_at : null,
    publish_results:
      parsed.publish_results && typeof parsed.publish_results === "object"
        ? (parsed.publish_results as Record<string, unknown>)
        : undefined,
    publish_errors: rawErrors && Object.keys(rawErrors).length > 0 ? rawErrors : undefined,
    critic_score: typeof parsed.critic_score === "number" ? parsed.critic_score : undefined,
    critic_verdict: typeof parsed.critic_verdict === "string" ? parsed.critic_verdict : undefined,
    raw: parsed,
  };
}

export async function listQueueItems(): Promise<{ items: QueueItem[]; canWrite: boolean; repo: string }> {
  const { repo, branch, token } = ghConfig();
  const res = await fetch(
    `https://api.github.com/repos/${repo}/contents/content/queue?ref=${encodeURIComponent(branch)}`,
    { headers: ghHeaders(token), cache: "no-store" }
  );

  if (!res.ok) {
    throw new Error(`GitHub queue fetch failed (${res.status}).`);
  }

  const entries = (await res.json()) as Array<{
    name: string;
    path: string;
    sha: string;
    type: string;
  }>;

  const jsonFiles = entries.filter((e) => e.type === "file" && e.name.endsWith(".json"));
  const items: Array<QueueItem | null> = [];
  const batchSize = 12;
  for (let i = 0; i < jsonFiles.length; i += batchSize) {
    const slice = jsonFiles.slice(i, i + batchSize);
    const batch = await Promise.all(
      slice.map(async (entry): Promise<QueueItem | null> => {
        try {
          const fileRes = await fetch(
            `https://api.github.com/repos/${repo}/contents/${entry.path}?ref=${encodeURIComponent(branch)}`,
            { headers: ghHeaders(token), cache: "no-store" }
          );
          if (!fileRes.ok) return null;
          const fileData = (await fileRes.json()) as { content: string; sha: string };
          const decoded = Buffer.from(fileData.content, "base64").toString("utf-8");
          const parsed = JSON.parse(decoded) as Record<string, unknown>;
          return mapItem(entry.path, entry.name, fileData.sha, parsed);
        } catch {
          return null;
        }
      })
    );
    items.push(...batch);
  }

  const filtered = items
    .filter((x): x is QueueItem => x !== null)
    .sort((a, b) => b.id.localeCompare(a.id));

  return { items: filtered, canWrite: Boolean(token), repo };
}

export async function updateQueueItemStatus(
  id: string,
  status: "draft" | "approved" | "rejected"
): Promise<QueueItem> {
  const { repo, branch, token } = ghConfig();
  if (!token) {
    throw new Error("GITHUB_TOKEN is not configured in Vercel Environment Variables.");
  }

  const filePath = `content/queue/${id}.json`;
  const getRes = await fetch(
    `https://api.github.com/repos/${repo}/contents/${filePath}?ref=${encodeURIComponent(branch)}`,
    { headers: ghHeaders(token), cache: "no-store" }
  );
  if (!getRes.ok) {
    throw new Error(`Could not load post ${id}.`);
  }

  const fileData = (await getRes.json()) as { content: string; sha: string };
  const parsed = JSON.parse(
    Buffer.from(fileData.content, "base64").toString("utf-8")
  ) as Record<string, unknown>;

  parsed.status = status;
  parsed.reviewed_at = new Date().toISOString();

  const updatedContent = Buffer.from(JSON.stringify(parsed, null, 2) + "\n", "utf-8").toString(
    "base64"
  );

  const putRes = await fetch(`https://api.github.com/repos/${repo}/contents/${filePath}`, {
    method: "PUT",
    headers: {
      ...ghHeaders(token),
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      message: `chore(portal): mark ${id} as ${status}`,
      content: updatedContent,
      sha: fileData.sha,
      branch,
    }),
  });

  if (!putRes.ok) {
    throw new Error(`Could not save status update to GitHub (${putRes.status}).`);
  }

  const putData = (await putRes.json()) as { content: { sha: string } };
  return mapItem(filePath, `${id}.json`, putData.content.sha, parsed);
}
