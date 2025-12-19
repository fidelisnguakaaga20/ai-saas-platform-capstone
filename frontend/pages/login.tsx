import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/router";
import { apiFetch } from "../lib/api";

type Mode = "login" | "register";

export default function LoginPage() {
  const router = useRouter();

  const [mode, setMode] = useState<Mode>("login");
  const [email, setEmail] = useState("nguakaaga+ps1@gmail.com");
  const [password, setPassword] = useState("Pass12345!");

  const [loading, setLoading] = useState(false);
  const [checkingToken, setCheckingToken] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Stage 2 behavior: if token exists, verify it, then redirect
  useEffect(() => {
    const run = async () => {
      try {
        const token = localStorage.getItem("token");
        if (!token) {
          setCheckingToken(false);
          return;
        }
        await apiFetch("/me"); // validates token
        router.replace("/workspace");
      } catch {
        localStorage.removeItem("token");
        setCheckingToken(false);
      }
    };
    run();
  }, [router]);

  const clearToken = () => {
    localStorage.removeItem("token");
    setError(null);
    setCheckingToken(false);
  };

  const submit = async () => {
    setLoading(true);
    setError(null);

    try {
      if (mode === "register") {
        await apiFetch("/auth/register", {
          method: "POST",
          skipAuth: true,
          body: JSON.stringify({ email, password }),
        });
      }

      const login = await apiFetch("/auth/login", {
        method: "POST",
        skipAuth: true,
        body: JSON.stringify({ email, password }),
      });

      localStorage.setItem("token", login.access_token);
      router.replace("/workspace");
    } catch (e: any) {
      setError(e?.message || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  if (checkingToken) {
    return (
      <div className="page">
        <div className="card">
          <h1 className="title">Login</h1>
          <p className="muted">Checking token…</p>
          <button className="btn" onClick={clearToken}>
            Clear token
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="page">
      <div className="card">
        <div className="row">
          <h1 className="title">{mode === "login" ? "Login" : "Register"}</h1>
          <button
            className="linkBtn"
            onClick={() => setMode(mode === "login" ? "register" : "login")}
          >
            {mode === "login" ? "Switch to Register" : "Switch to Login"}
          </button>
        </div>

        <label className="label">email</label>
        <input
          className="input"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="email"
        />

        <label className="label">password</label>
        <input
          className="input"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="password"
          type="password"
        />

        {error && <div className="errorBox">{error}</div>}

        <button className="btn" disabled={loading} onClick={submit}>
          {loading ? "Working…" : mode === "login" ? "Login" : "Register + Login"}
        </button>

        <div className="row" style={{ marginTop: 12 }}>
          <button className="linkBtn" onClick={clearToken}>
            Clear token
          </button>
          <Link className="linkBtn" href="/workspace">
            Go to workspace
          </Link>
        </div>

        <p className="muted" style={{ marginTop: 10 }}>
          Note: You must login so token is saved in localStorage.
        </p>
      </div>
    </div>
  );
}
