import Link from "next/link";
import { prisma } from "@/lib/prisma";
import { createSeries } from "@/app/admin/actions";

export default async function AdminSeriesListPage() {
  const series = await prisma.series.findMany({
    orderBy: { createdAt: "desc" },
    include: { episodes: { select: { id: true } } },
  });

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold">Series</h1>

      <form action={createSeries} className="mb-8 flex flex-col gap-3 rounded-xl bg-neutral-900 p-4 ring-1 ring-neutral-800">
        <h2 className="font-semibold">New series</h2>
        <input name="title" required placeholder="Title" className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
        <input name="coverUrl" placeholder="Cover image URL (optional)" className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
        <textarea name="description" placeholder="Description (optional)" className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
        <button className="self-start rounded-full bg-white px-4 py-2 font-medium text-neutral-950 hover:bg-neutral-200">
          Create series
        </button>
      </form>

      <ul className="divide-y divide-neutral-800 overflow-hidden rounded-xl bg-neutral-900 ring-1 ring-neutral-800">
        {series.map((s) => (
          <li key={s.id}>
            <Link href={`/admin/series/${s.id}`} className="flex items-center justify-between px-4 py-3 hover:bg-neutral-800">
              <span>{s.title}</span>
              <span className="text-sm text-neutral-400">{s.episodes.length} episodes</span>
            </Link>
          </li>
        ))}
        {series.length === 0 && <li className="px-4 py-3 text-neutral-400">No series yet.</li>}
      </ul>
    </div>
  );
}
