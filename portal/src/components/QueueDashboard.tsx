"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import type { QueueItem } from "@/lib/github";

type Filter = "all" | "draft" | "approved" | "rejected" | "published";

export function QueueDashboard({
  initialItems,
  canWrite,
  repo,
}: {
  initialItems: QueueItem[];
  canWrite: boolean;
  repo: string;
}) {
  const router = useRouter();
  const [items, setItems] = useState<QueueItem[]>(initialItems);
  const [filter, setFilter] = useState<Filter>("all");
  const [busyId, setBusyId] = useState<string | null>(null);
  const [message, setMessage] = useState<string>("");

  const counts = {
    all: items.length,
    draft: items.filter((i) => i.status === "draft").length,
    approved: items.filter((i) => i.status === "approved").length,
    rejected: items.filter((i) => i.status === "rejected").length,
    published: items.filter((i) => i.status === "published").length,
  };

  const visible =
    filter === "all" ? items : items.filter((i) => i.status === filter);

  async function setStatus(id: string, status: "draft" | "approved" | "rejected") {
    setBusyId(id);
    setMessage("");
    try {
      const res = await fetch(`/api/queue/${encodeURIComponent(id)}/status`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status }),
      });
      const data = (await res.json()) as { item?: QueueItem; error?: string };
      if (!res.ok || !data.item) {
        setMessage(data.error || "Update failed.");
        return;
      }
      setItems((prev) => prev.map((it) => (it.id === id ? data.item! : it)));
      if (status === "approved") {
        await publishNow(id);
      } else {
        setMessage(`Updated ${id} to ${status}.`);
      }
    } catch {
      setMessage("Network error while updating GitHub.");
    } finally {
      setBusyId(null);
    }
  }

  async function publishNow(id: string) {
    setBusyId(id);
    setMessage("");
    try {
      const res = await fetch(`/api/queue/${encodeURIComponent(id)}/publish`, {
        method: "POST",
      });
      const data = (await res.json()) as {
        ok?: boolean;
        error?: string;
        errors?: Record<string, string>;
        results?: Record<string, unknown>;
      };
      if (!res.ok || !data.ok) {
        const detail = data.errors ? ` (${JSON.stringify(data.errors)})` : "";
        setMessage((data.error || "Publish failed.") + detail);
        return;
      }
      setItems((prev) =>
        prev.map((it) => (it.id === id ? { ...it, status: "published" } : it))
      );
      const okTargets = Object.keys(data.results || {}).join(", ");
      const errTargets = data.errors ? ` | Warnings: ${JSON.stringify(data.errors)}` : "";
      setMessage(`Published ${id} live to: ${okTargets}.${errTargets}`);
    } catch {
      setMessage("Network error while publishing.");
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
      setMessage(`Copied caption and hashtags for ${item.id}.`);
    } catch {
      setMessage("Could not copy automatically. Long-press caption text to copy.");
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
          <strong>Aangan Studio</strong>
          <span>Approval Portal</span>
        </div>
        <div className="topbar-right">
          <span className="repo-label">{repo}</span>
          <button
            type="button"
            className="btn btn-ghost-light"
            onClick={handleLogout}
          >
            Sign Out
          </button>
        </div>
      </header>

      <main className="container">
        {!canWrite ? (
          <div className="notice">
            Read-only mode: add <code>GITHUB_TOKEN</code> (fine-grained token with{" "}
            <code>contents:write</code> on <code>{repo}</code>) in Vercel Project
            Environment Variables to enable one-tap Approve / Disapprove commits.
          </div>
        ) : null}

        {message ? (
          <div
            className="notice"
            style={{ borderColor: "var(--forest)", background: "#eef3f0" }}
          >
            {message}
          </div>
        ) : null}

        <div className="tabs" role="tablist" aria-label="Filter queue">
          {(["all", "draft", "approved", "rejected", "published"] as Filter[]).map(
            (key) => (
              <button
                key={key}
                type="button"
                role="tab"
                className="tab-btn"
                data-active={filter === key}
                onClick={() => setFilter(key)}
              >
                {key} ({counts[key]})
              </button>
            )
          )}
        </div>

        <section className="grid">
          {visible.map((item) => (
            <article className="card" key={item.id}>
              <div className="card-media">
                {item.image_url ? (
                  <img src={item.image_url} alt={item.headline || item.id} />
                ) : (
                  <div className="card-media-empty">
                    No rendered image yet
                    <br />
                    {item.aspect_ratio || "4:5"}
                  </div>
                )}
              </div>
              <div className="card-body">
                <div className="meta-row">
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
                  <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                    {typeof item.critic_score === "number" ? (
                      <span className="badge">Critic {item.critic_score}/100</span>
                    ) : null}
                    {item.ai_disclosure_required ? (
                      <span className="badge badge-ai">AI Label Required</span>
                    ) : null}
                  </div>
                </div>

                <p
                  style={{
                    fontSize: 11,
                    letterSpacing: "0.14em",
                    textTransform: "uppercase",
                    color: "var(--terracotta)",
                  }}
                >
                  {item.pillar || "Editorial"} / {item.aspect_ratio || "4:5"}
                  {item.location_tag ? ` / ${item.location_tag}` : ""}
                </p>

                <h2 className="card-title">{item.headline || item.id}</h2>

                {item.caption ? <p className="caption">{item.caption}</p> : null}

                {item.hashtags && item.hashtags.length > 0 ? (
                  <p className="tag-line">{item.hashtags.join(" ")}</p>
                ) : null}

                {item.recommended_audio ? (
                  <div className="info-box">
                    <strong>Recommended Audio ({item.recommended_audio.stage || "rising"})</strong>
                    {item.recommended_audio.track}
                    {item.recommended_audio.artist ? ` — ${item.recommended_audio.artist}` : ""}
                    {item.recommended_audio.note ? (
                      <div style={{ color: "var(--muted)", marginTop: 4 }}>
                        {item.recommended_audio.note}
                      </div>
                    ) : null}
                  </div>
                ) : null}

                {item.source_citation ? (
                  <p
                    style={{
                      fontSize: 11,
                      letterSpacing: "0.06em",
                      color: "var(--muted)",
                    }}
                  >
                    Source: {item.source_citation}
                  </p>
                ) : null}

                <div className="actions">
                  <button
                    type="button"
                    className="btn btn-primary"
                    disabled={busyId === item.id || item.status === "approved"}
                    onClick={() => setStatus(item.id, "approved")}
                  >
                    {item.status === "approved" ? "Approved" : "Approve"}
                  </button>
                  <button
                    type="button"
                    className="btn btn-danger"
                    disabled={busyId === item.id || item.status === "rejected"}
                    onClick={() => setStatus(item.id, "rejected")}
                  >
                    {item.status === "rejected" ? "Disapproved" : "Disapprove"}
                  </button>
                  {item.status === "approved" ? (
                    <button
                      type="button"
                      className="btn btn-primary"
                      style={{ background: "var(--terracotta)", borderColor: "var(--terracotta)" }}
                      disabled={busyId === item.id}
                      onClick={() => publishNow(item.id)}
                    >
                      {busyId === item.id ? "Publishing..." : "Publish Now"}
                    </button>
                  ) : null}
                  <button
                    type="button"
                    className="btn"
                    onClick={() => copyCaption(item)}
                  >
                    Copy Text
                  </button>
                  {item.status !== "draft" ? (
                    <button
                      type="button"
                      className="btn"
                      disabled={busyId === item.id}
                      onClick={() => setStatus(item.id, "draft")}
                    >
                      Reset
                    </button>
                  ) : null}
                </div>
              </div>
            </article>
          ))}
        </section>
      </main>
    </>
  );
}
