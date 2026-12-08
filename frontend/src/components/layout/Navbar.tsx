import { NavLink, useNavigate } from "react-router-dom";

import { useAuth } from "../../features/auth/useAuth";

const roleLabels: Record<string, string> = {
  customer: "покупатель",
  manager: "менеджер",
  admin: "администратор",
};

function navClass({ isActive }: { isActive: boolean }): string {
  return [
    "border-b-2 px-3 py-2 text-sm font-medium transition-colors duration-150",
    isActive
      ? "border-accent text-ink"
      : "border-transparent text-muted hover:text-ink",
  ].join(" ");
}

export function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate("/");
  }

  return (
    <header className="sticky top-0 z-20 border-b border-line bg-paper">
      <div className="mx-auto flex w-full max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-4 sm:px-6 lg:px-8">
        <NavLink to="/" className="font-display text-xl font-semibold text-ink">
          Ромбоикосододекаэдр
        </NavLink>

        <nav className="flex flex-wrap items-center gap-2">
          <NavLink to="/catalog" className={navClass}>
            Каталог
          </NavLink>
          {user && (
            <NavLink to="/cart" className={navClass}>
              Корзина
            </NavLink>
          )}
          {user && (
            <NavLink to="/favorites" className={navClass}>
              Избранное
            </NavLink>
          )}
          {user && (
            <NavLink to="/cabinet" className={navClass}>
              Кабинет
            </NavLink>
          )}
          {user?.role === "admin" && (
            <NavLink to="/admin" className={navClass}>
              Админка
            </NavLink>
          )}
        </nav>

        <div className="flex items-center gap-3">
          {user ? (
            <>
              <div className="text-right text-sm">
                <div className="font-medium text-ink">{user.full_name}</div>
                <div className="text-xs text-muted">{roleLabels[user.role]}</div>
              </div>
              <button type="button" className="button-secondary" onClick={handleLogout}>
                Выйти
              </button>
            </>
          ) : (
            <>
              <NavLink to="/login" className="button-secondary">
                Войти
              </NavLink>
              <NavLink to="/register" className="button-primary">
                Регистрация
              </NavLink>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
