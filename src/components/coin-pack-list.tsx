"use client";

import { useState } from "react";

type CoinPack = {
  id: string;
  name: string;
  coins: number;
  priceCents: number;
  currency: string;
};

export function CoinPackList({ coinPacks }: { coinPacks: CoinPack[] }) {
  const [pendingId, setPendingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function buy(coinPackId: string) {
    setPendingId(coinPackId);
    setError(null);

    const res = await fetch("/api/checkout", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ coinPackId }),
    });
    const data = await res.json();

    if (!res.ok) {
      setError(data.error ?? "Could not start checkout");
      setPendingId(null);
      return;
    }

    window.location.assign(data.url);
  }

  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
      {error && <p className="col-span-full text-sm text-red-400">{error}</p>}
      {coinPacks.map((pack) => (
        <button
          key={pack.id}
          onClick={() => buy(pack.id)}
          disabled={pendingId === pack.id}
          className="flex flex-col items-center gap-1 rounded-xl bg-neutral-900 p-4 text-center ring-1 ring-neutral-800 hover:ring-neutral-600 disabled:opacity-60"
        >
          <span className="text-2xl">🪙</span>
          <span className="font-semibold">{pack.coins} coins</span>
          <span className="text-sm text-neutral-400">
            {(pack.priceCents / 100).toFixed(2)} {pack.currency.toUpperCase()}
          </span>
        </button>
      ))}
    </div>
  );
}
