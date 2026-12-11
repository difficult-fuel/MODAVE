# MODAVÉ — B2C Fashion E-Commerce Platform

> **Wear Your Style. Define Your Identity.**

---

## 1. Project Overview

**MODAVÉ** is a full-stack B2C fashion e-commerce web application built with **Python (Flask)**, **SQLite**, and modular **HTML5 / CSS3 / Vanilla ES Modules**. It simulates a complete modern online fashion retail store across four collections—**Men**, **Women**, **Kids**, and **Accessories**—covering customer authentication, profile management, catalogue search and filtering, variant-level product detail pages, stock-validated shopping cart persistence, atomic checkout, and customer order history.

---

## 2. Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Backend Framework** | Python 3.14, Flask 3.1.0, Werkzeug 3.1.9 |
| **Database** | SQLite 3 (normalized relational schema with `PRAGMA foreign_keys = ON`) |
| **Authentication & Security** | HTTP-only session cookies, Werkzeug password hashing (`scrypt` / PBKDF2), server-side validation |
| **Frontend** | Semantic HTML5, responsive CSS3 (Grid/Flexbox), modular Vanilla JavaScript (ES Modules) |
| **Configuration & Testing** | `python-dotenv`, `pytest` |

---

## 3. Prerequisites

Ensure the following are installed locally before setting up the project:

- **Python 3.10+** (tested on Python 3.14.11) with `pip` and `venv`
- **Git** (to clone the repository)
- A modern web browser (Chrome, Edge, Firefox, or Safari)

---

## 4. Installation Instructions

1. **Clone the repository and enter the project directory:**

   ```bash
   git clone https://github.com/difficult-fuel/MODAVE.git
   cd MODAVE
   ```

2. **Create and activate a Python virtual environment:**

   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

---

## 5. Environment Configuration

Copy `.env.example` to `.env` and adjust values as needed for your environment:

```bash
cp .env.example .env
```

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `FLASK_ENV` | Runtime mode (`development` or `production`) | `development` |
| `SECRET_KEY` | Cryptographic key used to sign session cookies | Replace with a random secret string |
| `SESSION_COOKIE_SECURE` | Set `true` only when serving over HTTPS | `false` |
| `DATABASE_PATH` | Relative path to the SQLite database file | `instance/modave.db` |
| `PORT` | HTTP port for the Flask development server | `5000` |

> **Security Note:** Never commit `.env` or production `SECRET_KEY` values to version control. `.env` and `instance/` are excluded via `.gitignore`.

---

## 6. Database Setup

The SQLite database is automatically initialized from `schema.sql` and seeded with 36 products (with multi-photo galleries and size/colour variants) plus a sample customer account when the Flask application starts.

- **Schema tables (`schema.sql`):**
  - `users` — customer accounts, hashed passwords, default shipping addresses
  - `products` — curated catalogue across `Men`, `Women`, `Kids`, and `Accessories`
  - `product_variants` — per-size and per-colour inventory and variant SKUs
  - `cart_items` — persistent shopping bag rows linked to `user_id` or anonymous `session_id`
  - `wishlist_items` — saved customer/guest wishlist items
  - `orders` — order headers, shipping details, payment metadata, and totals
  - `order_items` — immutable line-item snapshots captured at purchase time

- **Sample Customer Account (for quick evaluation):**
  - **Email:** `demo@modave.in`
  - **Password:** `Modave@2026`
  - You can also register a brand-new customer account directly from the **Sign In / Create Account** modal.

- **Resetting the database:** Delete `instance/modave.db` and restart the server to re-create and re-seed fresh sample data.

---

## 7. Running the Application

1. **Start the Flask server (serves both the REST API and the frontend UI):**

   ```bash
   python app.py
   ```

2. **Open in your browser:**

   Visit `http://localhost:5000`

3. **Run the automated test suite:**

   ```bash
   pytest -v
   ```

---

## 8. Project Structure

```text
MODAVE/
├── app.py                      # Flask application factory and server entrypoint
├── config.py                   # Base and Testing configuration classes
├── schema.sql                  # Normalized SQLite schema and indexes
├── requirements.txt            # Python package dependencies
├── .env.example                # Environment variable template
├── .gitignore                  # Git exclusion rules
├── backend/
│   ├── db.py                   # SQLite connection lifecycle, schema init, and seed data
│   ├── security.py             # Password hashing, input validators, auth decorator
│   ├── services/
│   │   ├── catalog.py          # Product search, category filters, variant matrix
│   │   ├── cart.py             # Cart persistence, stock checks, guest-to-user merge
│   │   └── orders.py           # Atomic checkout transaction and order history
│   └── routes/
│       ├── auth.py             # /api/auth/* endpoints
│       ├── products.py         # /api/products/* endpoints
│       ├── wishlist.py         # /api/wishlist/* endpoints
│       ├── cart.py             # /api/cart/* endpoints
│       ├── orders.py           # /api/orders/* endpoints
│       └── pages.py            # Storefront page & /health routes
├── templates/
│   └── index.html              # Responsive storefront HTML shell
├── static/
│   ├── css/style.css           # Editorial luxury dark theme and responsive layout
│   ├── js/                     # Modular frontend ES modules (api, state, auth, catalog, product, cart, checkout, main)
│   └── images/                 # Local product photography (.webp)
└── tests/
    ├── conftest.py             # Isolated temporary SQLite test fixture
    ├── test_auth.py            # Authentication & profile management tests
    ├── test_catalog.py         # Catalogue, filtering, and variant tests
    ├── test_cart.py            # Cart validation & guest merge tests
    └── test_orders.py          # Atomic checkout & order history tests
```

---

## 9. Implemented Features

- **Module 1 — User Authentication & Profile Management:** Registration, login, HTTP-only session authentication, Werkzeug password hashing, field validation, profile & default shipping address updates, password changes, and logout.
- **Module 2 — Product Catalogue & Category Management:** 36 curated items (9 per collection) across `Men`, `Women`, `Kids`, and `Accessories` with live search, category filtering, trending/price/newest sorting, in-stock filtering, wishlist saving, colour swatches, hover lookbook previews, and stock badges.
- **Module 3 — Product Details & Variant Selection:** Dedicated product detail views (`/product/<slug>`) with colour swatches, size pills, real-time per-variant stock counts, out-of-stock prevention, fabric/fit notes, and SKU display.
- **Module 4 — Shopping Cart Management:** Slide-over bag drawer, stock-validated add/update/remove operations, free-shipping progress bar (free above ₹2,000), server-authoritative pricing & included GST calculation, and automatic guest-to-user cart merge on login.
- **Module 5 — Checkout & Order Management:** Validated Indian shipping address form, payment method selection (`COD`, simulated `UPI`, simulated `CARD`), atomic `BEGIN IMMEDIATE` stock deduction, unique order numbers (`MDV-YYYYMMDD-XXXXXX`), printable order confirmation, and per-customer order history.

---

## 10. Known Limitations

- **Simulated Payments:** `UPI` and `CARD` options simulate instant confirmation without integrating a live third-party payment gateway (e.g., Razorpay/Stripe).
- **External Stock Photography:** Four primary menswear product images are bundled locally in `static/images/`; remaining product photos use external Unsplash URLs (with an automatic branded SVG fallback if offline).
- **Order Lifecycle Progression:** Newly placed orders start in `Confirmed` status; an administrative fulfillment dashboard for transitioning orders through `Shipped` and `Delivered` is outside the current customer storefront scope.
- **Serverless SQLite on Vercel:** `vercel.json` and `config.py` are pre-configured so the app can deploy on Vercel using `/tmp/modave.db` for demo evaluation; however, `/tmp` storage is ephemeral across serverless cold starts, so long-term production persistence on Vercel would require switching `backend/db.py` to a managed Postgres/libSQL database.
