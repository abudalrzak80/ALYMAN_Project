import { prisma } from "@/lib/prisma";
import { createCoinPack, toggleCoinPack } from "@/app/admin/actions";

export default async function AdminCoinPacksPage() {
  const coinPacks = await prisma.coinPack.findMany({ orderBy: { priceCents: "asc" } });

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold">Coin packs</h1>

      <form action={createCoinPack} className="mb-8 grid grid-cols-2 gap-3 rounded-xl bg-neutral-900 p-4 ring-1 ring-neutral-800">
        <input name="name" required placeholder="Name (e.g. Starter Pack)" className="col-span-2 rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
        <input name="coins" type="number" required placeholder="Coins" className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
        <input name="price" type="number" step="0.01" required placeholder="Price (e.g. 4.99)" className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
        <input name="currency" defaultValue="usd" placeholder="Currency" className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
        <button className="col-span-2 self-start rounded-full bg-white px-4 py-2 font-medium text-neutral-950 hover:bg-neutral-200">
          Add coin pack
        </button>
      </form>

      <ul className="divide-y divide-neutral-800 overflow-hidden rounded-xl bg-neutral-900 ring-1 ring-neutral-800">
        {coinPacks.map((pack) => {
          const boundToggle = toggleCoinPack.bind(null, pack.id, !pack.active);
          return (
            <li key={pack.id} className="flex items-center justify-between px-4 py-3">
              <span>
                {pack.name} — {pack.coins} coins — {(pack.priceCents / 100).toFixed(2)} {pack.currency.toUpperCase()}
              </span>
              <form action={boundToggle}>
                <button className={`text-sm ${pack.active ? "text-emerald-400" : "text-neutral-500"}`}>
                  {pack.active ? "Active" : "Inactive"}
                </button>
              </form>
            </li>
          );
        })}
        {coinPacks.length === 0 && <li className="px-4 py-3 text-neutral-400">No coin packs yet.</li>}
      </ul>
    </div>
  );
}
