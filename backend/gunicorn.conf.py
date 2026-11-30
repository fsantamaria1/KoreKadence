import os

bind = "0.0.0.0:8000"
worker_class = "gthread"
workers = int(os.environ.get("GUNICORN_WORKERS", 4))
threads = int(os.environ.get("GUNICORN_THREADS", 4))

# Send logs to the container output so `docker compose logs` shows them
accesslog = "-"
errorlog = "-"