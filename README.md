# AgriSathi — Smart Agriculture Management Platform

AgriSathi is a modular-monolith agricultural SaaS platform built with **Python 3.12+ (FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2)**, **MySQL 8**, and **React (Vite, Tailwind CSS, React Router, Axios, Recharts, i18next)** with full **English** and **Telugu (తెలుగు)** support.

## Architecture Overview

- **Backend (`backend/`)**: FastAPI modular monolith under `/api/v1` with normalized SQLAlchemy 2.0 models (27 tables), Alembic migrations, Argon2id password hashing, short-lived JWT access tokens, rotating SHA-256 hashed refresh tokens in `HttpOnly` cookies, and strict role-based authorization (`farmer`, `expert`, `admin`).
- **Database (`MySQL 8`)**: Normalized schema using `DECIMAL(10, 2)` for mandi prices and `DECIMAL(8, 2)` for landholdings, proper foreign keys, composite indexes, and unique constraints.
- **Frontend (`frontend/`)**: Responsive React SPA with dedicated dashboards for Farmers, Agricultural Experts, and Administrators, Recharts market visualizations, and bilingual English/Telugu switching.
- **External Integrations (`backend/app/integrations/agmarknet.py`)**: Connects to `data.gov.in` Agmarknet API when `DATA_GOV_API_KEY` is configured. When no API key is configured, sample records are clearly marked `is_demo_data = true` / **Demo Data**.

## Quick Start with Docker Compose

1. Copy `.env.example` to `.env` and set secure values for `MYSQL_PASSWORD`, `MYSQL_ROOT_PASSWORD`, and `JWT_SECRET_KEY`:
   ```bash
   cp .env.example .env
   ```
2. Start MySQL 8, FastAPI backend (with automatic `alembic upgrade head`), and the React frontend:
   ```bash
   docker compose up --build
   ```
3. Open `http://localhost:3000` in your browser.
   - The initial administrator account is created from the `INITIAL_ADMIN_EMAIL` and `INITIAL_ADMIN_PASSWORD` environment settings during backend startup. Configure these securely before first boot.
   - Interactive API docs (OpenAPI/Swagger) are available at `http://localhost:8000/docs`.

## Local Development Setup (Without Docker)

### 1. MySQL 8 Database
Create a UTF8MB4 database and user in MySQL 8:
```sql
CREATE DATABASE agrisathi_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'agrisathi_user'@'localhost' IDENTIFIED BY 'YOUR_STRONG_PASSWORD';
GRANT ALL PRIVILEGES ON agrisathi_db.* TO 'agrisathi_user'@'localhost';
FLUSH PRIVILEGES;
```

### 2. Backend (FastAPI + Alembic)
```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure DATABASE_URL and JWT_SECRET_KEY in ../.env
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```

## Running Tests

- **Backend (Pytest + HTTPX)**:
  ```bash
  cd backend
  pytest -v
  ```
  By default, tests run against an isolated in-memory database; set `TEST_DATABASE_URL` to test directly against MySQL 8.

- **Frontend (Vitest + Testing Library)**:
  ```bash
  cd frontend
  npm test
  ```

## Agmarknet / data.gov.in Configuration

1. Obtain an API key from [data.gov.in](https://data.gov.in).
2. Set `DATA_GOV_API_KEY=<your_key>` in `.env`.
3. Sign in as an Administrator, open **Admin Console → Data Sync Logs**, and click **Run Market Sync**.
4. Without `DATA_GOV_API_KEY`, the sync client records a `demo_fallback` entry in `data_sync_logs` and keeps the clearly labeled demo dataset active without fabricating live prices.

## Troubleshooting

- **MySQL connection refused on startup**: Wait for MySQL healthcheck to finish or verify `DATABASE_URL` host (`mysql` inside Docker Compose vs `localhost` for local runs).
- **CORS or Refresh Cookie issues**: Ensure `CORS_ORIGINS` includes the exact frontend origin (e.g., `http://localhost:3000`) and `COOKIE_SECURE=false` for local plain HTTP development (`true` in HTTPS production).
- **Alembic module import errors**: Run `alembic` commands from inside the `backend/` directory where `alembic.ini` resides.
