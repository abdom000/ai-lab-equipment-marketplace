from fastapi import FastAPI

from app.api.notifications import router as notifications_router
from app.api.routes import router
from app.core.config import settings
from app.db.database import Base, engine
from app.models import notification

app = FastAPI(title=settings.service_name)
app.include_router(router)
app.include_router(notifications_router)


@app.on_event("startup")
def create_database_tables() -> None:
    Base.metadata.create_all(bind=engine)
