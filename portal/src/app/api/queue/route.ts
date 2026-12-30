import { NextResponse } from "next/server";
import { isAuthenticated } from "@/lib/auth";
import { listQueueItems } from "@/lib/github";

export async function GET() {
  if (!(await isAuthenticated())) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }
  try {
    const data = await listQueueItems();
    return NextResponse.json(data);
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Failed to load queue." },
      { status: 500 }
    );
  }
}
