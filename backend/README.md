# Mizan API

FastAPI backend for Mizan's farmer, buyer, and government-manager workflows.

## Run locally

From this directory, create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Set `MIZAN_JWT_SECRET_KEY` in `.env` to a long, random value before using the API beyond local development. Start the server:

```powershell
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to explore and call the API. The SQLite database is created as `mizan.db` in the current directory. Set `MIZAN_DATABASE_URL` to a SQLAlchemy-compatible URL to use another database.

Create a government manager account through the interactive CLI (manager registration is intentionally not public):

```powershell
python -m app.create_manager
```

To populate a local development database with example farmers, buyers, listings, orders, and manager data, run:

```powershell
python -m app.seed_demo
```

The seed command only inserts the demo dataset once; it does not delete or overwrite existing records. All demo accounts use the password `MizanDemo2026!`:

- Manager: `manager.demo@mizan.dz`
- Farmers: `farmer.amina@mizan.dz`, `farmer.karim@mizan.dz`, `farmer.nour@mizan.dz`
- Buyers: `buyer.demo@mizan.dz`, `cooperative.demo@mizan.dz`

These are fictional development accounts. Do not use the shared demo password outside local development.

## API outline

- `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`
- `GET|POST /api/listings`, `GET /api/listings/mine`, `GET|PATCH|DELETE /api/listings/{listing_id}`
- `POST|GET /api/orders`, `PATCH /api/orders/{order_id}/decision`, `PATCH /api/orders/{order_id}/status`
- Manager-only season, supply-snapshot, dashboard, transfer, and export-candidate endpoints under `/api/manager`
- `GET /health`

Buyer/farmer accounts can register themselves; manager accounts are created out of band. Listings are publicly searchable, but publishing and editing require the owning farmer. Buyers create orders; only the listing's farmer can accept or decline them. The backend reserves stock on acceptance and releases sold stock when an order is marked completed.

Manager dashboard metrics are calculated from supply snapshots entered by a manager. The UI's mock regional figures are not treated as real production data.

## Tests

```powershell
python -m pytest
```

The initial version creates tables on startup for a quick local setup. Before production use, replace this with versioned database migrations and configure a production database and secret.
