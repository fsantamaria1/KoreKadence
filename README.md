# KoreKadence
Containerized cohort management platform

## Requirements
- Docker and Docker Compose

## Setup
1. Create the environment file:
   ```
   cp backend/.env.example backend/.env
   ```
2. Open `backend/.env` and fill in:
   - `DJANGO_SECRET_KEY`: generate one with
     ```
     python3 -c "import secrets; print(secrets.token_urlsafe(50))"
     ```
   - `DJANGO_DEBUG`: set to `True` for local development or `False` for production
   - `POSTGRES_PASSWORD`: any password for the local database

## Run the app
1. Start the containers:
   ```
   docker compose up --build
   ```
2. In a second terminal, set up the database and create an admin user:
   ```
   docker compose exec backend python manage.py migrate
   docker compose exec backend python manage.py createsuperuser
   ```
3. Check that it works:
   - http://localhost:8000/api/health returns `{"status": "ok"}`
   - http://localhost:8000/api/docs shows the API docs
   - http://localhost:8000/admin/ shows the admin login

## Common commands
| Task | Command |
|---|---|
| Stop the containers | `docker compose down` |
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
3. Rebuild the containers: `docker compose up --build`
