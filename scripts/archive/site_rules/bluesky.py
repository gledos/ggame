"""Bluesky。"""

from __future__ import annotations

from site_rules.base import Site

SITES = [Site("Bluesky", ("bsky.app",), channel=False, profile="https://bsky.app/profile/{}", handle=r"(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}")]
