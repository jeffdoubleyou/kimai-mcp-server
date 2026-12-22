from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    kimai_base_url: str = "https://localhost"
    kimai_api_token: SecretStr | None = None
    kimai_verify_tls: bool = True
    http_timeout: float = 30.0

    read_only: bool = True

    mcp_host: str = "0.0.0.0"
    mcp_port: int = 8000
    mcp_auth_token: SecretStr | None = None
    mcp_allow_no_auth: bool = False
    # Comma separated Host header values; empty disables DNS-rebinding host checks.
    mcp_allowed_hosts: str = ""

    report_max_entries: int = 20000

    @property
    def api_root(self) -> str:
        base = self.kimai_base_url.rstrip("/")
        return base if base.endswith("/api") else base + "/api"


@lru_cache
def get_settings() -> Settings:
    return Settings()
