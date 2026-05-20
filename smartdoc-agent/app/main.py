from fastapi import FastAPI

from app.config import get_settings
from app.database import init_db
from app.routes import ai_routes, document_routes, email_routes, template_routes


settings = get_settings()
app = FastAPI(title=settings.app_name)


@app.on_event("startup")
def on_startup() -> None:
    settings.ensure_storage_dirs()
    init_db()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "app": settings.app_name}


app.include_router(template_routes.router)
app.include_router(document_routes.router)
app.include_router(ai_routes.router)
app.include_router(email_routes.router)
