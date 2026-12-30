import { NextResponse } from "next/server";
import { isAuthenticated } from "@/lib/auth";
import { updateQueueItemStatus } from "@/lib/github";

export async function POST(
  req: Request,
  context: { params: Promise<{ id: string }> }
) {
  if (!(await isAuthenticated())) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }
  const { id } = await context.params;
  if (!/^[a-zA-Z0-9._-]+$/.test(id)) {
    return NextResponse.json({ error: "Invalid post id." }, { status: 400 });
  }

  try {
    const body = (await req.json()) as { status?: string };
    const status = body.status;
    if (status !== "approved" && status !== "rejected" && status !== "draft") {
      return NextResponse.json({ error: "Invalid status." }, { status: 400 });
    }
    const updated = await updateQueueItemStatus(id, status);
    return NextResponse.json({ item: updated });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Failed to update status." },
      { status: 500 }
    );
  }
}
