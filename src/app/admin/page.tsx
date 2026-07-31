import Link from "next/link";
import { prisma } from "@/lib/prisma";

export default async function AdminDashboard() {
  const [seriesCount, episodeCount, userCount, paidCount] = await Promise.all([
    prisma.series.count(),
    prisma.episode.count(),
    prisma.user.count(),
    prisma.payment.count({ where: { status: "PAID" } }),
  ]);

  const stats = [
    { label: "Series", value: seriesCount, href: "/admin/series" },
    { label: "Episodes", value: episodeCount, href: "/admin/series" },
    { label: "Users", value: userCount, href: "/admin/users" },
    { label: "Paid purchases", value: paidCount, href: "/admin/coin-packs" },
  ];

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold">Admin dashboard</h1>
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        {stats.map((s) => (
          <Link
            key={s.label}
            href={s.href}
            className="rounded-xl bg-neutral-900 p-4 ring-1 ring-neutral-800 hover:ring-neutral-600"
          >
            <p className="text-2xl font-bold">{s.value}</p>
            <p className="text-sm text-neutral-400">{s.label}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}
