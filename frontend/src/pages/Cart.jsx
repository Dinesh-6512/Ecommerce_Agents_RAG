import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../api.js";

export default function Cart() {
  const [cart, setCart] = useState({ items: [], total: 0 });
  const [error, setError] = useState("");
  const isLoggedIn = Boolean(localStorage.getItem("token"));

  useEffect(() => {
    if (!isLoggedIn) return;
    apiRequest("/cart", { auth: true })
      .then(setCart)
      .catch((err) => setError(err.message));
  }, [isLoggedIn]);

  if (!isLoggedIn) {
    return (
      <div className="card">
        <h2>Cart</h2>
        <p>Please <Link to="/login">login</Link> to view your cart.</p>
      </div>
    );
  }

  return (
    <div className="wide-card">
      <h2>Cart</h2>
      {error && <div className="error">{error}</div>}
      {cart.items.length === 0 ? (
        <p>
          Your cart is empty. <Link to="/">Browse products</Link>
        </p>
      ) : (
        <>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Quantity</th>
                  <th>Price</th>
                  <th>Subtotal</th>
                </tr>
              </thead>
              <tbody>
                {cart.items.map((item) => (
                  <tr key={item.id}>
                    <td>{item.product_name}</td>
                    <td>{item.quantity}</td>
                    <td>${Number(item.price).toFixed(2)}</td>
                    <td>${Number(item.subtotal).toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="total-line">Total: ${Number(cart.total).toFixed(2)}</p>
          <Link to="/checkout" className="btn link-btn">
            Proceed to Checkout
          </Link>
        </>
      )}
    </div>
  );
}
