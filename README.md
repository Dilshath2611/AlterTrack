# AlterTrack — Bespoke & Alterations Atelier OS

A bespoke tailoring management and order tracking web application designed specifically for tailors, seamstresses, and custom ateliers, built from the **Stitch UI design system**.

---

## 🌟 Key Features

1. **Craftsmanship-Inspired Landing Page**
   - High-fidelity typography (`Newsreader` serif, `Manrope`, `JetBrains Mono`).
   - Atelier craftsmanship visual styling with bespoke basting borders and warm parchment linen color palette (`#fbf9f6`, `#050505`, `#9c4328`).
   - Instant docket retrieval widget for customers.
   - Interactive live phase simulator (Intake, Cutting, Basting/Sewing, Pressing, Ready for Pickup).

2. **Tailor Registration & Multi-Tenant Authentication**
   - Secure login and registration powered by **Flask-Login** and password hashing via `werkzeug.security`.
   - Separate data isolation for each tailor account: Each tailor only accesses and manages their own dockets, customer profiles, and financial metrics.
   - Convenient 1-click **Demo Tailor Login** for quick testing.

3. **Atelier Admin Dashboard**
   - Real-time workshop metrics: **Active Dockets**, **In Progress**, **For Pickup / Ready**, and **Urgent / Overdue**.
   - Weekly atelier financial intake tracking: Total revenue, Collected deposits, and Pending balances.
   - Dynamic search by client name, ticket #, mobile number, or cloth type.
   - Status tabs: *All*, *Ready*, *Urgent*, *In Progress*, plus dropdown filters for *Category* and *Payment Status*.

4. **Full Order Docket Lifecycle (CRUD)**
   - Create, view, edit, and delete alteration and bespoke order dockets.
   - Automated generation of unique tracking identifiers (e.g. `ALT-1042`, `ALT-8842`).
   - Detailed garment intake specifications: Article category, fabric composition, holding bay rack location, chalk marks, instructions, and body measurements.

5. **Customer Order Tracking (Zero-Login Public Tracking)**
   - Allows customers to track their garment progress using only their **Tracking ID** and **Mobile Phone Number** (or last 4 digits).
   - **Zero customer registration required**.
   - **Strict Privacy Protection**: Customer identities and phone numbers are masked (e.g., `Vikram M.` and `•••• ••8841`) to prevent data exposure over public tracking URLs.
   - Digital **Express Handover Pass** with QR simulation for contactless boutique counter pickup.
   - Boutique counter contact, pickup hours, and directions.

6. **Order Status Progression & Timeline**
   - 6 structured workflow stages: `Intake` → `Cutting` → `In Sewing` → `Pressing` → `Ready for Pickup` → `Collected`.
   - Timestamped docket history log tracking each stage transition.
   - One-click workflow stage progression from the order details view.

7. **Delivery Deadlines & Overdue Detection**
   - Real-time calculation of due dates.
   - Distinct visual badges for **URGENT** priority and pulsating **OVERDUE** indicators.

8. **Payment & Deposit Tracking**
   - Live calculation of total order cost, advance payment, and remaining balance.
   - Payment status tracking: `Pending`, `Partial`, and `Paid`.
   - One-click balance settlement button at handover.

9. **Bilingual Support (English & Tamil / தமிழ்)**
   - Full bilingual support with English and Tamil dictionaries.
   - Clean language toggle switch in the navigation bar.
   - Dynamic translations across landing, authentication, dashboard metrics, order forms, statuses, and customer tracking.

---

## 🛠️ Technology Stack

- **Backend**: Python 3 (Flask 3.x)
- **Database**: SQLite via Flask-SQLAlchemy & SQLAlchemy 2.0
- **Authentication**: Flask-Login
- **Frontend**: HTML5, Tailwind CSS (with Stitch Bespoke theme tokens), Vanilla JavaScript
- **Icons & Typography**: Google Fonts (`Newsreader`, `Manrope`, `JetBrains Mono`), Material Symbols Outlined
- **Responsive**: Mobile, tablet, and desktop optimized

---

## 📁 Project Structure

```
AlterTrack/
├── app.py                  # Flask entry point, routes, API endpoints, context processors
├── config.py               # Application configuration and SQLite database URI
├── models.py               # Database models: User (Tailor), Order, OrderStatusLog
├── translations.py         # English and Tamil (தமிழ்) translation dictionaries
├── seed_data.py            # Sample data seeder (tailor shops, sample orders, timeline logs)
├── test_app.py             # Comprehensive automated test suite
├── requirements.txt        # Python dependency manifest
├── README.md               # Documentation and setup instructions
├── static/
│   ├── css/
│   │   └── custom.css      # Stitch basting borders, custom scrollbar, print styles
│   └── js/
│       └── app.js          # Interactive phase simulator, live balance calculator, search
└── templates/
    ├── base.html           # Master layout with Stitch theme, navbar, lang switcher
    ├── index.html          # Public landing page with live phase simulator
    ├── auth/
    │   ├── login.html      # Tailor sign in (includes 1-click demo buttons)
    │   └── register.html   # Atelier workshop registration
    ├── dashboard/
    │   ├── index.html      # Tailor admin dashboard with metrics, search, and filters
    │   ├── order_form.html # Create / Edit order ticket with 3-step check-in
    │   └── order_detail.html # Docket details, 6-stage stepper, and client contact
    └── tracking/
        └── index.html      # Customer public tracking with Express Handover Pass
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+ (tested on Python 3.14)
- `pip` package manager

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Initialize & Seed Database
The application automatically creates and seeds the SQLite database (`altertrack.db`) on first start, or you can run:
```bash
python seed_data.py
```

### 4. Run the Development Server
```bash
python app.py
```
Open your browser and navigate to: **`http://localhost:5000`**

---

## 🧪 Running Automated Tests

Run the full automated test suite covering all 12 functional requirements:
```bash
python -m unittest test_app.py
```
All 8 test suites will execute in an isolated in-memory database.

---

## 🔑 Pre-Seeded Accounts for Immediate Testing

### Tailor Accounts (Workshop Management)
1. **Atelier Heritage (Mumbai)**
   - **Email**: `rajesh@atelierheritage.com`
   - **Password**: `tailor123`
   - **Master Tailor**: Masterji Rajesh Sharma
   - **Dockets**: 7 active orders (`ALT-1042`, `ALT-1046`, `ALT-9042`, `ALT-8842`, `ALT-7719`, `ALT-6520`, `ALT-5412`)

2. **Chennai Bespoke Crafts (Chennai)**
   - **Email**: `karthik@chennaibespoke.com`
   - **Password**: `tailor123`
   - **Master Tailor**: Karthik Pandian
   - **Dockets**: 2 active orders (`ALT-2021`, `ALT-2022`)

*(Tip: You can also click the demo tailor buttons on the `/login` page for instant 1-click sign-in).*

---

### Customer Tracking Test Cases (Public / No Login Required)

Navigate to **`http://localhost:5000/track`** and enter any of the following combinations:

| Ticket # | Phone (Last 4 digits) | Garment Description | Current Status |
| :--- | :--- | :--- | :--- |
| **`ALT-1042`** | `8841` | Scottish Tweed Bespoke Suit | **Ready for Pickup** |
| **`ALT-1046`** | `2341` | Raymond Super 150s Wool Twill | **In Sewing** |
| **`ALT-9042`** | `3210` | Deconstructed Silk Linen Blazer | **Cutting** |
| **`ALT-8842`** | `2345` | Italian Heavy Silk Georgette Gown | **Pressing (Urgent)** |
| **`ALT-6520`** | `8877` | English Worsted Wool Navy Suit | **In Sewing (Overdue)** |
| **`ALT-2021`** | `3456` | Kanchipuram Pure Silk Blouse | **Ready for Pickup** |

---

## 🔒 Customer Privacy Protection Details

AlterTrack implements privacy by design:
- Public tracking requires matching **both** the Tracking ID **and** the customer's phone number (exact match or last 4 digits).
- The public tracking screen never exposes full phone numbers or private tailoring financial margins. Customer names are automatically masked (e.g. `Vikram M.` instead of full personal identity).
- Tailors operate in fully isolated tenants; SQL queries are strictly filtered by the authenticated user's ID (`Order.tailor_id == current_user.id`).
