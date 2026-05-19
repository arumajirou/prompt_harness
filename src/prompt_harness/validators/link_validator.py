from __future__ import annotations

from urllib.parse import urlparse


class LinkValidator:
    """URL形式だけを軽く検証する。ネットワークアクセスは行わない。"""

    def validate_url(self, url: str) -> bool:
        parsed = urlparse(url)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
