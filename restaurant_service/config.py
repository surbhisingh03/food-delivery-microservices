import os
import uuid
from typing import Optional


def _get_env(name: str, default: Optional[str] = None) -> str:
    value = os.getenv(name, default)
    if value is None or value == "":
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


class Settings:
    def __init__(self) -> None:
        self.service_name = os.getenv("SERVICE_NAME", "RESTAURANT-SERVICE")
        # Default to host.docker.internal so Consul (running in Docker)
        # can reach this service via the health-check URL.
        self.service_host = os.getenv("SERVICE_HOST", "host.docker.internal")
        self.service_port = int(_get_env("SERVICE_PORT", "8001"))

        instance_id = os.getenv("INSTANCE_ID")
        self.instance_id = instance_id if instance_id else str(uuid.uuid4())

        self.consul_host = os.getenv("CONSUL_HOST", "127.0.0.1")
        self.consul_port = int(os.getenv("CONSUL_PORT", "8500"))

    @property
    def consul_base_url(self) -> str:
        return f"http://{self.consul_host}:{self.consul_port}"

    @property
    def service_id(self) -> str:
        return f"{self.service_name}-{self.instance_id}"

