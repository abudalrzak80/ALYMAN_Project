import { notFound } from "next/navigation";
import { prisma } from "@/lib/prisma";
import {
  updateSeries,
  deleteSeries,
  createEpisode,
  updateEpisode,
  deleteEpisode,
} from "@/app/admin/actions";

export default async function AdminSeriesDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;

  const series = await prisma.series.findUnique({
    where: { id },
    include: { episodes: { orderBy: { order: "asc" } } },
  });
  if (!series) notFound();

  const boundUpdateSeries = updateSeries.bind(null, series.id);
  const boundDeleteSeries = deleteSeries.bind(null, series.id);
  const boundCreateEpisode = createEpisode.bind(null, series.id);

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold">{series.title}</h1>

      <section className="mb-8 rounded-xl bg-neutral-900 p-4 ring-1 ring-neutral-800">
        <h2 className="mb-3 font-semibold">Series details</h2>
        <form action={boundUpdateSeries} className="flex flex-col gap-3">
          <input
            name="title"
            defaultValue={series.title}
            required
            className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2"
          />
          <input
            name="coverUrl"
            defaultValue={series.coverUrl ?? ""}
            placeholder="Cover image URL"
            className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2"
          />
          <textarea
            name="description"
            defaultValue={series.description ?? ""}
            placeholder="Description"
            className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2"
          />
          <div className="flex gap-3">
            <button className="rounded-full bg-white px-4 py-2 font-medium text-neutral-950 hover:bg-neutral-200">
              Save
            </button>
          </div>
        </form>
        <form action={boundDeleteSeries} className="mt-3">
          <button className="text-sm text-red-400 hover:text-red-300">Delete series</button>
        </form>
      </section>

      <section className="mb-8 rounded-xl bg-neutral-900 p-4 ring-1 ring-neutral-800">
        <h2 className="mb-3 font-semibold">Add episode</h2>
        <form action={boundCreateEpisode} className="grid grid-cols-2 gap-3">
          <input name="title" required placeholder="Title" className="col-span-2 rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
          <input name="videoUrl" required placeholder="Video URL (mp4/hls)" className="col-span-2 rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
          <input name="order" type="number" defaultValue={series.episodes.length + 1} placeholder="Order" className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
          <input name="coinPrice" type="number" defaultValue={0} placeholder="Coin price" className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
          <label className="col-span-2 flex items-center gap-2 text-sm text-neutral-300">
            <input type="checkbox" name="isFree" /> Free episode
          </label>
          <button className="col-span-2 self-start rounded-full bg-white px-4 py-2 font-medium text-neutral-950 hover:bg-neutral-200">
            Add episode
          </button>
        </form>
      </section>

      <section>
        <h2 className="mb-3 font-semibold">Episodes</h2>
        <div className="flex flex-col gap-3">
          {series.episodes.map((ep) => {
            const boundUpdateEpisode = updateEpisode.bind(null, ep.id);
            const boundDeleteEpisode = deleteEpisode.bind(null, ep.id);
            return (
              <form
                key={ep.id}
                action={boundUpdateEpisode}
                className="grid grid-cols-2 gap-3 rounded-xl bg-neutral-900 p-4 ring-1 ring-neutral-800"
              >
                <input name="title" defaultValue={ep.title} className="col-span-2 rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
                <input name="videoUrl" defaultValue={ep.videoUrl} className="col-span-2 rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
                <input name="order" type="number" defaultValue={ep.order} className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
                <input name="coinPrice" type="number" defaultValue={ep.coinPrice} className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-2" />
                <label className="col-span-2 flex items-center gap-2 text-sm text-neutral-300">
                  <input type="checkbox" name="isFree" defaultChecked={ep.isFree} /> Free episode
                </label>
                <div className="col-span-2 flex gap-3">
                  <button className="rounded-full bg-white px-4 py-1.5 text-sm font-medium text-neutral-950 hover:bg-neutral-200">
                    Save
                  </button>
                  <button formAction={boundDeleteEpisode} className="text-sm text-red-400 hover:text-red-300">
                    Delete
                  </button>
                </div>
              </form>
            );
          })}
          {series.episodes.length === 0 && <p className="text-neutral-400">No episodes yet.</p>}
        </div>
      </section>
    </div>
  );
}
