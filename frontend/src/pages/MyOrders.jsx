import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../api.js";

export default function MyOrders() {
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState("");
  const isLoggedIn = Boolean(localStorage.getItem("token"));

  useEffect(() => {
    if (!isLoggedIn) return;
    apiRequest("/orders", { auth: true })
      .then(setOrders)
      .catch((err) => setError(err.message));
  }, [isLoggedIn]);

  if (!isLoggedIn) {
    return (
      <div className="card">
        <h2>My Orders</h2>
        <p>Please <Link to="/login">login</Link> to view your orders.</p>
      </div>
    );
  }

  return (
    <div>
      <h2>My Orders</h2>
      {error && <div className="error">{error}</div>}
      {orders.length === 0 ? (
        <p>You have not placed any orders yet.</p>
      ) : (
        orders.map((order) => (
          <div key={order.id} className="wide-card order-card">
            <div className="order-header">
              <strong>Order #{order.id}</strong>
              <span>
                Date: {new Date(order.created_at).toLocaleDateString()} | Status: {order.status}
              </span>
            </div>
            <p className="muted">
              Delivery: {order.full_name}, {order.phone}, {order.address}, {order.city} {order.postal_code}
            </p>
            <ul className="summary-list">
              {order.items.map((item, idx) => (
                <li key={idx}>
                  <span>{item.product_name} x {item.quantity}</span>
                  <span>${Number(item.price).toFixed(2)}</span>
                </li>
              ))}
            </ul>
            <p className="total-line">Total: ${Number(order.total).toFixed(2)}</p>
          </div>
        ))
      )}
    </div>
  );
}
