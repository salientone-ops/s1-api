"""
examples/requests_example.py — S/1 API usage with the `requests` library.
Install: pip install requests
"""
import os
import requests

S1_API_KEY = os.environ.get("S1_API_KEY", "s1_live_YOUR_KEY")
BASE = "https://s1.salientone.eu"
HEADERS = {"x-api-key": S1_API_KEY, "Accept": "application/json"}


def list_countries():
    """Fetch all countries with available scorecards."""
    resp = requests.get(f"{BASE}/scorecard/api/countries", headers=HEADERS)
    resp.raise_for_status()
    data = resp.json()
    for c in data["countries"][:5]:
        print(f"  {c['iso_a3']}  {c['name']}  ({c.get('region', 'N/A')})")
    print(f"  ... {len(data['countries']) - 5} more")


def get_scorecard(iso: str):
    """Fetch a full country risk scorecard."""
    resp = requests.get(f"{BASE}/scorecard/api/country/{iso}", headers=HEADERS)
    resp.raise_for_status()
    sc = resp.json()
    print(f"  Country: {sc['country']['name']}")
    print(f"  Composite risk: {sc['composite_risk_band']} ({sc['composite_score']}/100)")
    print(f"  Governance: {sc['scores'].get('governance', {}).get('value', 'N/A')}")
    print(f"  Corruption: {sc['scores'].get('corruption', {}).get('value', 'N/A')}")
    print(f"  Sanctions designations: {sc['scores'].get('sanctions_exposure', {}).get('total', 0)}")


def screen_name(name: str, mode: str = "all"):
    """Screen a name against sanctions lists."""
    body = {"name": name, "mode": mode, "type": "person", "minScore": 0.35}
    resp = requests.post(f"{BASE}/api/screen", headers=HEADERS, json=body)
    resp.raise_for_status()
    result = resp.json()
    for m in result.get("matches", [])[:3]:
        print(f"  {m['designated_name']}  [{m['source']}]  {m['score']:.0%}")
    print(f"  Total matches: {result.get('total', 0)}")


if __name__ == "__main__":
    print("=== List countries ===")
    list_countries()
    print("\n=== Ukraine scorecard ===")
    get_scorecard("UKR")
    print("\n=== Screen 'Viktor Bout' (sanctions) ===")
    screen_name("Viktor Bout", "sanctions")
