# KoreKadence
Containerized cohort management platform

## Requirements
- Docker and Docker Compose
- Make

## Development

### Setup
1. Create the environment file:
   ```
   cp backend/.env.example backend/.env
   ```
2. Open `backend/.env` and set:
   - `DJANGO_SECRET_KEY`: generate one with
     ```
     python3 -c "import secrets; print(secrets.token_urlsafe(50))"
     ```
   - `POSTGRES_PASSWORD`: any password for the local database
3. Change these values for local development. `.env.example` has production values.
   ```
   DJANGO_DEBUG=True
   DJANGO_HTTPS=False
   DJANGO_BEHIND_PROXY=False
   POSTGRES_SSLMODE=disable
   DJANGO_EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
   ```

### Run
1. Start the containers:
   ```
   make dev
   ```
2. In a second terminal, set up the database and create an admin user:
   ```
   docker compose exec backend python manage.py migrate
   docker compose exec backend python manage.py createsuperuser
   ```
3. Check that it works:
   - http://localhost:8000/api/health returns `{"status": "ok"}`
   - http://localhost:8000/api/health/db returns `{"status": "ok", "database": "ok"}`
   - http://localhost:8000/api/docs shows the API docs
   - http://localhost:8000/admin/ shows the admin login

The development server reloads automatically when code changes.

## Production-like testing
Runs the app the way it runs in production: Gunicorn, static files from the image, debug off, encrypted database connection. A local Postgres container is included. It uses separate containers and a separate database from development.

### Setup
1. Create the environment file:
   ```
   cp backend/.env.example backend/.env.prod
   ```
2. Open `backend/.env.prod` and set:
   - `DJANGO_SECRET_KEY`: generate a new one (don't reuse the development key)
   - `POSTGRES_PASSWORD`: any password for the local database
3. Change these values for local testing. There's no HTTPS certificate or proxy on your machine.
   ```
   DJANGO_HTTPS=False
   DJANGO_BEHIND_PROXY=False
   ```

### Run
1. Start the containers (this stops the development containers first):
   ```
   make prod
   ```
2. In a second terminal, set up the database and create an admin user:
   ```
   make prod-migrate
   make prod-superuser
   ```
3. Stop with `make prod-down`.

### Checks
| Command | What it shows |
|---|---|
| `make prod-db-connections` | Open database connections. Should stay at or under workers × threads. |
| `make prod-db-ssl` | Whether each database connection is encrypted (`t` = yes) |
| `make loadtest` | Sends 250 requests per second to `/api/health/db` for 1 minute and reports errors and response times |

| `GUNICORN_WORKERS` | Start with 2 × CPU cores + 1, then adjust with the load test |
| `GUNICORN_THREADS` | Start with `4` |

Keep workers × threads well under the database's connection limit (100 by default).

Before deploying, run the deploy check with production values:
```
docker compose -f docker-compose.prod.yml run --rm backend python manage.py check --deploy
```

Run migrations after each deploy that changes models:
```
docker compose -f docker-compose.prod.yml run --rm backend python manage.py migrate
```

## Common commands (development)
| Task | Command |
|---|---|
| Start | `make dev` |
| Stop | `docker compose down` |
| View backend logs | `docker compose logs -f backend` |
| Run migrations | `docker compose exec backend python manage.py migrate` |
| Open a Django shell | `docker compose exec backend python manage.py shell` |

## Adding a Python package
1. Add the package with its version to `backend/requirements.in`
2. Install it and update the full list:
   ```
   cd backend
   source venv/bin/activate
   pip install -r requirements.in
   pip freeze > requirements.txt
   ```
3. Rebuild the containers: `make dev`