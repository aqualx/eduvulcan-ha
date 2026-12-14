"""Stable, tenant-scoped student identities."""

from __future__ import annotations

from hashlib import sha256
from urllib.parse import urlsplit, urlunsplit

from eduvulcan import Student


def student_key(student: Student) -> str:
    """Distinguish pupils whose numeric IDs belong to different tenants."""
    url = urlsplit(student.rest_url)
    userinfo, separator, host = url.netloc.rpartition("@")
    netloc = f"{userinfo}{separator}{host.lower()}"
    tenant = urlunsplit((url.scheme.lower(), netloc, url.path.rstrip("/"), url.query, ""))
    digest = sha256(tenant.encode("utf-8")).hexdigest()[:16]
    return f"{digest}_{student.pupil_id}"
