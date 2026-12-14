import { useState } from "react";
import { apiRequest } from "../api.js";

export default function AddProduct() {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [price, setPrice] = useState("");
  const [stock, setStock] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("");
    setError("");
    try {
      const created = await apiRequest("/products", {
        method: "POST",
        auth: true,
        body: {
          name,
          description,
          price: Number(price),
          stock: Number(stock),
        },
      });
      setMessage(`Saved product "${created.name}".`);
      setName("");
      setDescription("");
      setPrice("");
      setStock("");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="card">
      <h2>Add Product</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="product-name">Name</label>
          <input id="product-name" value={name} onChange={(e) => setName(e.target.value)} required />
        </div>
        <div className="form-group">
          <label htmlFor="product-desc">Description</label>
          <textarea id="product-desc" rows="3" value={description} onChange={(e) => setDescription(e.target.value)} />
        </div>
        <div className="form-group">
          <label htmlFor="product-price">Price</label>
          <input id="product-price" type="number" step="0.01" min="0.01" value={price} onChange={(e) => setPrice(e.target.value)} required />
        </div>
        <div className="form-group">
          <label htmlFor="product-stock">Stock</label>
          <input id="product-stock" type="number" min="0" value={stock} onChange={(e) => setStock(e.target.value)} required />
        </div>
        {error && <div className="error">{error}</div>}
        <button type="submit" className="btn">
          Save
        </button>
      </form>
      {message && <div className="message">{message}</div>}
    </div>
  );
}
