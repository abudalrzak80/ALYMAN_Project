import { PrismaClient } from "../src/generated/prisma/client";
import { PrismaBetterSqlite3 } from "@prisma/adapter-better-sqlite3";
import bcrypt from "bcryptjs";

const adapter = new PrismaBetterSqlite3({ url: process.env.DATABASE_URL! });
const prisma = new PrismaClient({ adapter });

async function main() {
  const adminEmail = "admin@alyman.local";
  const adminPassword = "ChangeMe123!";

  const admin = await prisma.user.upsert({
    where: { email: adminEmail },
    update: {},
    create: {
      email: adminEmail,
      passwordHash: await bcrypt.hash(adminPassword, 10),
      name: "Admin",
      role: "ADMIN",
      coinBalance: 1000,
    },
  });
  console.log(`Admin user ready: ${admin.email} / ${adminPassword}`);

  const packs = [
    { name: "Starter Pack", coins: 100, priceCents: 199 },
    { name: "Popular Pack", coins: 550, priceCents: 999 },
    { name: "Best Value Pack", coins: 1200, priceCents: 1999 },
  ];
  for (const pack of packs) {
    const existing = await prisma.coinPack.findFirst({ where: { name: pack.name } });
    if (!existing) {
      await prisma.coinPack.create({ data: pack });
    }
  }
  console.log("Coin packs ready");

  const existingSeries = await prisma.series.findFirst({ where: { title: "Moonlit Vows" } });
  const series =
    existingSeries ??
    (await prisma.series.create({
      data: {
        title: "Moonlit Vows",
        description:
          "A billionaire's fake marriage turns real when secrets from his past come knocking. A short-drama demo series.",
        coverUrl:
          "https://images.unsplash.com/photo-1518709268805-4e9042af2176?w=600&q=80",
      },
    }));

  const sampleVideo =
    "https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4";

  const episodeCount = await prisma.episode.count({ where: { seriesId: series.id } });
  if (episodeCount === 0) {
    for (let i = 1; i <= 8; i++) {
      await prisma.episode.create({
        data: {
          seriesId: series.id,
          order: i,
          title: `Episode ${i}`,
          videoUrl: sampleVideo,
          isFree: i <= 2,
          coinPrice: i <= 2 ? 0 : 20,
        },
      });
    }
  }
  console.log("Demo series and episodes ready");
}

main()
  .catch((err) => {
    console.error(err);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
