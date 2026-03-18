from __future__ import annotations

import os


class Settings:
    def __init__(self) -> None:
        self.service_name = os.getenv("SERVICE_NAME", "ORDER-SERVICE")
        self.service_host = os.getenv("SERVICE_HOST", "127.0.0.1")
        self.service_port = int(os.getenv("SERVICE_PORT", "8003"))

        self.consul_host = os.getenv("CONSUL_HOST", "127.0.0.1")
        self.consul_port = int(os.getenv("CONSUL_PORT", "8500"))

        self.restaurant_service_name = os.getenv(
            "RESTAURANT_SERVICE_NAME", "RESTAURANT-SERVICE"
        )

        self.max_retries = int(os.getenv("MAX_RETRIES", "2"))

    @property
    def consul_base_url(self) -> str:
        return f"http://{self.consul_host}:{self.consul_port}"

