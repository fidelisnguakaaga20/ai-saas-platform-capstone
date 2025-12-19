import { useEffect } from "react";
import { useRouter } from "next/router";
import { apiFetch } from "../lib/api";

export default function Home() {
  const router = useRouter();

  useEffect(() => {
    const run = async () => {
      try {
        const token = localStorage.getItem("token");
        if (!token) {
          router.replace("/login");
          return;
        }
        await apiFetch("/me");
        router.replace("/workspace");
      } catch {
        localStorage.removeItem("token");
        router.replace("/login");
      }
    };
    run();
  }, [router]);

  return null;
}
