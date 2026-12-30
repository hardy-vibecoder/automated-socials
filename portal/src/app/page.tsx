import { redirect } from "next/navigation";
import { isAuthenticated } from "@/lib/auth";
import { listQueueItems } from "@/lib/github";
import { QueueDashboard } from "@/components/QueueDashboard";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  if (!(await isAuthenticated())) {
    redirect("/login");
  }

  let items: Awaited<ReturnType<typeof listQueueItems>>["items"] = [];
  let canWrite = false;
  let repo = process.env.GITHUB_REPO || "hardy-vibecoder/automated-socials";
  let loadError = "";

  try {
    const res = await listQueueItems();
    items = res.items;
    canWrite = res.canWrite;
    repo = res.repo;
  } catch (err) {
    loadError = err instanceof Error ? err.message : "Could not load queue.";
  }

  if (loadError) {
    return (
      <main className="container">
        <div className="notice">{loadError}</div>
      </main>
    );
  }

  return <QueueDashboard initialItems={items} canWrite={canWrite} repo={repo} />;
}
