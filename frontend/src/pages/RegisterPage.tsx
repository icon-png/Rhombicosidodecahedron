import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { ApiError } from "../api/client";
import { useAuth } from "../features/auth/useAuth";

export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      await register({ email, password, full_name: fullName });
      navigate("/cabinet", { replace: true });
    } catch (err) {
      const emailTaken = err instanceof ApiError && err.status === 409;
      setError(emailTaken ? "Этот email уже занят" : "Не удалось зарегистрироваться");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="mx-auto max-w-md">
      <div className="border border-line bg-panel p-8">
        <h1 className="text-3xl font-semibold text-ink">Регистрация</h1>
        <p className="mt-2 text-sm text-muted">Минимум 8 символов.</p>
        <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
          <div>
            <label className="label" htmlFor="fullName">
              Имя
            </label>
            <input
              id="fullName"
              className="input"
              value={fullName}
              onChange={(event) => setFullName(event.target.value)}
              minLength={2}
              required
            />
          </div>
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
              autoComplete="new-password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              minLength={8}
              required
            />
          </div>
          {error && <p className="text-sm text-red-700">{error}</p>}
          <button type="submit" className="button-primary w-full" disabled={isSubmitting}>
            {isSubmitting ? "Создаём…" : "Создать аккаунт"}
          </button>
        </form>
        <p className="mt-6 text-sm text-muted">
          Уже есть аккаунт?{" "}
          <Link to="/login" className="text-accent hover:text-ink">
            Войти
          </Link>
        </p>
      </div>
    </div>
  );
}
