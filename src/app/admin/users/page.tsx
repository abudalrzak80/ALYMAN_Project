import { prisma } from "@/lib/prisma";
import { setUserRole, adjustUserCoins } from "@/app/admin/actions";

export default async function AdminUsersPage() {
  const users = await prisma.user.findMany({ orderBy: { createdAt: "desc" } });

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold">Users</h1>

      <div className="overflow-hidden rounded-xl bg-neutral-900 ring-1 ring-neutral-800">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-neutral-800 text-neutral-400">
            <tr>
              <th className="px-4 py-2 font-medium">Email</th>
              <th className="px-4 py-2 font-medium">Role</th>
              <th className="px-4 py-2 font-medium">Coins</th>
              <th className="px-4 py-2 font-medium">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-neutral-800">
            {users.map((u) => {
              const boundToggleRole = setUserRole.bind(null, u.id, u.role === "ADMIN" ? "USER" : "ADMIN");
              const boundAddCoins = adjustUserCoins.bind(null, u.id, 50);
              return (
                <tr key={u.id}>
                  <td className="px-4 py-2">{u.email}</td>
                  <td className="px-4 py-2">{u.role}</td>
                  <td className="px-4 py-2">{u.coinBalance}</td>
                  <td className="px-4 py-2">
                    <div className="flex gap-3">
                      <form action={boundToggleRole}>
                        <button className="text-neutral-300 hover:text-white">
                          {u.role === "ADMIN" ? "Demote" : "Promote"}
                        </button>
                      </form>
                      <form action={boundAddCoins}>
                        <button className="text-amber-400 hover:text-amber-300">+50 coins</button>
                      </form>
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
