"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";

type NavUser = {
  name: string | null;
  email: string;
  role: "USER" | "ADMIN";
  coinBalance: number;
} | null;

export function NavBar({ user }: { user: NavUser }) {
  const router = useRouter();

  async function logout() {
    await fetch("/api/auth/logout", { method: "POST" });
    router.push("/");
    router.refresh();
  }

  return (
    <header className="sticky top-0 z-40 border-b border-neutral-800 bg-neutral-950/90 backdrop-blur">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
        <Link href="/" className="text-lg font-bold tracking-tight text-white">
          ALYMAN
        </Link>

        <nav className="flex items-center gap-4 text-sm">
          <Link href="/" className="text-neutral-300 hover:text-white">
            Home
          </Link>

          {user ? (
            <>
              <Link
                href="/wallet"
                className="rounded-full bg-amber-500/10 px-3 py-1 font-medium text-amber-400 hover:bg-amber-500/20"
              >
                🪙 {user.coinBalance}
              </Link>
              {user.role === "ADMIN" && (
                <Link href="/admin" className="text-neutral-300 hover:text-white">
                  Admin
                </Link>
              )}
              <button onClick={logout} className="text-neutral-400 hover:text-white">
                Log out
              </button>
            </>
          ) : (
            <>
              <Link href="/login" className="text-neutral-300 hover:text-white">
                Log in
              </Link>
              <Link
                href="/signup"
                className="rounded-full bg-white px-3 py-1 font-medium text-neutral-950 hover:bg-neutral-200"
              >
                Sign up
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
