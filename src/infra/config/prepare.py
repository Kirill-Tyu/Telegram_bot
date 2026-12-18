from typing import Any, MutableMapping
from urllib.parse import urlparse


def _extract_host(url: Any) -> str | None:
    if not isinstance(url, str) or not url:
        return None
    return urlparse(url).hostname


def _prepare_public_hosts(config: MutableMapping[str, Any]) -> None:
    server_config = config.setdefault("server", {})
    public_hosts = server_config.get("public_hosts")

    # Обратная совместимость для внешних конфигов, где `server.public_hosts`
    # еще не добавлен или по-прежнему передается одной строкой
    if isinstance(public_hosts, str):
        public_hosts = [public_hosts]

    if not public_hosts:
        session_config = config.get("domain", {}).get("user", {}).get("session", {})
        public_hosts = [
            _extract_host(server_config.get("user_api", {}).get("url")),
            _extract_host(server_config.get("admin_api", {}).get("url")),
            _extract_host(server_config.get("user_websocket", {}).get("url")),
            session_config.get("user_cookie", {}).get("domain"),
            session_config.get("admin_cookie", {}).get("domain"),
        ]

    normalized_hosts = []
    for host in public_hosts:
        if not isinstance(host, str):
            continue
        stripped_host = host.strip().lower()
        if stripped_host and stripped_host not in normalized_hosts:
            normalized_hosts.append(stripped_host)

    server_config["public_hosts"] = normalized_hosts


def prepare(config: MutableMapping[str, Any]) -> MutableMapping[str, Any]:
    _prepare_public_hosts(config)
    static_urls = dict()
    if config.get("static"):
        for key, value in config["static"]["paths"].items():
            if key == "base":
                continue
            if value.startswith("/"):
                value = value.replace("/", "", 1)
            elif value.startswith("./"):
                value = value.replace("./", "", 1)
            static_urls[key] = config["static"]["base_url"] + "/" + value
        config["static"]["urls"] = static_urls

    return config
