from __future__ import annotations

from dataclasses import dataclass

import httpx

from config import Settings


@dataclass(frozen=True)
class ServiceInstance:
    instance_id: str
    address: str
    port: int


async def get_healthy_instances(
    settings: Settings, service_name: str
) -> list[ServiceInstance]:
    url = f"{settings.consul_base_url}/v1/health/service/{service_name}"
    params = {"passing": "true"}

    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()

    instances: list[ServiceInstance] = []
    for entry in data:
        service = entry.get("Service", {}) or {}
        node = entry.get("Node", {}) or {}

        instance_id = service.get("ID") or ""
        address = service.get("Address") or node.get("Address") or "127.0.0.1"
        # Consul health checks run in Docker, so providers may register with
        # host.docker.internal. When the client runs on the host machine, that
        # name may not resolve; normalize it for this local demo.
        if address == "host.docker.internal":
            address = "127.0.0.1"
        port = int(service.get("Port") or 0)

        if instance_id and port:
            instances.append(
                ServiceInstance(instance_id=instance_id, address=address, port=port)
            )

    return instances

