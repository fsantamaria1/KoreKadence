from django.db import connection
from ninja import NinjaAPI

api = NinjaAPI()

@api.get("/health")
def health(request):
    return {"status": "ok"}


@api.get("/health/db")
def health_db(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return {"status": "ok", "database": "ok"}
