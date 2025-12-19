import { useEffect, useState } from "react";

export default function MePage() {
  const [data, setData] = useState<any>(null);
  const [msg, setMsg] = useState("Loading...");

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      setMsg("No token. Go login first: /login");
      return;
    }

    fetch("http://localhost:8000/me", {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then(async (res) => {
        const json = await res.json();
        if (!res.ok) throw new Error(json?.detail || "Failed");
        setData(json);
        setMsg("");
      })
      .catch((e) => setMsg(e.message));
  }, []);

  return (
    <main style={{ padding: 24 }}>
      <h1 style={{ fontSize: 24, fontWeight: 700 }}>/me</h1>
      {msg ? <p style={{ marginTop: 12 }}>{msg}</p> : <pre style={{ marginTop: 12 }}>{JSON.stringify(data, null, 2)}</pre>}
      <p style={{ marginTop: 12 }}><a href="/login">Back to /login</a></p>
    </main>
  );
}
