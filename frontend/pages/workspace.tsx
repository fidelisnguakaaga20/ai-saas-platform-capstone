import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/router";
import { apiFetch } from "../lib/api";

type Mode = "search" | "rag" | "agent";

export default function WorkspacePage() {
  const router = useRouter();

  const [mode, setMode] = useState<Mode>("search");
  const [me, setMe] = useState<{ user_id: string; email?: string } | null>(null);

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [output, setOutput] = useState<any>(null);

  const placeholder = useMemo(() => {
    if (mode === "search") return "Ask a search query (e.g. What is RAG?)";
    if (mode === "rag") return "Ask a question over your uploaded docs…";
    return "Try: time  |  calc 2+2";
  }, [mode]);

  // Auth guard: if token missing/invalid => go login
  useEffect(() => {
    const run = async () => {
      try {
        const token = localStorage.getItem("token");
        if (!token) {
          router.replace("/login");
          return;
        }
        const data = await apiFetch("/me");
        setMe(data);
      } catch {
        localStorage.removeItem("token");
        router.replace("/login");
      }
    };
    run();
  }, [router]);

  const logout = () => {
    localStorage.removeItem("token");
    router.replace("/login");
  };

  const run = async () => {
    setLoading(true);
    setError(null);
    setOutput(null);

    try {
      if (mode === "search") {
        const data = await apiFetch("/search", {
          method: "POST",
          body: JSON.stringify({ query: input, top_k: 5 }),
        });
        setOutput(data);
      } else if (mode === "rag") {
        // /// FIX: backend expects { query, top_k }
        const data = await apiFetch("/rag/chat", {
          method: "POST",
          body: JSON.stringify({ query: input, top_k: 3 }),
        });
        setOutput(data);
      } else {
        const data = await apiFetch("/agent/run", {
          method: "POST",
          body: JSON.stringify({ message: input }),
        });
        setOutput(data);
      }
    } catch (e: any) {
      setError(e?.message || "Request failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="workspace">
      <aside className="sidebar">
        <div className="sidebarTitle">Workspace</div>
        <div className="sidebarSub">Stage 6: multi-feature modes</div>

        <button
          className={`navBtn ${mode === "search" ? "active" : ""}`}
          onClick={() => setMode("search")}
        >
          🔎 Search
        </button>
        <button
          className={`navBtn ${mode === "rag" ? "active" : ""}`}
          onClick={() => setMode("rag")}
        >
          💬 RAG Chat
        </button>
        <button
          className={`navBtn ${mode === "agent" ? "active" : ""}`}
          onClick={() => setMode("agent")}
        >
          🤖 Agent
        </button>

        <div style={{ flex: 1 }} />

        <div className="meBox">
          <div className="mutedSmall">Signed in</div>
          <div className="monoSmall">{me?.email || me?.user_id || "…"}</div>

          <button className="linkBtn" onClick={() => router.push("/login")}>
            Go to Login
          </button>
          <button className="dangerBtn" onClick={logout}>
            Logout
          </button>
        </div>
      </aside>

      <main className="main">
        <div className="panelTitle">
          {mode === "search" ? "Semantic Search" : mode === "rag" ? "RAG Chat" : "Agent"}
        </div>

        <textarea
          className="textarea"
          placeholder={placeholder}
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />

        <button className="btn" onClick={run} disabled={loading || !input.trim()}>
          {loading ? "Running…" : "Run"}
        </button>

        {error && (
          <div className="errorBox" style={{ marginTop: 12 }}>
            <div style={{ marginBottom: 8 }}>Error: {error}</div>
            <button className="btn" onClick={run} disabled={loading}>
              Retry
            </button>
          </div>
        )}

        <div className="outputBox">
          {output ? (
            <pre className="pre">{JSON.stringify(output, null, 2)}</pre>
          ) : (
            <div className="muted">Output will show here.</div>
          )}
        </div>

        <p className="mutedSmall" style={{ marginTop: 12 }}>
          Note: Upload documents via API (/documents/upload) before Search/RAG returns results.
        </p>
      </main>
    </div>
  );
}
