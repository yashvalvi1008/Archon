# Secure Automated Backup System

A FastAPI-based backup and recovery project for automating database and file backups with scheduling, distributed storage simulation, verification, and restore workflows.

## ✨ Features

- Automated **full** and **incremental** backups
- Support for **MySQL**, **PostgreSQL**, **MongoDB**, **SQLite**, and file backups
- **Restore** and **time-travel recovery** flows
- **Distributed storage node** simulation for redundancy
- **Integrity verification** and audit-chain checks
- **Scheduler engine** powered by APScheduler
- Support for **remote backups over SSH**

## 🧱 Project Structure

```text
backup_system/
├── app/
│   ├── api/              # FastAPI routes
│   ├── core/             # Backup, restore, recovery, storage, security logic
│   ├── db/               # DB models, repositories, session management
│   ├── services/         # Orchestration layer
│   ├── tests/            # Unit/integration tests
│   └── utils/            # Shared helpers
├── backups/              # Generated backup artifacts
├── storage/              # Simulated distributed storage nodes
├── logs/                 # Runtime logs and reports
├── scripts/              # Helper/demo scripts
├── requirements.txt
└── README.md
```

## ⚙️ Tech Stack

- **FastAPI** for the API layer
- **SQLAlchemy** for metadata/database access
- **APScheduler** for background job scheduling
- **Cryptography** for secure backup handling
- **PyMySQL** for MySQL connectivity
- **Pytest** for testing

## 🚀 Quick Start

### 1) Clone the project

```bash
git clone <your-repo-url>
cd backup_system
```

### 2) Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3) Install dependencies

```bash
pip install -r requirements.txt
```

> If `fastapi` or `uvicorn` are not installed in your environment yet, run:
>
> ```bash
> pip install fastapi uvicorn
> ```

### 4) Run the app

```bash
uvicorn app.main:app --reload
```

The API will start at:

- `http://127.0.0.1:8000`
- Swagger docs: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## 🔌 Main API Areas

| Area | Base Path | Purpose |
|------|-----------|---------|
| Backup | `/api/v1/backups` | Create full, multi-db, incremental, and remote backups |
| Restore | `/api/v1/restore` | Restore files, versions, and self-heal flows |
| Verify | `/api/v1/verify` | Validate files and chain/integrity checks |
| Scheduler | `/api/v1/scheduler` | Start/stop scheduler and manage jobs |
| Nodes | `/api/v1/nodes` | Trigger healing and retrieve backups |

## 🧪 Run Tests

```bash
pytest app/tests -v
```

## 📤 Push to GitHub

After creating your repository on GitHub, use:

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<username>/<repo>.git
git push -u origin main
```

## 🔒 Security Note

Before pushing this project publicly:

- keep secrets in a local `.env` file
- do **not** commit backup dumps, logs, or generated storage files
- review any hardcoded local credentials and replace them with environment variables

## 📌 Notes

This repository appears to be designed as a learning/demo-friendly enterprise backup system with backup, restore, verification, scheduling, and recovery modules already separated into clear service layers.
