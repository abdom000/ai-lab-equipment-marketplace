from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.routes import router
from app.api.users import router as users_router
from app.core.config import settings
from app.db.database import Base, engine
from app.models import user

app = FastAPI(title=settings.service_name)
app.include_router(router)
app.include_router(auth_router)
app.include_router(users_router)


@app.on_event("startup")
def create_database_tables() -> None:
    Base.metadata.create_all(bind=engine)
