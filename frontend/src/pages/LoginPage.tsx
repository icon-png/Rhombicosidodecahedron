import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { ApiError } from "../api/client";
import { useAuth } from "../features/auth/useAuth";

interface LocationState {
  from?: string;
}

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const from = (location.state as LocationState | null)?.from ?? "/cabinet";

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      await login(email, password);
      navigate(from, { replace: true });
    } catch (err) {
      const invalidCredentials = err instanceof ApiError && err.status === 401;
      setError(invalidCredentials ? "Неверный email или пароль" : "Не удалось войти");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="mx-auto max-w-md">
      <div className="border border-line bg-panel p-8">
        <h1 className="text-3xl font-semibold text-ink">Вход</h1>
        <ul className="mt-2 space-y-1 text-sm leading-6 text-muted">
          <li>admin@example.com / Admin12345!</li>
          <li>manager@example.com / Manager12345!</li>
          <li>customer@example.com / Customer12345!</li>
        </ul>
        <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
          <div>
            <label className="label" htmlFor="email">
              Email
            </label>
            <input
              id="email"
              className="input"
              type="email"
              autoComplete="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </div>
          <div>
            <label className="label" htmlFor="password">
              Пароль
            </label>
            <input
              id="password"
              className="input"
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
          </div>
          {error && <p className="text-sm text-red-700">{error}</p>}
          <button type="submit" className="button-primary w-full" disabled={isSubmitting}>
            {isSubmitting ? "Входим…" : "Войти"}
          </button>
        </form>
        <p className="mt-6 text-sm text-muted">
          Нет аккаунта?{" "}
          <Link to="/register" className="text-accent hover:text-ink">
            Зарегистрироваться
          </Link>
        </p>
      </div>
    </div>
  );
}
