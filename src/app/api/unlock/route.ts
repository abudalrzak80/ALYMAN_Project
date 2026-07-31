import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";
import { prisma } from "@/lib/prisma";
import { getSession } from "@/lib/auth";

const unlockSchema = z.object({
  episodeId: z.string().min(1),
});

export async function POST(req: NextRequest) {
  const session = await getSession();
  if (!session) {
    return NextResponse.json({ error: "You must be signed in to unlock episodes" }, { status: 401 });
  }

  const body = await req.json().catch(() => null);
  const parsed = unlockSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json({ error: "Invalid input" }, { status: 400 });
  }

  const episode = await prisma.episode.findUnique({ where: { id: parsed.data.episodeId } });
  if (!episode) {
    return NextResponse.json({ error: "Episode not found" }, { status: 404 });
  }

  if (episode.isFree) {
    return NextResponse.json({ unlocked: true, freeEpisode: true });
  }

  const existingUnlock = await prisma.unlock.findUnique({
    where: { userId_episodeId: { userId: session.userId, episodeId: episode.id } },
  });
  if (existingUnlock) {
    return NextResponse.json({ unlocked: true, alreadyUnlocked: true });
  }

  try {
    const result = await prisma.$transaction(async (tx) => {
      const user = await tx.user.findUniqueOrThrow({ where: { id: session.userId } });
      if (user.coinBalance < episode.coinPrice) {
        throw new Error("INSUFFICIENT_COINS");
      }

      const updatedUser = await tx.user.update({
        where: { id: user.id },
        data: { coinBalance: { decrement: episode.coinPrice } },
      });

      await tx.unlock.create({
        data: { userId: user.id, episodeId: episode.id },
      });

      return updatedUser;
    });

    return NextResponse.json({ unlocked: true, coinBalance: result.coinBalance });
  } catch (err) {
    if (err instanceof Error && err.message === "INSUFFICIENT_COINS") {
      return NextResponse.json({ error: "Not enough coins", code: "INSUFFICIENT_COINS" }, { status: 402 });
    }
    throw err;
  }
}
