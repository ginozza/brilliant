"""Minimal bounded HTTP client. No ambient credentials, proxies, cookies or redirects."""

import http.client
import ipaddress
import socket
import ssl
from urllib.parse import urlsplit


def request(
    url: str, body: bytes | None = None, local: bool = False, limit: int = 2_000_000
) -> tuple[bytes, str]:
    target = urlsplit(url)
    host = target.hostname
    if (
        not host
        or target.username is not None
        or target.fragment
        or "\\" in url
        or any(c.isspace() for c in url)
    ):
        raise ValueError("URL inválida. No se admiten credenciales ni fragmentos.")
    loopback = local and host in {"127.0.0.1", "::1"}
    if target.scheme != "https" and not (loopback and target.scheme == "http"):
        raise ValueError("Se requiere HTTPS salvo webhooks en bucle local.")
    port = target.port or (443 if target.scheme == "https" else 80)
    path = target.path or "/"
    if target.query:
        path += "?" + target.query
    try:
        addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        for _, _, _, _, endpoint in addresses:
            ip = ipaddress.ip_address(endpoint[0])
            if not loopback and (not ip.is_global or ip.is_multicast or ip.is_reserved):
                raise ValueError("Destino privado o reservado bloqueado.")
        conn = http.client.HTTPConnection(host, port, timeout=15)
        try:
            for _, _, _, _, endpoint in addresses:
                try:
                    conn.sock = socket.create_connection(
                        (endpoint[0], port), timeout=15
                    )
                    break
                except OSError:
                    continue
            if conn.sock is None:
                raise ConnectionError
            headers = {"User-Agent": "Brilliant/0.1", "Accept-Encoding": "identity"}
            if target.scheme == "https":
                conn.sock = ssl.create_default_context().wrap_socket(
                    conn.sock, server_hostname=host
                )
                if port == 443:
                    headers["Host"] = (
                        f"[{host}]" if ":" in host else host.encode("idna").decode()
                    )
            if body is not None:
                headers["Content-Type"] = "application/json"
            conn.request(
                "GET" if body is None else "POST", path, body=body, headers=headers
            )
            response = conn.getresponse()
            if not 200 <= response.status < 300:
                raise ValueError(
                    f"HTTP {response.status}. Usa la URL final y revisa la configuración."
                )
            if body is not None:
                return b"", str(response.status)
            data = response.read(limit + 1)
            if len(data) > limit:
                raise ValueError("La respuesta supera el límite permitido.")
            return data, response.headers.get_content_type()
        finally:
            conn.close()
    except (OSError, http.client.HTTPException, UnicodeError):
        raise ValueError(
            "No se pudo conectar. Verifica DNS, TLS y disponibilidad del servicio."
        ) from None
