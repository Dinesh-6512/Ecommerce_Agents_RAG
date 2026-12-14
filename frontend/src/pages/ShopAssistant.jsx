import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../api.js";

function toManualFile(name) {
  const slug = name
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
  return `${slug || "product"}.pdf`;
}

export default function ShopAssistant() {
  const isLoggedIn = Boolean(localStorage.getItem("token"));
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Hi! Ask me about products, your cart, your orders, or product manuals.",
      sources: [],
    },
  ]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [manuals, setManuals] = useState([]);

  useEffect(() => {
    apiRequest("/products")
      .then((products) => {
        setManuals(
          products.slice(0, 5).map((p) => ({
            name: p.name,
            url: `/manuals/${toManualFile(p.name)}`,
          }))
        );
      })
      .catch(() => {});
  }, []);

  if (!isLoggedIn) {
    return (
      <div className="card">
        <h2>Shop Assistant</h2>
        <p>
          Please <Link to="/login">login</Link> to chat with the Shop Assistant.
        </p>
      </div>
    );
  }

  const handleSend = async (e) => {
    e.preventDefault();
    const trimmed = question.trim();
    if (!trimmed || loading) return;

    setError("");
    setMessages((prev) => [...prev, { role: "user", text: trimmed, sources: [] }]);
    setQuestion("");
    setLoading(true);

    try {
      const data = await apiRequest("/chat", {
        method: "POST",
        auth: true,
        body: { question: trimmed },
      });
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.answer || "No answer returned.",
          sources: data.sources || [],
        },
      ]);
    } catch (err) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="assistant-layout">
      <div className="wide-card">
        <h2>Shop Assistant</h2>
        <div className="chat-box">
          {messages.map((msg, idx) => (
            <div key={idx} className={`chat-msg ${msg.role === "user" ? "chat-user" : "chat-bot"}`}>
              <div className="chat-role">{msg.role === "user" ? "You" : "Assistant"}</div>
              <div className="chat-text">{msg.text}</div>
              {msg.sources && msg.sources.length > 0 && (
                <div className="chat-sources">
                  <strong>Sources:</strong>
                  <ul>
                    {msg.sources.map((src, sIdx) => (
                      <li key={sIdx}>
                        {src.manual_name} — {src.section}{" "}
                        <a href={src.download_url} target="_blank" rel="noreferrer">
                          Download manual
                        </a>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ))}
          {loading && <div className="muted">Thinking...</div>}
        </div>

        {error && <div className="error">{error}</div>}

        <form onSubmit={handleSend} className="chat-form">
          <input
            type="text"
            placeholder="Ask about products, cart, orders, or manuals..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={loading}
          />
          <button type="submit" className="btn" disabled={loading || !question.trim()}>
            Send
          </button>
        </form>
      </div>

      <div className="wide-card">
        <h3>Download manuals</h3>
        {manuals.length === 0 ? (
          <p className="muted">No manuals listed yet.</p>
        ) : (
          <ul className="manual-list">
            {manuals.map((m) => (
              <li key={m.url}>
                <a href={m.url} target="_blank" rel="noreferrer">
                  {m.name} (PDF)
                </a>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
