# 🐛 BugBuster – Bug Tracker Application

A full-stack bug tracking application built with **Flask**, **Bootstrap 5**, and **MySQL**.  
Track, manage, and resolve bugs with role-based access control and a complete audit trail.

---

## ✨ Features

- **Role-Based Access** – Testers log & edit bugs; Developers update status
- **Dashboard** – Stats cards + interactive charts (Chart.js)
- **Bug Management** – Full CRUD with severity, priority, and module tracking
- **Filters** – Filter bug list by status, severity, and priority
- **Audit Log** – Every status change recorded with user + timestamp
- **Dark Theme UI** – Glassmorphism cards, gradient badges, responsive design

---

## 🛠️ Tech Stack

| Layer      | Technology              |
|------------|-------------------------|
| Frontend   | HTML + Bootstrap 5      |
| Backend    | Flask (Python)          |
| Database   | MySQL                   |
| Charts     | Chart.js                |
| Icons      | Bootstrap Icons         |
| Font       | Inter (Google Fonts)    |

---

## 📁 Project Structure

```
BugBuster/
├── app.py                  # Flask app – routes & session management
├── db.py                   # MySQL connection (reads from .env)
├── bug_dao.py              # Data access layer – all SQL queries
├── bugtracker.sql          # Database schema + seed data
├── .env                    # Environment variables (DB credentials)
├── .gitignore              # Git ignore rules
├── templates/
│   ├── base.html           # Layout wrapper + navbar
│   ├── login.html          # Login page
│   ├── dashboard.html      # Stats overview + charts
│   ├── bugs.html           # Bug list + filters
│   ├── add_bug.html        # Report new bug form
│   ├── edit_bug.html       # Edit bug form
│   └── bug_detail.html     # Bug detail + audit log
└── static/
    ├── css/style.css       # Custom dark theme styles
    └── js/main.js          # Client-side enhancements
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- MySQL Server
- MySQL Workbench (recommended)

### 1. Install Dependencies

```bash
pip install flask mysql-connector-python python-dotenv
```

### 2. Configure Database Credentials

Edit the `.env` file with your MySQL credentials:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=yourpassword
DB_NAME=bugtracker
```

### 3. Set Up the Database

Open **MySQL Workbench**, connect to your server, and run:

```bash
mysql -u root -p < bugtracker.sql
```

Or open `bugtracker.sql` in Workbench and execute it (⚡ button).

This creates the `bugtracker` database, all tables, and 4 sample users.

### 4. Run the Application

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## 👥 Demo Accounts

| Role      | Email                    | Password      |
|-----------|--------------------------|---------------|
| Tester    | alice@bugbuster.com      | password123   |
| Developer | bob@bugbuster.com        | password123   |
| Tester    | carol@bugbuster.com      | password123   |
| Developer | dave@bugbuster.com       | password123   |

---

## 📊 Database Schema

### `users`
| Column     | Type                          |
|------------|-------------------------------|
| user_id    | INT, PK, AUTO_INCREMENT       |
| name       | VARCHAR(60)                   |
| email      | VARCHAR(80), UNIQUE           |
| password   | VARCHAR(255), hashed          |
| role       | ENUM('Tester', 'Developer')   |
| created_at | TIMESTAMP                     |

### `bugs`
| Column      | Type                                  |
|-------------|---------------------------------------|
| bug_id      | INT, PK, AUTO_INCREMENT               |
| title       | VARCHAR(100)                          |
| description | TEXT                                  |
| severity    | ENUM('Critical', 'Major', 'Minor')   |
| priority    | ENUM('High', 'Medium', 'Low')        |
| status      | ENUM('New', 'Open', 'Fixed', 'Closed') |
| module      | VARCHAR(50)                           |
| reported_by | INT, FK → users                       |
| assigned_to | INT, FK → users                       |
| created_at  | TIMESTAMP                             |
| updated_at  | TIMESTAMP (on update)                 |

### `audit_log`
| Column     | Type                   |
|------------|------------------------|
| log_id     | INT, PK, AUTO_INCREMENT|
| bug_id     | INT, FK → bugs         |
| old_status | VARCHAR(20)            |
| new_status | VARCHAR(20)            |
| changed_by | INT, FK → users        |
| changed_at | TIMESTAMP              |

---

## 📝 License

This project is for educational purposes.
