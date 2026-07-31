import Link from "next/link";
import { notFound } from "next/navigation";
import { prisma } from "@/lib/prisma";
import { getSession } from "@/lib/auth";

export default async function SeriesPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;

  const series = await prisma.series.findUnique({
    where: { id },
    include: { episodes: { orderBy: { order: "asc" } } },
  });

  if (!series) notFound();

  const session = await getSession();
  const unlockedIds = session
    ? new Set(
        (
          await prisma.unlock.findMany({
            where: { userId: session.userId, episode: { seriesId: series.id } },
            select: { episodeId: true },
          })
        ).map((u) => u.episodeId),
      )
    : new Set<string>();

  return (
    <div className="mx-auto max-w-3xl px-4 py-8">
      <div className="mb-6 flex gap-4">
        <div className="h-40 w-28 shrink-0 overflow-hidden rounded-lg bg-neutral-800">
          {series.coverUrl ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={series.coverUrl} alt={series.title} className="h-full w-full object-cover" />
          ) : (
            <div className="flex h-full w-full items-center justify-center text-3xl">🎬</div>
          )}
        </div>
        <div>
          <h1 className="text-xl font-bold">{series.title}</h1>
          {series.description && <p className="mt-1 text-sm text-neutral-400">{series.description}</p>}
          <p className="mt-2 text-xs text-neutral-500">{series.episodes.length} episodes</p>
        </div>
      </div>

      <ul className="divide-y divide-neutral-800 overflow-hidden rounded-lg bg-neutral-900 ring-1 ring-neutral-800">
        {series.episodes.map((ep) => {
          const isUnlocked = ep.isFree || unlockedIds.has(ep.id);
          return (
            <li key={ep.id}>
              <Link
                href={`/watch/${ep.id}`}
                className="flex items-center justify-between px-4 py-3 hover:bg-neutral-800"
              >
                <span className="flex items-center gap-3">
                  <span className="w-6 text-center text-sm text-neutral-500">{ep.order}</span>
                  <span>{ep.title}</span>
                </span>
                {isUnlocked ? (
                  <span className="text-xs text-emerald-400">Watch</span>
                ) : (
                  <span className="flex items-center gap-1 text-xs text-amber-400">
                    🔒 {ep.coinPrice} 🪙
                  </span>
                )}
              </Link>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
