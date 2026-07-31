import { redirect } from "next/navigation";
import { prisma } from "@/lib/prisma";
import { getSession } from "@/lib/auth";
import { CoinPackList } from "@/components/coin-pack-list";

export default async function WalletPage() {
  const session = await getSession();
  if (!session) redirect("/login?next=/wallet");

  const [user, coinPacks] = await Promise.all([
    prisma.user.findUnique({ where: { id: session.userId }, select: { coinBalance: true } }),
    prisma.coinPack.findMany({ where: { active: true }, orderBy: { priceCents: "asc" } }),
  ]);

  return (
    <div className="mx-auto max-w-2xl px-4 py-8">
      <h1 className="text-2xl font-bold">Your wallet</h1>
      <p className="mt-1 text-neutral-400">
        Balance: <span className="text-amber-400">{user?.coinBalance ?? 0} 🪙</span>
      </p>

      <h2 className="mt-8 mb-3 text-lg font-semibold">Buy coins</h2>
      {coinPacks.length === 0 ? (
        <p className="text-neutral-400">No coin packs available yet. Ask an admin to add some.</p>
      ) : (
        <CoinPackList coinPacks={coinPacks} />
      )}
    </div>
  );
}
