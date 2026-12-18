# Smart Inventory API

A FastAPI inventory API backed by PostgreSQL, SQLAlchemy, and Alembic.

## Setup

From the project directory, create and activate a virtual environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and replace `YOUR_PASSWORD` with the PostgreSQL password:

```powershell
Copy-Item .env.example .env
```

The configured database is `stock_inventory_db` at `127.0.0.1:5432`.
Keep `.env` local; it is excluded from Git.

## Database migrations

Apply pending migrations and check the current revision:

```powershell
alembic upgrade head
alembic current
```

## Run the API

```powershell
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation.

## Endpoints

- `GET /` — health message.
- `POST /items` — create an item; returns `201` and calculates `low_stock_alert` as `quantity <= min_stock`.
- `GET /items?low_stock_only=true` — list items in ascending ID order, optionally showing only low-stock items.
- `GET /items/{item_id}` — get an item; returns `404` when it does not exist.
- `PATCH /items/{item_id}` — update supplied fields and recalculate the low-stock alert.
- `DELETE /items/{item_id}` — delete an item; returns `404` when it does not exist.
