# 🇰🇪 Hardware Infrastructure Manager (Shadow IMS)

A professional **Hardware Inventory Management System** built with Python and Streamlit. This platform creates a "Digital Twin" of physical hardware assets, enabling precise tracking, multi-user auditing, and financial forecasting.

## 📋 Overview
Infrastructure is the backbone of technology. **NJH IMS** was developed to bridge the gap between physical hardware deployment and digital data tracking, providing "enough data for forecasting" through a robust audit trail.



## ✨ Key Features
* **🛡️ Secure RBAC:** Role-Based Access Control for Admins and Cashiers via `secret.json`.
* **💰 KES Valuation:** Real-time financial insights and total asset valuation in Kenyan Shillings.
* **📦 Shadow Registry:** Track items by specific storage locations (e.g., Kajiado-Rack1, Nairobi-ShelfA).
* **📜 System Audit Trail:** Every action (Add/Delete) is logged with a timestamp and user ID.
* **🕒 Procurement Intelligence:** Track lead times to identify critical stock risks early.

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **UI Framework:** Streamlit
- **Data Analysis:** Pandas
- **Database:** CSV (Flat-file architecture)

## 📦 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/eugenembugua/NJH-Infrastructure-IMS.git](https://github.com/eugenembugua/NJH-Infrastructure-IMS.git)
   cd NJH-Infrastructure-IMS
2. Install Dependencies:
    Bash
    pip install -r requirements.txt

3. Configure Secrets:
    Copy the example file: cp secret.json.example secret.json
    Edit secret.json to set your private Admin and Cashier passwords.

4. Launch the Dashboard:
    Bash
    streamlit run app.py

5. Forecasting Data Structure
The system automatically generates an audit.log which tracks inventory "velocity." This allows for:
    Burn Rate Analysis: Identifying how quickly hardware is consumed per location.
    Lead-Time Optimization: Adjusting procurement cycles based on historical vendor performance.

6. Privacy & Security
Files like secret.json, inventory.csv, and audit.log are included in the .gitignore to prevent sensitive infrastructure data from being committed to the public repository.

Developed by Eugene | Building smarter infrastructure for Kenya 🇰🇪