import { useEffect, useState } from "react";
import { apiRequest } from "../api.js";

export default function Dashboard() {
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest("/admin/orders", { auth: true })
      .then(setOrders)
      .catch((err) => setError(err.message));
  }, []);

  return (
    <div className="wide-card">
      <h2>Admin Dashboard (All Orders)</h2>
      {error && <div className="error">{error}</div>}
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Order #</th>
              <th>User</th>
              <th>Items</th>
              <th>Delivery Details</th>
              <th>Total</th>
              <th>Status</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((order) => (
              <tr key={order.id}>
                <td>#{order.id}</td>
                <td>
                  {order.user_name}
                  <br />
                  <span className="muted">{order.user_email}</span>
                </td>
                <td>
                  {order.items.map((item, idx) => (
                    <div key={idx}>
                      {item.product_name} x {item.quantity} (${Number(item.price).toFixed(2)})
                    </div>
                  ))}
                </td>
                <td>
                  {order.full_name}, {order.phone}
                  <br />
                  {order.address}, {order.city} {order.postal_code}
                </td>
                <td>${Number(order.total).toFixed(2)}</td>
                <td>{order.status}</td>
                <td>{new Date(order.created_at).toLocaleDateString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
