"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { prisma } from "@/lib/prisma";
import { getSession } from "@/lib/auth";

async function requireAdmin() {
  const session = await getSession();
  if (!session || session.role !== "ADMIN") {
    redirect("/login");
  }
  return session;
}

export async function createSeries(formData: FormData) {
  await requireAdmin();

  const title = String(formData.get("title") ?? "").trim();
  const description = String(formData.get("description") ?? "").trim();
  const coverUrl = String(formData.get("coverUrl") ?? "").trim();

  if (!title) return;

  const series = await prisma.series.create({
    data: { title, description: description || null, coverUrl: coverUrl || null },
  });

  revalidatePath("/admin/series");
  redirect(`/admin/series/${series.id}`);
}

export async function updateSeries(seriesId: string, formData: FormData) {
  await requireAdmin();

  const title = String(formData.get("title") ?? "").trim();
  const description = String(formData.get("description") ?? "").trim();
  const coverUrl = String(formData.get("coverUrl") ?? "").trim();

  await prisma.series.update({
    where: { id: seriesId },
    data: { title, description: description || null, coverUrl: coverUrl || null },
  });

  revalidatePath(`/admin/series/${seriesId}`);
  revalidatePath("/admin/series");
  revalidatePath("/");
}

export async function deleteSeries(seriesId: string) {
  await requireAdmin();
  await prisma.series.delete({ where: { id: seriesId } });
  revalidatePath("/admin/series");
  redirect("/admin/series");
}

export async function createEpisode(seriesId: string, formData: FormData) {
  await requireAdmin();

  const title = String(formData.get("title") ?? "").trim();
  const videoUrl = String(formData.get("videoUrl") ?? "").trim();
  const order = Number(formData.get("order") ?? 0);
  const isFree = formData.get("isFree") === "on";
  const coinPrice = Number(formData.get("coinPrice") ?? 0);

  if (!title || !videoUrl) return;

  await prisma.episode.create({
    data: {
      seriesId,
      title,
      videoUrl,
      order,
      isFree,
      coinPrice: isFree ? 0 : coinPrice,
    },
  });

  revalidatePath(`/admin/series/${seriesId}`);
  revalidatePath(`/series/${seriesId}`);
}

export async function updateEpisode(episodeId: string, formData: FormData) {
  await requireAdmin();

  const episode = await prisma.episode.findUniqueOrThrow({ where: { id: episodeId } });

  const title = String(formData.get("title") ?? "").trim();
  const videoUrl = String(formData.get("videoUrl") ?? "").trim();
  const order = Number(formData.get("order") ?? episode.order);
  const isFree = formData.get("isFree") === "on";
  const coinPrice = Number(formData.get("coinPrice") ?? 0);

  await prisma.episode.update({
    where: { id: episodeId },
    data: { title, videoUrl, order, isFree, coinPrice: isFree ? 0 : coinPrice },
  });

  revalidatePath(`/admin/series/${episode.seriesId}`);
  revalidatePath(`/series/${episode.seriesId}`);
  revalidatePath(`/watch/${episodeId}`);
}

export async function deleteEpisode(episodeId: string) {
  await requireAdmin();
  const episode = await prisma.episode.findUniqueOrThrow({ where: { id: episodeId } });
  await prisma.episode.delete({ where: { id: episodeId } });
  revalidatePath(`/admin/series/${episode.seriesId}`);
  revalidatePath(`/series/${episode.seriesId}`);
}

export async function createCoinPack(formData: FormData) {
  await requireAdmin();

  const name = String(formData.get("name") ?? "").trim();
  const coins = Number(formData.get("coins") ?? 0);
  const priceCents = Math.round(Number(formData.get("price") ?? 0) * 100);
  const currency = String(formData.get("currency") ?? "usd").trim().toLowerCase();

  if (!name || coins <= 0 || priceCents <= 0) return;

  await prisma.coinPack.create({ data: { name, coins, priceCents, currency } });
  revalidatePath("/admin/coin-packs");
  revalidatePath("/wallet");
}

export async function toggleCoinPack(coinPackId: string, active: boolean) {
  await requireAdmin();
  await prisma.coinPack.update({ where: { id: coinPackId }, data: { active } });
  revalidatePath("/admin/coin-packs");
  revalidatePath("/wallet");
}

export async function setUserRole(userId: string, role: "USER" | "ADMIN") {
  await requireAdmin();
  await prisma.user.update({ where: { id: userId }, data: { role } });
  revalidatePath("/admin/users");
}

export async function adjustUserCoins(userId: string, delta: number) {
  await requireAdmin();
  await prisma.user.update({ where: { id: userId }, data: { coinBalance: { increment: delta } } });
  revalidatePath("/admin/users");
}
