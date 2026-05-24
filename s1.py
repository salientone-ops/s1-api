"""
s1.py — Minimal Python client for the [S/1] API.
Requires Python 3.8+. No external dependencies (stdlib only).

Usage:
    from s1 import S1Client

    client = S1Client(api_key="s1_live_YOUR_KEY")
    scorecard = client.get_scorecard("UKR")
    print(scorecard["country"]["name"], scorecard["composite_risk_band"])

API base: https://s1.salientone.eu
Full docs: https://s1.salientone.eu/api
Repository: https://github.com/salientone-ops/s1-api
"""

import json
import urllib.request
import urllib.error
from typing import Optional


class S1Error(Exception):
    """Raised when the S/1 API returns an error."""
    pass


class S1Client:
    """Minimal client for the S/1 open-data compliance & risk API.

    Create a free API key at: https://s1.salientone.eu/signup

    Rate limits (Free tier): 10 req/min, 100 req/day, 500 req/month.
    """

    def __init__(self, api_key: str, base_url: str = "https://s1.salientone.eu"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def _request(self, method: str, path: str, body: Optional[dict] = None) -> dict:
        url = f"{self.base_url}{path}"
        data = json.dumps(body).encode("utf-8") if body else None
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "x-api-key": self.api_key,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method=method,
        )
        try:
            with urllib.request.urlopen(req) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8")
            try:
                err = json.loads(body)
                msg = err.get("error", body)
            except json.JSONDecodeError:
                msg = body
            raise S1Error(f"HTTP {e.code}: {msg}") from e
        except urllib.error.URLError as e:
            raise S1Error(f"Connection error: {e.reason}") from e

    def get_scorecard(self, iso: str) -> dict:
        """Get a full country risk scorecard by ISO alpha-3 code.

        Args:
            iso: ISO 3166-1 alpha-3 country code (e.g. 'UKR', 'AFG', 'COL').

        Returns:
            ScorecardPayload with country info, composite score, and 11 indicators.
        """
        return self._request("GET", f"/scorecard/api/country/{iso}")

    def list_countries(self) -> list:
        """List all countries with available scorecards.

        Returns:
            List of {iso_a3, name, region, computed_at} objects.
        """
        result = self._request("GET", "/scorecard/api/countries")
        return result.get("countries", [])

    def screen(
        self,
        name: str,
        mode: str = "all",
        type: str = "all",
        registry: str = "all",
        min_score: float = 0.35,
        country: Optional[str] = None,
        dob: Optional[str] = None,
        passport: Optional[str] = None,
    ) -> dict:
        """Screen a name against sanctions lists and political exposure data.

        Args:
            name: Name to screen (min 2 characters).
            mode: 'all', 'sanctions', or 'pep' (default: 'all').
            type: 'person', 'entity', or 'all' (default: 'all').
            registry: 'all', 'ofac', 'eu', 'uk', or 'un' (default: 'all').
            min_score: Confidence threshold 0.0-1.0 (default: 0.35).
            country: ISO alpha-3 filter by nationality (optional).
            dob: Date of birth filter, e.g. '1965-10-07' (optional).
            passport: Passport or ID number filter (optional).

        Returns:
            ScreenResult with matches, scores, and metadata.
        """
        body: dict = {"name": name, "mode": mode, "type": type, "registry": registry, "minScore": min_score}
        if country:
            body["country"] = country
        if dob:
            body["dob"] = dob
        if passport:
            body["passport"] = passport
        return self._request("POST", "/api/screen", body)


# ── CLI quick-test ────────────────────────────────────────

if __name__ == "__main__":
    import os

    api_key = os.environ.get("S1_API_KEY")
    if not api_key:
        print("Usage: S1_API_KEY=s1_live_... python s1.py")
        print("Get a free key at: https://s1.salientone.eu/signup")
        exit(1)

    client = S1Client(api_key=api_key)

    # ── Example 1: List countries ──
    print("═" * 50)
    print("Available countries (first 5):")
    countries = client.list_countries()
    for c in countries[:5]:
        print(f"  {c['iso_a3']}  {c['name']}  ({c.get('region', 'N/A')})")
    print(f"  ... and {len(countries) - 5} more")

    # ── Example 2: Get a scorecard ──
    print("═" * 50)
    print("Ukraine scorecard:")
    sc = client.get_scorecard("UKR")
    print(f"  Country: {sc['country']['name']}")
    print(f"  Composite risk: {sc['composite_risk_band']} ({sc['composite_score']}/100)")
    print(f"  Governance: {sc['scores'].get('governance', {}).get('value', 'N/A')}")
    print(f"  Corruption: {sc['scores'].get('corruption', {}).get('value', 'N/A')}")

    # ── Example 3: Screen a name ──
    print("═" * 50)
    print("Screening 'Viktor Bout':")
    result = client.screen(name="Viktor Bout", mode="sanctions")
    for m in result.get("matches", [])[:3]:
        print(f"  {m['designated_name']}  {m['source']}  {m['score']:.0%}")
    print(f"  Total matches: {result.get('total', 0)}")
