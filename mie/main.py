from fastapi import FastAPI

from mie import __version__
from mie.api.routes import router
from mie.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description="Provider-agnostic memory, context and cost-aware orchestration prototype.",
)
app.include_router(router, prefix=settings.api_prefix)


@app.get("/health", tags=["system"])
async def health():
    return {"status": "ok", "service": settings.app_name, "version": __version__}
