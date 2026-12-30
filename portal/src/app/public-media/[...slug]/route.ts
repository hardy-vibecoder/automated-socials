import { NextResponse } from "next/server";

export async function GET(
  _req: Request,
  context: { params: Promise<{ slug: string[] }> }
) {
  const { slug } = await context.params;
  const relPath = slug.join("/");

  // Strictly allow only rendered image files under assets/rendered/
  if (
    !relPath.startsWith("assets/rendered/") ||
    relPath.includes("..") ||
    !/^assets\/rendered\/[a-zA-Z0-9._-]+\.(jpg|jpeg|png|webp)$/.test(relPath)
  ) {
    return NextResponse.json({ error: "Not found" }, { status: 404 });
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
    { headers, next: { revalidate: 300 } }
  );

  if (!res.ok) {
    return NextResponse.json({ error: "Media not found" }, { status: res.status });
  }

  const contentType = relPath.endsWith(".jpg") || relPath.endsWith(".jpeg")
    ? "image/jpeg"
    : relPath.endsWith(".webp")
    ? "image/webp"
    : "image/png";

  const bytes = await res.arrayBuffer();
  return new NextResponse(bytes, {
    status: 200,
    headers: {
      "Content-Type": contentType,
      "Cache-Control": "public, max-age=300, s-maxage=3600",
    },
  });
}
