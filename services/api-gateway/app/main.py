from fastapi import FastAPI

from app.api.proxy import router as proxy_router
from app.api.routes import router
from app.core.config import settings

app = FastAPI(title=settings.service_name)
app.include_router(router)
app.include_router(proxy_router)
