<<<<<<< HEAD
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
=======
# Website Design 

Please answer the questions below as best you can — don't worry about being "perfect," just tell me what comes to mind.

## Brand fundamentals
- What's the exact name of your store (spelling, capitalization)?
- Do you have a tagline or slogan?
- Pick a few words that describe your brand's personality (e.g. minimalist, bold, playful, luxury, streetwear, vintage).
- Who is your ideal customer? (age range, style, gender focus)
- Send me the logo file.
- Are there any brands you admire or that feel similar to what you're going for?

## Colors
- Do you already have brand colors (from your logo, packaging, or social media)?
- Are there any colors you want to avoid?
- Do you prefer a warm or cool palette? Bright or muted? Light or dark theme?

## Typography
- Is there a specific font already used in your logo or a one you like?
- How do you want the site to feel: modern or classic? Elegant or casual? Bold or delicate?
 
## Functionality
- What languages do you want the site in? (Arabic, French, English) at leas tzo please 
- Do you want customer accounts, wishlists, or reviews?

## assets
- Do you already have any brand guidelines document?

## Tone of voice
- How should the site "talk" to your customers — formal, friendly, fun, luxurious?

---
*Once you fill this out, I'll use it to build a full design system (colors, fonts, spacing, components) for your website.*
>>>>>>> d4afc062138696bf1eca4450257e25c1a2999796
