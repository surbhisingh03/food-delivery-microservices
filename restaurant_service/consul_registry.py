from __future__ import annotations

import httpx

from config import Settings


async def register_service(settings: Settings) -> None:
    url = f"{settings.consul_base_url}/v1/agent/service/register"

    payload = {
        "Name": settings.service_name,
        "ID": settings.service_id,
        "Address": settings.service_host,
        "Port": settings.service_port,
        "Check": {
            "HTTP": f"http://{settings.service_host}:{settings.service_port}/health",
            "Interval": "10s",
            "Timeout": "1s",
            "DeregisterCriticalServiceAfter": "1m",
        },
    }

    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.put(url, json=payload)
        resp.raise_for_status()


async def deregister_service(settings: Settings) -> None:
    url = f"{settings.consul_base_url}/v1/agent/service/deregister/{settings.service_id}"
    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.put(url)
        resp.raise_for_status()

