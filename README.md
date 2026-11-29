# MM TM Matrimony Admin Platform

FastAPI and React administration platform for a Tamil matrimony service. The implemented foundation includes JWT access/refresh-token rotation, role permissions, tenant isolation, audit records, member-profile CRUD, verification and photo moderation, interactions/matching, mobile control commands, WebSocket events, a responsive admin dashboard, Alembic migrations, and OpenAPI at `/docs`.

## Run with Docker

Set a non-default JWT secret, then start the complete stack (PostgreSQL, Redis, API, and web app):

```powershell
$env:JWT_SECRET_KEY = "generate-a-long-random-secret-here"
docker compose up --build
```

The web console is at `http://localhost:8080`; API documentation is at `http://localhost:8000/docs`.

After the containers are running, create the first administrator once:

```powershell
docker compose exec backend python scripts/bootstrap.py --name "Platform Admin" --email admin@example.com
```

## Local development

Copy `backend/.env.example` to `backend/.env`, set `DATABASE_URL` to a running PostgreSQL instance (or `sqlite:///./app.db` for a disposable local database), and set a real `JWT_SECRET_KEY`.

```powershell
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Set-Location backend
..\.venv\Scripts\alembic.exe upgrade head
..\.venv\Scripts\python.exe scripts\bootstrap.py --name "Platform Admin" --email admin@example.com
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

In a second shell:

```powershell
Set-Location frontend
npm ci
npm run dev
```

## Verification

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m pytest tests
Set-Location ..\frontend
npm.cmd run build
```

Never commit `backend/.env`, database files, or credentials. The bootstrap command reads the initial password without echoing it and refuses to create a second super administrator.

