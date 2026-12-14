# UI / UX Specification

## Navigation Bar
- Visible on all screens: app title, links to **Home**, **Cart**, **My Orders**, **Login / Register** (when logged out), or **Logout** (when logged in).
- Admin users also see **Add Product** and **Dashboard** links.

## 1. Home / Product List (`/`)
- **Sees:** A grid or list of products showing each product's image (if any), name, description, price, and stock.
- **Can do:** Click **Add to cart** on any product (prompts or redirects to Login if not logged in).
- **Goes next:** Stays on Home to add more items, or clicks **Cart** in the navigation bar.

## 2. Cart (`/cart`)
- **Sees:** List of cart items (product name, quantity, unit price, line subtotal) and the overall cart total.
- **Can do:** Review items and click **Proceed to Checkout** (disabled or hidden if cart is empty).
- **Goes next:** **Checkout** page (or back to **Home** if cart is empty).

## 3. Checkout (`/checkout`)
- **Sees:** Delivery details form (`full name`, `phone`, `address`, `city`, `postal code`) and an order summary with items and total.
- **Can do:** Fill in the delivery details and click **Place Order**.
- **Goes next:** Shows a confirmation/success message and navigates (or links) to **My Orders**.

## 4. My Orders (`/orders`)
- **Sees:** A list of the logged-in user's orders, each showing items, delivery details, total, status, and date.
- **Can do:** Read past and newly placed orders.
- **Goes next:** **Home** to continue shopping.

## 5. Dashboard — Admin Only (`/admin/dashboard`)
- **Sees:** A read-only table of all orders across all users with columns: order number, user name and email, items, delivery details, total, status, and date.
- **Can do:** View and review all customer orders (read-only).
- **Goes next:** **Add Product** or **Home**.

## 6. Login & Register (`/login`, `/register`)
- **Login Sees:** Email and password inputs, a **Login** button, two helper buttons (**Use demo user** and **Use demo admin**), and a link to Register.
- **Login Can do:** Enter credentials manually or click **Use demo user** / **Use demo admin** to fill in the demo email and password, then submit.
- **Register Sees:** Name, email, and password inputs, a **Register** button, and a link to Login.
- **Register Can do:** Create a new customer account.
- **Goes next:** After Login, goes to **Home** (or **Dashboard** for admin). After Register, goes to **Login** (or **Home** if auto-logged in).

## 7. Add Product — Admin Only (`/admin/add-product`)
- **Sees:** A simple form for product details (name, description, price, stock, image URL).
- **Can do:** Fill out the form and submit to create a new product.
- **Goes next:** **Home** (to see the new product) or **Dashboard**.

## 8. Shop Assistant (`/assistant`)
- **Sees:** A **Shop Assistant** link in the main navigation menu (same header/footer layout as all other pages), a single chat area for both shop and manual questions (no second chat and no mode selector), a message input box, a **Send** button, a loading indicator (e.g., "Thinking...") while waiting, and a small **Download manuals** list.
- **Can do:** Type a question about products, cart, orders, or product manuals and click **Send**; click **Download manual** on manual answer sources or from the **Download manuals** list.
- **Manual Sources:** Answers from product manuals display the manual name, section, and a **Download manual** link.
- **Messages:** Clear, friendly messages for:
  - **No data:** e.g., empty cart or no orders yet.
  - **Not found in manuals:** e.g., "I could not find that in the product manuals."
  - **Unclear question:** asks the user to clarify what product, order, or topic they mean.
  - **Refused question:** politely refuses off-topic or disallowed requests (such as placing orders in chat or viewing other users' data).
  - **Error:** short, safe message without technical details.
- **Goes next:** Continues chatting or navigates to **Products**, **Cart**, **Checkout**, or **My Orders**.
