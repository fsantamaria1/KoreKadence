PROD = docker compose -f docker-compose.prod.yml --profile local-db

dev:
	docker compose up --build

prod:
	docker compose down
	$(PROD) up --build

prod-down:
	$(PROD) down

prod-migrate:
	$(PROD) run --rm backend python manage.py migrate

prod-superuser:
	$(PROD) run --rm backend python manage.py createsuperuser

prod-db-connections:
	$(PROD) exec db psql -U korekadence -c "SELECT count(*) FROM pg_stat_activity WHERE datname = 'korekadence' AND pid <> pg_backend_pid();"

prod-db-ssl:
	$(PROD) exec db psql -U korekadence -c "SELECT ssl, version FROM pg_stat_ssl JOIN pg_stat_activity USING (pid) WHERE datname = 'korekadence' AND pid <> pg_backend_pid();"

loadtest:
	docker run --rm -i --network host -v "$(CURDIR)/loadtest:/scripts" grafana/k6 run /scripts/health_db.js

test:
	docker compose run --rm backend python manage.py test

.PHONY: dev prod prod-down prod-migrate prod-superuser prod-db-connections prod-db-ssl loadtest test