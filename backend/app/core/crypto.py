"""At-rest encryption for API keys (Fernet) and SSRF-safe outbound URL validation."""

from __future__ import annotations

import base64
import hashlib
import ipaddress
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


def validate_outbound_url(url: str, *, allow_local_network: bool = False) -> str:
    """Validate an outbound HTTP(S) URL against SSRF risks.

    - Rejects non-HTTP(S) schemes (file://, ftp://, gopher://, etc.).
    - Always rejects link-local / cloud metadata addresses (169.254.x.x, metadata.google.internal).
    - Allows RFC1918 LAN / loopback addresses ONLY when explicitly permitted (e.g. Ollama LAN, Home Assistant, ntfy).
    """
    cleaned = url.strip().rstrip("/")
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="URL must be a valid http:// or https:// address.",
        )

    host = parsed.hostname.lower()
    if host in BLOCKED_HOSTS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Target host is not permitted.",
        )

    try:
        ip = ipaddress.ip_address(host)
        if ip.is_link_local or ip.is_multicast or ip.is_unspecified:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Target IP address is not permitted.",
            )
        if not allow_local_network and (ip.is_private or ip.is_loopback):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Private or loopback IP addresses are not permitted for this provider.",
            )
    except ValueError:
        # Hostname rather than literal IP
        if not allow_local_network and (host == "localhost" or host.endswith(".internal")):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Localhost or internal hostnames are not permitted for this provider.",
            ) from None

    return cleaned
