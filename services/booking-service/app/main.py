from fastapi import FastAPI

from app.api.bookings import admin_router
from app.api.bookings import router as bookings_router
from app.api.routes import router
from app.core.config import settings
from app.db.database import Base, engine
from app.models import booking

app = FastAPI(title=settings.service_name)
app.include_router(router)
app.include_router(bookings_router)
app.include_router(admin_router)


@app.on_event("startup")
def create_database_tables() -> None:
    Base.metadata.create_all(bind=engine)
