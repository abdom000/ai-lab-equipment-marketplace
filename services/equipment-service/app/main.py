from fastapi import FastAPI

from app.api.equipment import router as equipment_router
from app.api.routes import router
from app.core.config import settings
from app.db.database import Base, engine
from app.models import equipment

app = FastAPI(title=settings.service_name)
app.include_router(router)
app.include_router(equipment_router)


@app.on_event("startup")
def create_database_tables() -> None:
    Base.metadata.create_all(bind=engine)
