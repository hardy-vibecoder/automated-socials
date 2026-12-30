"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

export default function LoginPage() {
  const router = useRouter();
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password }),
      });
      const data = (await res.json()) as { error?: string };
      if (!res.ok) {
        setError(data.error || "Invalid passcode.");
        return;
      }
      router.push("/");
      router.refresh();
    } catch {
      setError("Network error. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="login-shell">
      <div className="login-card">
        <p className="badge">Aangan Studio / Private</p>
        <h1>Editorial Approval Portal</h1>
        <p style={{ fontSize: 14, color: "var(--muted)", lineHeight: 1.5 }}>
          Enter your studio passcode to review drafts, approve posts, and inspect
          Critic scores from any screen.
        </p>

        <form onSubmit={onSubmit}>
          <div className="field">
            <label htmlFor="password">Passcode</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter passcode"
              autoFocus
              required
            />
          </div>

          {error ? <p className="error-text">{error}</p> : null}

          <button
            type="submit"
            className="btn btn-primary"
            style={{ width: "100%", padding: "13px 16px" }}
            disabled={loading}
          >
            {loading ? "Verifying..." : "Enter Portal"}
          </button>
        </form>
      </div>
    </main>
  );
}
