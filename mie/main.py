from contextlib import asynccontextmanager

from fastapi import FastAPI
from redis.asyncio import Redis

from mie import __version__
from mie.api.routes import router
from mie.core.config import settings
from mie.integrations.supabase_client import create_supabase_gateway


@asynccontextmanager
async def lifespan(app: FastAPI):
    supabase_gateway = await create_supabase_gateway()
    redis_client = None
    app.state.supabase_gateway = supabase_gateway
    app.state.redis = None

    try:
        if settings.redis_url:
            redis_client = Redis.from_url(settings.redis_url, decode_responses=True)
            await redis_client.ping()
            app.state.redis = redis_client
        yield
    finally:
        if redis_client is not None:
            await redis_client.aclose()
        if supabase_gateway is not None:
            await supabase_gateway.aclose()


app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description="Provider-agnostic memory, context and cost-aware orchestration prototype.",
    lifespan=lifespan,
)
app.include_router(router, prefix=settings.api_prefix)


@app.get("/health", tags=["system"])
async def health():
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": __version__,
        "supabase_configured": settings.supabase_configured,
        "redis_configured": bool(settings.redis_url),
        "deployment_mode": settings.deployment_mode,
    }
