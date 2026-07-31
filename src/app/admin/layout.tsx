import Link from "next/link";
import { redirect } from "next/navigation";
import { getSession } from "@/lib/auth";

export default async function AdminLayout({ children }: { children: React.ReactNode }) {
  const session = await getSession();
  if (!session || session.role !== "ADMIN") {
    redirect("/login");
  }

  return (
    <div className="mx-auto max-w-5xl px-4 py-8">
      <nav className="mb-6 flex gap-4 border-b border-neutral-800 pb-3 text-sm">
        <Link href="/admin" className="text-neutral-300 hover:text-white">
          Dashboard
        </Link>
        <Link href="/admin/series" className="text-neutral-300 hover:text-white">
          Series
        </Link>
        <Link href="/admin/coin-packs" className="text-neutral-300 hover:text-white">
          Coin packs
        </Link>
        <Link href="/admin/users" className="text-neutral-300 hover:text-white">
          Users
        </Link>
      </nav>
      {children}
    </div>
  );
}
