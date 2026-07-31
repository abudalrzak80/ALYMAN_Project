"use client";

import { useRouter } from "next/navigation";
import Link from "next/link";
import { useState } from "react";

type Episode = {
  id: string;
  title: string;
  videoUrl: string;
  order: number;
  coinPrice: number;
  isFree: boolean;
};

export function EpisodePlayer({
  episode,
  seriesTitle,
  seriesId,
  isUnlocked,
  isSignedIn,
  coinBalance,
  prevEpisodeId,
  nextEpisodeId,
}: {
  episode: Episode;
  seriesTitle: string;
  seriesId: string;
  isUnlocked: boolean;
  isSignedIn: boolean;
  coinBalance: number;
  prevEpisodeId: string | null;
  nextEpisodeId: string | null;
}) {
  const router = useRouter();
  const [unlocked, setUnlocked] = useState(isUnlocked);
  const [balance, setBalance] = useState(coinBalance);
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function handleUnlock() {
    if (!isSignedIn) {
      router.push(`/login?next=/watch/${episode.id}`);
      return;
    }

    setPending(true);
    setError(null);

    try {
      const res = await fetch("/api/unlock", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ episodeId: episode.id }),
      });
      const data = await res.json();

      if (!res.ok) {
        if (data.code === "INSUFFICIENT_COINS") {
          router.push("/wallet?reason=insufficient");
          return;
        }
        setError(data.error ?? "Something went wrong");
        return;
      }

      setUnlocked(true);
      if (typeof data.coinBalance === "number") setBalance(data.coinBalance);
      router.refresh();
    } finally {
      setPending(false);
    }
  }

  return (
    <div className="mx-auto flex max-w-md flex-col items-center px-4 py-6">
      <div className="mb-3 flex w-full items-center justify-between text-sm text-neutral-400">
        <Link href={`/series/${seriesId}`} className="hover:text-white">
          ← {seriesTitle}
        </Link>
        <span>Ep. {episode.order}</span>
      </div>

      <div className="relative aspect-[9/16] w-full overflow-hidden rounded-2xl bg-black ring-1 ring-neutral-800">
        {unlocked ? (
          <video
            key={episode.id}
            src={episode.videoUrl}
            controls
            autoPlay
            playsInline
            className="h-full w-full object-cover"
          />
        ) : (
          <div className="flex h-full w-full flex-col items-center justify-center gap-4 bg-neutral-900 p-6 text-center">
            <div className="text-4xl">🔒</div>
            <p className="font-semibold">This episode is locked</p>
            <p className="text-sm text-neutral-400">
              Unlock for <span className="text-amber-400">{episode.coinPrice} 🪙</span>
              {isSignedIn && <> · you have {balance} 🪙</>}
            </p>
            {error && <p className="text-sm text-red-400">{error}</p>}
            <button
              onClick={handleUnlock}
              disabled={pending}
              className="rounded-full bg-amber-500 px-5 py-2 font-medium text-neutral-950 hover:bg-amber-400 disabled:opacity-60"
            >
              {pending ? "Unlocking…" : isSignedIn ? "Unlock episode" : "Sign in to unlock"}
            </button>
          </div>
        )}
      </div>

      <div className="mt-4 flex w-full justify-between">
        <NavButton href={prevEpisodeId ? `/watch/${prevEpisodeId}` : null} label="← Previous" />
        <NavButton href={nextEpisodeId ? `/watch/${nextEpisodeId}` : null} label="Next →" />
      </div>
    </div>
  );
}

function NavButton({ href, label }: { href: string | null; label: string }) {
  if (!href) {
    return <span className="text-sm text-neutral-600">{label}</span>;
  }
  return (
    <Link href={href} className="text-sm text-neutral-300 hover:text-white">
      {label}
    </Link>
  );
}
