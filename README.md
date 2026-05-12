# PRONET Shop & Warehouse Management System

![PRONET](https://img.shields.io/badge/Python-3.13-blue.svg)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-brightgreen)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green.svg)

PRONET is a modern, responsive, and robust desktop application built with Python and CustomTkinter for managing point of sale (POS), inventory, customers, suppliers, and financial treasury. It serves as a Mini-ERP system for small to medium-sized retail businesses and warehouses.

## 📸 Screenshots

| Login | Dashboard | POS |
|---|---|---|
| ![Login](screenshot/screenshot_1.png) | ![Dashboard](screenshot/screenshot_2.png) | ![POS](screenshot/screenshot_3.png) |

| Products | Customers | Treasury |
|---|---|---|
| ![Products](screenshot/screenshot_4.png) | ![Customers](screenshot/screenshot_5.png) | ![Treasury](screenshot/screenshot_6.png) |

| Settings | Email Report Example |
|---|---|
| ![Settings](screenshot/screenshot_7.png) | ![Email Report](screenshot/screenshot_8.png) |

## ✨ Key Features

- **🛡️ Role-Based Access Control (RBAC):** Secure login with varying permissions for Admins, Cashiers, and Storekeepers.
- **🛒 Advanced POS:** Fast barcode scanning, cart management, VAT, discounts, and PDF receipt generation.
- **📦 Inventory Management:** Real-time stock tracking with low-stock alerts.
- **💳 Debt Management:** Integrated partial payments and balance tracking for both Customers and Suppliers.
- **💰 Treasury & Cash Flow:** Tracks all income and expenses automatically, with manual entry support.
- **🧾 Invoice Detail Tracking:** Each invoice stores individual line items (`invoice_items`) with the unit price at time of sale, ensuring historical accuracy even if product prices change later.
- **📩 End-of-Session Reports:** Automatically emails a comprehensive session report (sales, purchases, cash flow) to admins upon user logout via SMTP.
- **💾 Database Backup:** Built-in backup utility to export and restore your SQLite database safely.
- **⚙️ Dynamic Settings:** Configurable company info, currency, receipt footer, and SMTP credentials from within the app (stored in a `settings` table).
- **🌍 Multi-language Support:** Arabic, English, and French interfaces.
- **🌙 Modern UI:** Built with CustomTkinter supporting Dark and Light themes.

## 🗄️ Database Architecture

PRONET uses **SQLite** with the following core tables:

| Table | Description |
|---|---|
| `users` | User accounts with bcrypt-hashed passwords and roles (admin/cashier/storekeeper) |
| `categories` | Product categories for organization |
| `products` | Product catalog with barcode, purchase/selling prices, and stock levels |
| `customers` | Customer records with debt balance tracking |
| `suppliers` | Supplier records with balance tracking |
| `invoices` | Sale and purchase invoice headers (totals, discounts, payment info) |
| `invoice_items` | Individual line items per invoice (product, quantity, unit price at sale time) |
| `treasury` | All financial transactions (income/expense) with reference tracking |
| `settings` | Key-value store for app configuration (company info, SMTP, currency) |

## 🚀 Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/pronet.git
   cd pronet
   ```

2. **Create a virtual environment (Optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python main.py
   ```

## 🔐 Default Login Credentials
* **Username:** `admin`
* **Password:** `admin123`

*(Make sure to change the password and set up your SMTP email in the Settings screen to receive end-of-session reports).*

## 🛠️ Built With

* [Python](https://www.python.org/) - The main programming language.
* [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern GUI library.
* [SQLite3](https://www.sqlite.org/) - Lightweight, serverless database.
* [ReportLab](https://docs.reportlab.com/) - PDF generation for invoices and receipts.
* [Matplotlib](https://matplotlib.org/) - Dashboard charts.
* [Bcrypt](https://pypi.org/project/bcrypt/) - Secure password hashing.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
