import { NextResponse } from "next/server";
import { isAuthenticated } from "@/lib/auth";

export async function GET(req: Request) {
  if (!(await isAuthenticated())) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { searchParams } = new URL(req.url);
  const relPath = searchParams.get("path") || "";

  if (
    !relPath.startsWith("assets/rendered/") ||
    relPath.includes("..") ||
    !/^[a-zA-Z0-9._/-]+$/.test(relPath)
  ) {
    return NextResponse.json({ error: "Invalid media path." }, { status: 400 });
  }

  const repo = process.env.GITHUB_REPO || "hardy-vibecoder/automated-socials";
  const branch = process.env.GITHUB_BRANCH || "main";
  const token = process.env.GITHUB_TOKEN || "";

  const headers: Record<string, string> = {
    Accept: "application/vnd.github.raw",
    "X-GitHub-Api-Version": "2022-11-28",
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(
    `https://api.github.com/repos/${repo}/contents/${relPath}?ref=${encodeURIComponent(branch)}`,
    { headers, cache: "no-store" }
  );

  if (!res.ok) {
    return NextResponse.json({ error: "Media not found." }, { status: res.status });
  }

  const contentType = relPath.endsWith(".jpg") || relPath.endsWith(".jpeg")
    ? "image/jpeg"
    : relPath.endsWith(".webp")
    ? "image/webp"
    : "image/png";

  const download = searchParams.get("download") === "1";
  const fileName = relPath.split("/").pop() || "aangans-post.jpg";
  const headersOut: Record<string, string> = {
    "Content-Type": contentType,
    "Cache-Control": "private, max-age=300",
  };
  if (download) {
    headersOut["Content-Disposition"] = `attachment; filename="${fileName}"`;
  }

  const bytes = await res.arrayBuffer();
  return new NextResponse(bytes, {
    status: 200,
    headers: headersOut,
  });
}
