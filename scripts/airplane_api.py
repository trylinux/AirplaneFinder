"""Tiny Python client for the Aircraft Finder REST API.

Used by the other scripts in this directory; also fine to ``import`` from
your own one-off tools. Everything is just thin wrappers around the public
``/api/v1/*`` endpoints — no Flask app imports, no DB access — so scripts
work against a remote deployment as well as localhost.

Usage
-----

    from airplane_api import AirplaneClient

    client = AirplaneClient()                          # uses env vars
    print(client.stats())

    for aircraft in client.iter_aircraft():            # auto-paginated
        print(aircraft["full_designation"])

    # Auth needed for write operations:
    client = AirplaneClient(api_key="amt_...")
    report = client.bulk_import_aircraft(
        data=open("scripts/sample_aircraft.csv").read(),
        fmt="csv",
        dry_run=True,
    )

Environment variables (used as defaults)
----------------------------------------
    AIRPLANE_BASE_URL    Base URL of the API. Default: http://127.0.0.1:5000
    (or AIRPLANE_HOST)   The scheme is optional — "airplane.museum" becomes
                         "https://airplane.museum", and a localhost value
                         becomes http://. See normalize_base_url.
    AIRPLANE_API_KEY     Bearer API key for write/admin operations.
    (or AIRPLANE_KEY)

Both spellings work, because the shell scripts alongside this module use
AIRPLANE_HOST / AIRPLANE_KEY while the Python ones use the longer names.
Exporting either pair is enough.
"""

from __future__ import annotations

import os
import time
from typing import Iterator, Optional

import requests


class ApiError(RuntimeError):
    """Raised on any non-2xx response from the API. ``status`` carries the
    HTTP status code and ``payload`` the parsed JSON body (or the raw text
    if the body wasn't valid JSON)."""

    def __init__(self, status: int, payload, url: str):
        self.status = status
        self.payload = payload
        self.url = url
        msg = payload.get("error") if isinstance(payload, dict) else str(payload)
        super().__init__(f"{status} from {url}: {msg}")


class AirplaneClient:
    """Thin requests wrapper. One instance is fine to share across many
    calls — it reuses the underlying urllib3 connection pool."""

    DEFAULT_BASE_URL = "http://127.0.0.1:5000"

    # Hosts that get http:// when the scheme is omitted. Everything else is
    # assumed to be a real deployment and gets https://.
    _LOCAL_HOSTS = ("localhost", "127.0.0.1", "0.0.0.0", "::1", "host.docker.internal")

    @classmethod
    def normalize_base_url(cls, raw: str) -> str:
        """Add a scheme if the caller left it off, and drop any trailing '/'.

        ``AIRPLANE_BASE_URL=airplane.museum`` is the natural thing to type,
        but requests rejects a schemeless URL with a MissingSchema error
        from deep inside prepare_url — a confusing traceback for what is
        really a one-token typo. Fill it in instead: https:// for a real
        host, http:// for localhost (which rarely has a certificate).
        """
        url = (raw or "").strip().rstrip("/")
        if not url:
            return cls.DEFAULT_BASE_URL
        if "://" in url:
            return url
        host = url.split("/", 1)[0].split(":", 1)[0].lower()
        scheme = "http" if host in cls._LOCAL_HOSTS else "https"
        return f"{scheme}://{url}"

    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: float = 30.0,
        max_retries: int = 6,
    ):
        # Accept either naming. The shell scripts in this directory use
        # AIRPLANE_HOST / AIRPLANE_KEY; the Python ones grew up with
        # AIRPLANE_BASE_URL / AIRPLANE_API_KEY. Having two conventions
        # meant exporting one pair and then being told the key was missing
        # by a script that read the other. Read both, preferring the
        # Python-native names.
        self.base_url = self.normalize_base_url(
            base_url
            or os.environ.get("AIRPLANE_BASE_URL")
            or os.environ.get("AIRPLANE_HOST")
            or self.DEFAULT_BASE_URL
        )
        self.api_key = (api_key
                        or os.environ.get("AIRPLANE_API_KEY")
                        or os.environ.get("AIRPLANE_KEY"))
        self.timeout = timeout
        # The live API rate-limits (120 requests/minute). A 429 means the
        # request was not processed, so retrying it is safe for writes too.
        self.max_retries = max_retries
        self._sleep = time.sleep
        self._session = requests.Session()
        if self.api_key:
            self._session.headers["Authorization"] = f"Bearer {self.api_key}"

    # ── Low-level helpers ──────────────────────────────────────────

    def _request(self, method: str, path: str, **kwargs):
        url = f"{self.base_url}{path}"
        # Long timeouts are usually a deployment smell, not a feature — we
        # surface them rather than hang. Override per-call if you really
        # need to (e.g. on a 5000-row bulk import over a slow link).
        kwargs.setdefault("timeout", self.timeout)
        for attempt in range(self.max_retries + 1):
            resp = self._session.request(method, url, **kwargs)
            if resp.status_code != 429 or attempt == self.max_retries:
                break
            self._sleep(self._retry_delay(resp, attempt))
        if not resp.ok:
            try:
                payload = resp.json()
            except ValueError:
                payload = resp.text
            raise ApiError(resp.status_code, payload, url)
        if resp.status_code == 204 or not resp.content:
            return None
        return resp.json()

    @staticmethod
    def _retry_delay(resp, attempt: int) -> float:
        """Seconds to wait after a 429: Retry-After if given, else backoff."""
        ra = (getattr(resp, "headers", None) or {}).get("Retry-After")
        try:
            if ra is not None:
                return min(max(float(ra), 1.0), 120.0)
        except (TypeError, ValueError):
            pass
        return float(min(5 * 2 ** attempt, 60))

    def get(self, path, **params):
        return self._request("GET", path, params=params)

    def post(self, path, json=None, **kwargs):
        return self._request("POST", path, json=json, **kwargs)

    def put(self, path, json=None, **kwargs):
        return self._request("PUT", path, json=json, **kwargs)

    def patch(self, path, json=None, **kwargs):
        """Partial update. Prefer this over put() when correcting one field:
        PUT semantics invite sending a whole object back, and a round-trip
        through a script is a good way to overwrite a field you didn't mean
        to touch."""
        return self._request("PATCH", path, json=json, **kwargs)

    def delete(self, path, **kwargs):
        return self._request("DELETE", path, **kwargs)

    # ── Read endpoints (no auth needed) ────────────────────────────

    def stats(self):
        """Dashboard counts: aircraft / museums / exhibits / countries."""
        return self.get("/api/v1/stats")

    def search_aircraft(self, q="", page=1, per_page=20, sort_by=None, sort_dir="asc"):
        params = {"q": q, "page": page, "per_page": per_page}
        if sort_by:
            params["sort_by"] = sort_by
            params["sort_dir"] = sort_dir
        return self.get("/api/v1/aircraft/search", **params)

    def iter_aircraft(self, q="", per_page=100, **sort):
        """Yield every aircraft page-by-page. ``per_page`` capped at 100
        server-side. Useful for full exports."""
        return self._iter_paginated("/api/v1/aircraft/search",
                                    q=q, per_page=per_page, **sort)

    def get_aircraft(self, aircraft_id: int):
        """Aircraft + the museums where it's on display (each carrying link_id)."""
        return self.get(f"/api/v1/aircraft/{aircraft_id}")

    def search_museums(self, q="", region="", page=1, per_page=20,
                       sort_by=None, sort_dir="asc"):
        params = {"q": q, "region": region, "page": page, "per_page": per_page}
        if sort_by:
            params["sort_by"] = sort_by
            params["sort_dir"] = sort_dir
        return self.get("/api/v1/museums/search", **params)

    def iter_museums(self, q="", region="", per_page=100, **sort):
        return self._iter_paginated("/api/v1/museums/search",
                                    q=q, region=region, per_page=per_page, **sort)

    def get_museum(self, museum_id: int):
        return self.get(f"/api/v1/museums/{museum_id}")

    def find_nearest(self, aircraft: str, location: str, museum: str = "",
                     limit: int = 5):
        params = {"aircraft": aircraft, "location": location, "limit": limit}
        if museum:
            params["museum"] = museum
        return self.get("/api/v1/nearest", **params)

    # ── Bulk import (write — needs Bearer key) ─────────────────────

    def bulk_import_aircraft(self, *, data: str, fmt: str = "auto",
                             dry_run: bool = False):
        """POST raw CSV/JSON text to the aircraft bulk-import endpoint.

        ``fmt`` is "csv", "json", or "auto" (the server detects from the
        first character). Returns the per-row report dict."""
        return self.post("/api/v1/aircraft/bulk_import",
                         json={"format": fmt, "data": data, "dry_run": dry_run})

    def bulk_import_museums(self, *, data: str, fmt: str = "auto",
                            dry_run: bool = False):
        return self.post("/api/v1/museums/bulk_import",
                         json={"format": fmt, "data": data, "dry_run": dry_run})

    # ── Internal pagination iterator ───────────────────────────────

    def _iter_paginated(self, path: str, **base_params) -> Iterator[dict]:
        """Walk every page of a /search endpoint and yield items. Stops
        when the server reports no more pages, so an exhaustive loop
        terminates cleanly even if the dataset is empty."""
        page = 1
        while True:
            data = self.get(path, page=page, **base_params)
            for item in data.get("results", []):
                yield item
            total_pages = data.get("pages") or 1
            if page >= total_pages:
                break
            page += 1
