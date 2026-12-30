import { NextResponse } from "next/server";
import { isAuthenticated } from "@/lib/auth";
import { publishQueuePost } from "@/lib/meta";

export async function POST(
  _req: Request,
  context: { params: Promise<{ id: string }> }
) {
  if (!(await isAuthenticated())) {
    return NextResponse.json({ error: "Please sign in again." }, { status: 401 });
  }

  const { id } = await context.params;
  if (!/^[a-zA-Z0-9._-]+$/.test(id)) {
    return NextResponse.json({ error: "Invalid post id." }, { status: 400 });
  }

  const outcome = await publishQueuePost(id);
  if (!outcome.ok) {
    return NextResponse.json(
      {
        ok: false,
        error: outcome.error || "Could not publish this post right now.",
        warnings: outcome.failedMessages,
      },
      { status: 502 }
    );
  }

  return NextResponse.json({
    ok: true,
    publishedPlatforms: outcome.publishedPlatforms,
    warnings: outcome.failedMessages,
    item: outcome.item,
  });
}
