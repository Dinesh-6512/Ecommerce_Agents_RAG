# Business Requirements Document (BRD)

## 1. Goal & Users
Build a simple, beginner-friendly e-commerce web application using ReactJS, FastAPI (Python), and Neon PostgreSQL.

**Users:**
- **User (Customer):** Registers, logs in, browses products, adds items to a cart, checks out, and views their own orders.
- **Admin:** Logs in, adds new products, and views all customer orders on a read-only dashboard.

## 2. Included Features

### User Features
- **Register:** Create a new customer account.
- **Login:** Sign in with email and password.
- **View products:** See the list of available products.
- **Add to cart:** Add a product to the shopping cart.
- **View cart:** Review items currently in the cart.
- **Checkout:** Enter shipping details (full name, phone, address, city, postal code).
- **Place order:** Submit the cart and shipping details to create an order.
- **View my orders:** See a list of orders placed by the logged-in user.

### Admin Features
- **Add product:** Create a new product so it appears in the store.
- **Dashboard:** View all placed orders across all users (read-only).

## 3. Not Included (Out of Scope)
- Online payment
- Search
- Product details page
- Categories
- Edit or delete product
- Remove from cart
- Cancel order
- Changing order status

## 4. Main User Journey
- **Customer:** `Register -> Login -> View products -> Add to cart -> View cart -> Checkout -> Place order -> View my orders`
- **Admin:** `Login -> Add product` and `Login -> Dashboard`

## 5. Demo Logins (For Learning Only)
The Login page provides two quick-fill buttons that populate the email and password fields:
- **User:** `user@shop.com` / `User@123`
- **Admin:** `admin@shop.com` / `Admin@123`

## 6. Success Rules
1. A new user can register and log in, and demo login buttons fill in the User and Admin credentials.
2. Logged-in users can view products, add products to their cart, view the cart, fill out checkout fields (full name, phone, address, city, postal code), place an order, and see it in "My Orders".
3. Admin can log in, add a product (visible on the products list), and view all orders on the read-only Dashboard.
4. Data persists in Neon PostgreSQL across page reloads and server restarts.

## 7. Shop Assistant
One chat page where users ask shop or product-manual questions.

### The 5 Agents
1. **Orchestrator:** Reads the question, picks the right agent, and returns the answer (never reads the database).
2. **Product Search:** Reads products, prices, and stock.
3. **Cart:** Reads and adds items to the logged-in user's own cart.
4. **Order:** Reads the logged-in user's own orders (never places an order).
5. **Product Manuals (RAG):** Answers how-to-use, troubleshooting, and warranty questions only from synthetic PDF manuals and provides the source and download link.

### Scope & Rules
- **Allowed:** Product, price, and stock questions; viewing/adding to the user's own cart; viewing the user's own orders and status; manual questions answered from made-up PDF manuals with a download option.
- **Not Allowed:** Placing orders (use Checkout), changing/removing cart items, cancelling orders, viewing other users' data, or answering off-topic questions.
- **User Flow:** Open Shop Assistant -> ask a question -> receive an answer (manual answers include the source manual and a download link; if not found in the manuals, say so clearly).
- **Success Rules:** Questions route to the right agent, user data stays scoped to the logged-in user, manual answers come strictly from the PDFs with working download links, and off-topic or unfound questions are handled politely.
