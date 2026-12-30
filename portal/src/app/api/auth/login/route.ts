import { NextResponse } from "next/server";
import { createSessionToken, sessionCookieOptions, verifyPassword } from "@/lib/auth";

export async function POST(req: Request) {
  try {
    const body = (await req.json()) as { password?: string };
    const password = String(body.password || "");
    if (!verifyPassword(password)) {
      return NextResponse.json({ error: "Invalid passcode." }, { status: 401 });
    }
    const token = createSessionToken();
    const res = NextResponse.json({ ok: true });
    res.cookies.set({ ...sessionCookieOptions(), value: token });
    return res;
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Login failed." },
      { status: 500 }
    );
  }
}
