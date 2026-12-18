import { useState } from "react";
import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import AddProduct from "./pages/AddProduct.jsx";
import Cart from "./pages/Cart.jsx";
import Checkout from "./pages/Checkout.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Home from "./pages/Home.jsx";
import Login from "./pages/Login.jsx";
import MyOrders from "./pages/MyOrders.jsx";
import Register from "./pages/Register.jsx";
import ShopAssistant from "./pages/ShopAssistant.jsx";

export default function App() {
  const [authState, setAuthState] = useState({
    isLoggedIn: Boolean(localStorage.getItem("token")),
    isAdmin: localStorage.getItem("is_admin") === "true",
  });

  const syncAuth = () => {
    setAuthState({
      isLoggedIn: Boolean(localStorage.getItem("token")),
      isAdmin: localStorage.getItem("is_admin") === "true",
    });
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("is_admin");
    syncAuth();
    window.location.href = "/login";
  };

  return (
    <BrowserRouter>
      <div className="layout">
        <header className="header">
          <Link to="/" className="brand">
            ShopEasy
          </Link>
          <nav className="nav">
            <Link to="/">Products</Link>
            <Link to="/cart">Cart</Link>
            <Link to="/orders">My Orders</Link>
            <Link to="/assistant">Shop Assistant</Link>
            {authState.isAdmin && <Link to="/admin/dashboard">Dashboard</Link>}
            {authState.isAdmin && <Link to="/admin/add-product">Add Product</Link>}
            {!authState.isLoggedIn ? (
              <>
                <Link to="/login">Login</Link>
                <Link to="/register">Register</Link>
              </>
            ) : (
              <>
                <span className={authState.isAdmin ? "profile-badge profile-admin" : "profile-badge profile-user"}>
                  {authState.isAdmin ? "Admin" : "User"}
                </span>
                <button type="button" className="btn btn-secondary" onClick={handleLogout}>
                  Logout
                </button>
              </>
            )}
          </nav>
        </header>

        <main className="main">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/cart" element={<Cart />} />
            <Route path="/checkout" element={<Checkout />} />
            <Route path="/orders" element={<MyOrders />} />
            <Route path="/assistant" element={<ShopAssistant />} />
            <Route path="/admin/dashboard" element={<Dashboard />} />
            <Route path="/admin/add-product" element={<AddProduct />} />
            <Route path="/login" element={<Login onAuthChange={syncAuth} />} />
            <Route path="/register" element={<Register />} />
          </Routes>
        </main>

        <footer className="footer">
          ShopEasy &copy; {new Date().getFullYear()}
        </footer>
      </div>
    </BrowserRouter>
  );
}
