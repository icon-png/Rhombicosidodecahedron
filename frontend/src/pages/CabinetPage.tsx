import { useAuth } from "../features/auth/useAuth";

const roleLabels: Record<string, string> = {
  customer: "Покупатель",
  manager: "Менеджер",
  admin: "Администратор",
};

export function CabinetPage() {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <div className="space-y-8">
      <header>
        <h1 className="text-4xl font-semibold text-ink">Личный кабинет</h1>
        <p className="mt-3 text-muted">Профиль и контактные данные.</p>
      </header>

      <section className="border border-line bg-panel p-6">
        <h2 className="text-lg font-semibold text-ink">Профиль</h2>
        <dl className="mt-5 space-y-4 text-sm">
          <div className="flex justify-between gap-4 border-b border-line pb-4">
            <dt className="text-muted">Имя</dt>
            <dd className="text-right text-ink">{user.full_name}</dd>
          </div>
          <div className="flex justify-between gap-4 border-b border-line pb-4">
            <dt className="text-muted">Email</dt>
            <dd className="text-right text-ink">{user.email}</dd>
          </div>
          <div className="flex justify-between gap-4">
            <dt className="text-muted">Роль</dt>
            <dd className="text-right text-ink">{roleLabels[user.role]}</dd>
          </div>
        </dl>
      </section>
    </div>
  );
}
