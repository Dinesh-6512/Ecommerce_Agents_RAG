import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest } from "../api.js";

export default function Home() {
  const navigate = useNavigate();
  const [products, setProducts] = useState([]);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest("/products")
      .then(setProducts)
      .catch((err) => setError(err.message));
  }, []);

  const handleAdd = async (product) => {
    setMessage("");
    setError("");
    if (!localStorage.getItem("token")) {
      navigate("/login");
      return;
    }
    try {
      await apiRequest("/cart", {
        method: "POST",
        body: { product_id: product.id, quantity: 1 },
        auth: true,
      });
      setMessage(`Added "${product.name}" to cart.`);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <div className="hero-banner">
        <h1>ShopEasy</h1>
        <p>Quality tech essentials at everyday prices.</p>
      </div>
      {message && <div className="message">{message}</div>}
      {error && <div className="error">{error}</div>}
      <div className="grid">
        {products.map((product) => (
          <div key={product.id} className="product-card">
            <div className="product-banner">
              <span className="product-tag">Featured</span>
            </div>
            <div className="product-body">
              <h3>{product.name}</h3>
              <p className="muted">{product.description}</p>
            </div>
            <div className="product-footer">
              <span className="price">${Number(product.price).toFixed(2)}</span>
              <button
                type="button"
                className="btn"
                disabled={product.stock <= 0}
                onClick={() => handleAdd(product)}
              >
                {product.stock > 0 ? "Add to cart" : "Out of stock"}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
