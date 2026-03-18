from __future__ import annotations

import random
import uuid

import httpx
from fastapi import FastAPI

from config import Settings
from consul_discovery import ServiceInstance, get_healthy_instances


settings = Settings()
app = FastAPI(title="Order Service", version="1.0")


async def _call_menu(instance: ServiceInstance) -> dict:
    url = f"http://{instance.address}:{instance.port}/menu"
    print(f'Calling instance on port {instance.port} ({instance.instance_id})')

    async with httpx.AsyncClient(timeout=3.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.json()


@app.get("/place-order")
async def place_order() -> dict:
    instances = await get_healthy_instances(
        settings=settings, service_name=settings.restaurant_service_name
    )

    if not instances:
        return {"error": "No restaurant service available"}

    # Random client-side selection, plus basic retry/failover if the call fails.
    shuffled = instances[:]
    random.shuffle(shuffled)

    attempts = min(len(shuffled), max(1, settings.max_retries + 1))
    last_error: str | None = None

    for i in range(attempts):
        candidate = random.choice(shuffled)
        try:
            restaurant_response = await _call_menu(candidate)
            order_id = str(uuid.uuid4())
            return {
                "order_id": order_id,
                "status": "PLACED",
                "selected_instance": {
                    "instance_id": restaurant_response.get("instance_id")
                    or candidate.instance_id,
                    "port": restaurant_response.get("port") or candidate.port,
                },
                "restaurant_response": restaurant_response,
            }
        except Exception as e:
            last_error = str(e)

    return {"error": "No restaurant service available", "details": last_error}

