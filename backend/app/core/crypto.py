"""At-rest encryption for API keys (Fernet) and SSRF-safe outbound URL validation."""

from __future__ import annotations

import base64
import hashlib
import ipaddress
import socket
from urllib.parse import urlparse

from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException, status

BLOCKED_HOSTS = {
    "metadata.google.internal",
    "metadata.goog",
    "169.254.169.254",
    "fd00:ec2::254",
}


def _derive_fernet(secret_key: str) -> Fernet:
    digest = hashlib.sha256(f"baristapp-fernet-v1:{secret_key}".encode()).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_secret(plaintext: str, secret_key: str) -> str:
    return _derive_fernet(secret_key).encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt_secret(ciphertext: str | None, secret_key: str) -> str | None:
    if not ciphertext:
        return None
    try:
        return _derive_fernet(secret_key).decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        return None


def mask_api_key(plaintext: str) -> str:
    cleaned = plaintext.strip()
    if len(cleaned) <= 8:
        return "••••"
    return f"{cleaned[:4]}••••{cleaned[-4:]}"


def _check_ip_allowed(
    ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address,
    *,
    allow_local_network: bool,
) -> None:
    # Unwrap IPv4-mapped IPv6 addresses (e.g. ::ffff:169.254.169.254)
    effective_ip: ipaddress.IPv4Address | ipaddress.IPv6Address = (
        ip_obj.ipv4_mapped
        if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped is not None
        else ip_obj
    )
    if (
        effective_ip.is_link_local
        or effective_ip.is_multicast
        or effective_ip.is_unspecified
        or effective_ip.is_reserved
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Target IP address is not permitted.",
        )
    if not allow_local_network and (not effective_ip.is_global):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Private or loopback IP addresses are not permitted for this provider.",
        )


def _try_parse_ip_literal(host: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    try:
        return ipaddress.ip_address(host)
    except ValueError:
        pass
    # Catch non-canonical IPv4 encodings (integer 2852039166, hex 0x7f000001, octal 0177.0.0.1, shorthand 169.254.43518)
    try:
        packed = socket.inet_aton(host)
        return ipaddress.IPv4Address(packed)
    except OSError:
        return None


def validate_outbound_url(
    url: str,
    *,
    allow_local_network: bool = False,
    resolve_dns: bool = True,
) -> str:
    """Validate an outbound HTTP(S) URL against SSRF risks.

    - Rejects non-HTTP(S) schemes (file://, ftp://, gopher://, etc.) and embedded credentials.
    - Strips trailing FQDN dots and rejects link-local / cloud metadata / non-canonical IP encodings.
    - Resolves hostnames via DNS and validates every resolved IP and rejects unresolved hosts.
    - Allows RFC1918 LAN / loopback addresses ONLY when explicitly permitted (e.g. Ollama LAN, Home Assistant, ntfy).
    """
    cleaned = url.strip().rstrip("/")
    try:
        parsed = urlparse(cleaned)
        port = parsed.port
    except ValueError as exc:
        raise HTTPException(400, "Invalid target URL.") from exc
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="URL must be a valid http:// or https:// address.",
        )
    if parsed.username is not None or parsed.password is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Embedded credentials in outbound URLs are not permitted.",
        )

    host = parsed.hostname.rstrip(".").lower()
    if not host or host in BLOCKED_HOSTS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Target host is not permitted.",
        )

    literal_ip = _try_parse_ip_literal(host)
    if literal_ip is not None:
        _check_ip_allowed(literal_ip, allow_local_network=allow_local_network)
    else:
        if host.endswith(".internal") or (
            not allow_local_network and (host == "localhost" or host.endswith(".localhost"))
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Localhost or internal hostnames are not permitted for this provider.",
            )
        if resolve_dns:
            try:
                infos = socket.getaddrinfo(host, port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)
            except (socket.gaierror, UnicodeError) as exc:
                raise HTTPException(400, "Cannot resolve target host.") from exc
            if not infos:
                raise HTTPException(400, "Cannot resolve target host.")
            for _family, _type, _proto, _canonname, sockaddr in infos:
                addr_str = sockaddr[0]
                resolved_ip = ipaddress.ip_address(addr_str)
                _check_ip_allowed(resolved_ip, allow_local_network=allow_local_network)

    return cleaned
