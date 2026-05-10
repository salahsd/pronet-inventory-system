# PRONET Shop & Warehouse Management System

![PRONET](https://img.shields.io/badge/Python-3.13-blue.svg)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-brightgreen)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green.svg)

PRONET is a modern, responsive, and robust desktop application built with Python and CustomTkinter for managing point of sale (POS), inventory, customers, suppliers, and financial treasury. It serves as a Mini-ERP system for small to medium-sized retail businesses and warehouses.

## ✨ Key Features

- **🛡️ Role-Based Access Control (RBAC):** Secure login with varying permissions for Admins, Cashiers, and Storekeepers.
- **🛒 Advanced POS:** Fast barcode scanning, cart management, VAT, discounts, and PDF receipt generation.
- **📦 Inventory Management:** Real-time stock tracking with low-stock alerts.
- **💳 Debt Management:** Integrated partial payments and balance tracking for both Customers and Suppliers.
- **💰 Treasury & Cash Flow:** Tracks all income and expenses automatically, with manual entry support.
- **📩 End-of-Session Reports:** Automatically emails a comprehensive session report (sales, purchases, cash flow) to admins upon user logout.
- **🌍 Multi-language Support:** Arabic, English, and French interfaces.
- **🌙 Modern UI:** Built with CustomTkinter supporting Dark and Light themes.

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
