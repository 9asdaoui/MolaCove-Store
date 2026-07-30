# MolaCove

Full-stack boilerplate — **Next.js 15** · **FastAPI** · **PostgreSQL 16** · **Docker Compose**

## Project Structure

```
MolaCove/
├── backend/                  # Python FastAPI
│   ├── app/
│   │   ├── api/v1/           # Versioned REST endpoints
│   │   ├── core/             # Settings & config
│   │   ├── db/               # SQLAlchemy session & base
│   │   ├── models/           # ORM models (add here)
│   │   └── main.py           # App entry-point
│   ├── alembic/              # Database migrations
│   ├── alembic.ini
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 # Next.js 15 (App Router)
│   ├── src/
│   │   ├── app/              # Pages & layouts
│   │   └── lib/api.ts        # Typed fetch client
│   ├── next.config.ts
│   ├── tsconfig.json
│   └── Dockerfile
├── docker-compose.yml        # Orchestrates all 3 services
├── .env                      # Dev environment variables
└── .env.example              # Template for .env
```

## Quick Start

```bash
# 1. Start all services
docker compose up --build

# 2. Services
#   Frontend  → http://localhost:3000
#   Backend   → http://localhost:8000
#   API docs  → http://localhost:8000/api/v1/docs
#   DB        → localhost:5432

# 3. Run migrations (first time or after model changes)
docker compose exec backend alembic upgrade head
```

## Development

### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Add a new migration
```bash
docker compose exec backend alembic revision --autogenerate -m "describe_change"
docker compose exec backend alembic upgrade head
```
