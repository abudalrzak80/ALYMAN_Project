import Link from "next/link";
import { prisma } from "@/lib/prisma";

export default async function HomePage() {
  const series = await prisma.series.findMany({
    orderBy: { createdAt: "desc" },
    include: { episodes: { select: { id: true } } },
  });

  return (
    <div className="mx-auto max-w-5xl px-4 py-8">
      <h1 className="mb-6 text-2xl font-bold">Trending Series</h1>

      {series.length === 0 ? (
        <p className="text-neutral-400">
          No series yet.{" "}
          <Link href="/admin/series" className="underline">
            Add one from the admin panel
          </Link>
          .
        </p>
      ) : (
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4">
          {series.map((s) => (
            <Link
              key={s.id}
              href={`/series/${s.id}`}
              className="group overflow-hidden rounded-xl bg-neutral-900 ring-1 ring-neutral-800 transition hover:ring-neutral-600"
            >
              <div className="aspect-[3/4] w-full overflow-hidden bg-neutral-800">
                {s.coverUrl ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img
                    src={s.coverUrl}
                    alt={s.title}
                    className="h-full w-full object-cover transition group-hover:scale-105"
                  />
                ) : (
                  <div className="flex h-full w-full items-center justify-center text-4xl">🎬</div>
                )}
              </div>
              <div className="p-3">
                <h2 className="line-clamp-1 font-semibold">{s.title}</h2>
                <p className="text-xs text-neutral-400">{s.episodes.length} episodes</p>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
