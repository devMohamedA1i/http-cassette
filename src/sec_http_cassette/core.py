"""Record-and-replay HTTP cassettes with secret scrubbing."""

from __future__ import annotations

import base64
import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

SCRUB_HEADERS = {
    "authorization",
    "proxy-authorization",
    "cookie",
    "set-cookie",
    "x-api-key",
    "x-auth-token",
    "api-key",
}
_SECRET = re.compile(
    r"(Bearer\s+[A-Za-z0-9._~+/=-]{8,}"
    r"|sk-[A-Za-z0-9_-]{8,}"
    r"|(?:AKIA|ASIA)[0-9A-Z]{16}"
    r"|gh[pousr]_[A-Za-z0-9]{20,}"
    r"|xox[baprs]-[A-Za-z0-9-]{10,})"
)


def scrub_text(text):
    return _SECRET.sub("[REDACTED]", str(text))


def scrub_headers(headers):
    out = {}
    for key, value in (headers or {}).items():
        if key.lower() in SCRUB_HEADERS:
            out[key] = "[REDACTED]"
        else:
            out[key] = scrub_text(value)
    return out


def _body_bytes(body):
    if body is None:
        return b""
    if isinstance(body, bytes):
        return body
    return str(body).encode()


def _scrub_body(body):
    raw = _body_bytes(body)
    if not raw:
        return b""
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw
    return scrub_text(decoded).encode("utf-8")


def request_key(method, url, body=b""):
    digest = hashlib.sha256(
        str(method).upper().encode() + b" " + scrub_text(url).encode() + b"\x00" + _scrub_body(body)
    )
    return digest.hexdigest()[:16]


@dataclass(frozen=True, slots=True)
class CassetteEntry:
    method: str
    url: str
    request_headers: dict
    request_body_b64: str
    status: int
    response_headers: dict
    response_body_b64: str

    def to_dict(self):
        return {
            "method": self.method,
            "url": self.url,
            "request_headers": self.request_headers,
            "request_body_b64": self.request_body_b64,
            "status": self.status,
            "response_headers": self.response_headers,
            "response_body_b64": self.response_body_b64,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            method=data.get("method", "GET"),
            url=data.get("url", ""),
            request_headers=data.get("request_headers") or {},
            request_body_b64=data.get("request_body_b64", ""),
            status=int(data.get("status", 200)),
            response_headers=data.get("response_headers") or {},
            response_body_b64=data.get("response_body_b64", ""),
        )

    @property
    def key(self):
        body = base64.b64decode(self.request_body_b64.encode()) if self.request_body_b64 else b""
        return request_key(self.method, self.url, body)


class Cassette:
    def __init__(self, entries=None):
        self.entries = list(entries or [])

    def record(
        self,
        method,
        url,
        request_headers=None,
        request_body=b"",
        status=200,
        response_headers=None,
        response_body=b"",
    ):
        clean_req = _scrub_body(request_body)
        clean_resp = _scrub_body(response_body)
        entry = CassetteEntry(
            method=str(method).upper(),
            url=scrub_text(url),
            request_headers=scrub_headers(request_headers),
            request_body_b64=base64.b64encode(clean_req).decode(),
            status=int(status),
            response_headers=scrub_headers(response_headers),
            response_body_b64=base64.b64encode(clean_resp).decode(),
        )
        self.entries.append(entry)
        return entry

    def find(self, method, url, body=b""):
        key = request_key(method, url, body)
        for entry in self.entries:
            if entry.key == key:
                return entry
        return None

    def response_for(self, method, url, body=b""):
        entry = self.find(method, url, body)
        if entry is None:
            return None
        return {
            "status": entry.status,
            "headers": dict(entry.response_headers),
            "body": base64.b64decode(entry.response_body_b64.encode())
            if entry.response_body_b64
            else b"",
        }

    def save(self, path):
        data = {"version": 1, "entries": [entry.to_dict() for entry in self.entries]}
        Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")
        return Path(path)

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls([CassetteEntry.from_dict(item) for item in data.get("entries", [])])
