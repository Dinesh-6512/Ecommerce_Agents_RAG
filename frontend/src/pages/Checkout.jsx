import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiRequest } from "../api.js";

export default function Checkout() {
  const navigate = useNavigate();
  const isLoggedIn = Boolean(localStorage.getItem("token"));
  const [cart, setCart] = useState({ items: [], total: 0 });
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [address, setAddress] = useState("");
  const [city, setCity] = useState("");
  const [postalCode, setPostalCode] = useState("");
  const [error, setError] = useState("");
  const [placed, setPlaced] = useState(false);

  useEffect(() => {
    if (!isLoggedIn) return;
    apiRequest("/cart", { auth: true })
      .then(setCart)
      .catch((err) => setError(err.message));
  }, [isLoggedIn]);

  if (!isLoggedIn) {
    return (
      <div className="card">
        <h2>Checkout</h2>
        <p>Please <Link to="/login">login</Link> to place an order.</p>
      </div>
    );
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!fullName.trim() || !phone.trim() || !address.trim() || !city.trim() || !postalCode.trim()) {
      setError("Please fill in all delivery fields.");
      return;
    }
    setError("");
    try {
      await apiRequest("/orders", {
        method: "POST",
        auth: true,
        body: {
          full_name: fullName,
          phone,
          address,
          city,
          postal_code: postalCode,
        },
      });
      setPlaced(true);
      setTimeout(() => navigate("/orders"), 1000);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="checkout-layout">
      <div className="wide-card">
        <h2>Checkout</h2>
        {placed ? (
          <div className="message">
            Order placed successfully! Redirecting to My Orders...
          </div>
        ) : (
          <form onSubmit={handleSubmit} noValidate>
            <div className="form-group">
              <label htmlFor="full-name">Full Name *</label>
              <input id="full-name" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
            </div>
            <div className="form-group">
              <label htmlFor="phone">Phone *</label>
              <input id="phone" value={phone} onChange={(e) => setPhone(e.target.value)} required />
            </div>
            <div className="form-group">
              <label htmlFor="address">Address *</label>
              <input id="address" value={address} onChange={(e) => setAddress(e.target.value)} required />
            </div>
            <div className="form-group">
              <label htmlFor="city">City *</label>
              <input id="city" value={city} onChange={(e) => setCity(e.target.value)} required />
            </div>
            <div className="form-group">
              <label htmlFor="postal-code">Postal Code *</label>
              <input id="postal-code" value={postalCode} onChange={(e) => setPostalCode(e.target.value)} required />
            </div>
            {error && <div className="error">{error}</div>}
            <button type="submit" className="btn" disabled={cart.items.length === 0}>
              Place Order
            </button>
          </form>
        )}
      </div>

      <div className="wide-card">
        <h3>Order Summary</h3>
        {cart.items.length === 0 ? (
          <p className="muted">Your cart is empty.</p>
        ) : (
          <>
            <ul className="summary-list">
              {cart.items.map((item) => (
                <li key={item.id}>
                  <span>{item.product_name} x {item.quantity}</span>
                  <span>${Number(item.subtotal).toFixed(2)}</span>
                </li>
              ))}
            </ul>
            <p className="total-line">Total: ${Number(cart.total).toFixed(2)}</p>
          </>
        )}
      </div>
    </div>
  );
}
