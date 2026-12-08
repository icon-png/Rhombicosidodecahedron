import { createBrowserRouter } from "react-router-dom";

import { Layout } from "../components/layout/Layout";
import { AdminPage } from "../pages/AdminPage";
import { AdminProductFormPage } from "../pages/AdminProductFormPage";
import { AdminProductsPage } from "../pages/AdminProductsPage";
import { CabinetPage } from "../pages/CabinetPage";
import { CartPage } from "../pages/CartPage";
import { CatalogPage } from "../pages/CatalogPage";
import { FavoritesPage } from "../pages/FavoritesPage";
import { HomePage } from "../pages/HomePage";
import { LoginPage } from "../pages/LoginPage";
import { NotFoundPage } from "../pages/NotFoundPage";
import { ProductPage } from "../pages/ProductPage";
import { RegisterPage } from "../pages/RegisterPage";
import { ProtectedRoute } from "./ProtectedRoute";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <Layout />,
    children: [
      { index: true, element: <HomePage /> },
      { path: "catalog", element: <CatalogPage /> },
      { path: "product/:slug", element: <ProductPage /> },
      { path: "login", element: <LoginPage /> },
      { path: "register", element: <RegisterPage /> },
      {
        element: <ProtectedRoute />,
        children: [
          { path: "cart", element: <CartPage /> },
          { path: "favorites", element: <FavoritesPage /> },
          { path: "cabinet", element: <CabinetPage /> },
        ],
      },
      {
        element: <ProtectedRoute roles={["admin"]} />,
        children: [
          { path: "admin", element: <AdminPage /> },
          { path: "admin/products", element: <AdminProductsPage /> },
          { path: "admin/products/new", element: <AdminProductFormPage /> },
          { path: "admin/products/:id", element: <AdminProductFormPage /> },
        ],
      },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
]);
