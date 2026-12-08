import { Outlet } from "react-router-dom";

import { Navbar } from "./Navbar";

export function Layout() {
  return (
    <div className="flex min-h-screen flex-col bg-paper">
      <Navbar />
      <main className="container-page flex-1">
        <Outlet />
      </main>
      <footer className="border-t border-line py-6 text-center text-sm text-muted">
        Учебный проект «Ромбоикосододекаэдр»
      </footer>
    </div>
  );
}
