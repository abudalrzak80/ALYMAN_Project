import { notFound } from "next/navigation";
import { prisma } from "@/lib/prisma";
import { getSession } from "@/lib/auth";
import { EpisodePlayer } from "@/components/episode-player";

export default async function WatchPage({ params }: { params: Promise<{ episodeId: string }> }) {
  const { episodeId } = await params;

  const episode = await prisma.episode.findUnique({
    where: { id: episodeId },
    include: { series: { include: { episodes: { orderBy: { order: "asc" } } } } },
  });

  if (!episode) notFound();

  const session = await getSession();
  const [unlock, coinBalance] = session
    ? await Promise.all([
        prisma.unlock.findUnique({
          where: { userId_episodeId: { userId: session.userId, episodeId: episode.id } },
        }),
        prisma.user.findUnique({ where: { id: session.userId }, select: { coinBalance: true } }),
      ])
    : [null, null];

  const isUnlocked = episode.isFree || Boolean(unlock);
  const episodes = episode.series.episodes;
  const currentIndex = episodes.findIndex((e) => e.id === episode.id);
  const prevEpisode = currentIndex > 0 ? episodes[currentIndex - 1] : null;
  const nextEpisode = currentIndex >= 0 && currentIndex < episodes.length - 1 ? episodes[currentIndex + 1] : null;

  return (
    <EpisodePlayer
      episode={{
        id: episode.id,
        title: episode.title,
        videoUrl: episode.videoUrl,
        order: episode.order,
        coinPrice: episode.coinPrice,
        isFree: episode.isFree,
      }}
      seriesTitle={episode.series.title}
      seriesId={episode.series.id}
      isUnlocked={isUnlocked}
      isSignedIn={Boolean(session)}
      coinBalance={coinBalance?.coinBalance ?? 0}
      prevEpisodeId={prevEpisode?.id ?? null}
      nextEpisodeId={nextEpisode?.id ?? null}
    />
  );
}
