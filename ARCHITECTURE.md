# Architecture

## 1. System Flow
`ReactJS website (frontend) -> FastAPI server (backend) -> Neon PostgreSQL (cloud database)`

## 2. Responsibilities
- **Login & Auth Check:** Handled in the FastAPI backend using JWT bearer tokens (`Authorization: Bearer <token>`). Protected routes verify the token; admin routes also verify `is_admin = true`.
- **Product, Cart & Order Work:** All business logic and database reads/writes happen in FastAPI route handlers/services; ReactJS only renders UI and calls the API.
- **Place Order:** Runs in a single database transaction that turns the user's cart into an order, saves the delivery details, reduces product stock, and empties the cart together.
- **Demo Accounts (Learning Only):** On backend startup, `user@shop.com` / `User@123` and `admin@shop.com` / `Admin@123` are created if they do not already exist.

## 3. Database Tables (Neon PostgreSQL)
`users`, `products`, `cart`, `cart_items`, `orders`, `order_items`

## 4. API Endpoints
- `GET /health` - health check
- `POST /api/register` - name, email, password
- `POST /api/login` - email, password; returns `access_token` and `is_admin`
- `GET /api/products` - list all products
- `POST /api/products` (admin only) - name, description, price, stock
- `POST /api/cart` - product_id, quantity
- `GET /api/cart` - items and total
- `POST /api/orders` - full_name, phone, address, city, postal_code
- `GET /api/orders` - the user's own orders, newest first
- `GET /api/admin/orders` (admin only) - all orders with the user's name and email, newest first (read-only; only admin order API)
- `POST /api/chat` (logged-in user) - question; returns answer and, for manuals, sources (no other new API)
- **Errors:** `{"detail": "short message"}`

## 5. Shop Assistant

### Question Flows
- **Shop questions:** `Chat page -> chat API -> Orchestrator (Groq) -> Product Search, Cart or Order agent -> Neon data -> answer`
- **Manual questions:** `Chat page -> chat API -> Orchestrator (Groq) -> Product Manuals agent -> Chroma DB search -> answer with source`

### Preparing & Downloading Manuals
- **Preparing manuals:** `PDF -> clean -> chunks -> Chroma DB`
- **Downloading a manual:** Served as a plain static PDF file (no API).

### Agent Access Rules
- **Orchestrator:** Routes questions only; never reads the database or manuals directly.
- **Product Search:** Read-only access to `products`.
- **Cart:** Read and add access only to the logged-in user's own `cart` and `cart_items`.
- **Order:** Read-only access only to the logged-in user's own `orders` and `order_items` (never places an order).
- **Product Manuals:** Read-only access to the indexed manual chunks in Chroma DB.
