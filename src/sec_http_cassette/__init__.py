"""HTTP cassette record and replay."""

from .core import Cassette, CassetteEntry, request_key, scrub_headers, scrub_text

__version__ = "0.1.0"
__all__ = ["Cassette", "CassetteEntry", "request_key", "scrub_headers", "scrub_text"]
