from fastapi import FastAPI

from config import Settings
from consul_registry import deregister_service, register_service


settings = Settings()
app = FastAPI(title="Restaurant Service", version="1.0")


@app.on_event("startup")
async def on_startup() -> None:
    await register_service(settings)
    print(
        f"[startup] Registered {settings.service_name} "
        f"(instance_id={settings.instance_id}, port={settings.service_port})"
    )


@app.on_event("shutdown")
async def on_shutdown() -> None:
    try:
        await deregister_service(settings)
        print(
            f"[shutdown] Deregistered {settings.service_name} "
            f"(instance_id={settings.instance_id}, port={settings.service_port})"
        )
    except Exception as e:
        print(f"[shutdown] Deregister failed: {e}")


@app.get("/health")
async def health() -> dict:
    return {"status": "OK"}


@app.get("/menu")
async def menu() -> dict:
    print(
        f"[request] /menu handled by instance_id={settings.instance_id} "
        f"on port={settings.service_port}"
    )
    return {
        "service": settings.service_name,
        "instance_id": settings.instance_id,
        "port": settings.service_port,
        "items": ["Pizza", "Burger", "Pasta"],
    }

