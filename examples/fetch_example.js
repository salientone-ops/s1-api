/**
 * examples/fetch_example.js — S/1 API usage with Node.js (fetch, no deps).
 * Usage: S1_API_KEY=s1_live_... node examples/fetch_example.js
 */

const S1_API_KEY = process.env.S1_API_KEY || "s1_live_YOUR_KEY";
const BASE = "https://s1.salientone.eu";
const HEADERS = { "x-api-key": S1_API_KEY, "Accept": "application/json" };

async function listCountries() {
  const resp = await fetch(`${BASE}/scorecard/api/countries`, { headers: HEADERS });
  const data = await resp.json();
  data.countries.slice(0, 5).forEach(c => {
    console.log(`  ${c.iso_a3}  ${c.name}  (${c.region ?? "N/A"})`);
  });
  console.log(`  ... ${data.countries.length - 5} more`);
}

async function getScorecard(iso) {
  const resp = await fetch(`${BASE}/scorecard/api/country/${iso}`, { headers: HEADERS });
  const sc = await resp.json();
  console.log(`  Country: ${sc.country.name}`);
  console.log(`  Composite risk: ${sc.composite_risk_band} (${sc.composite_score}/100)`);
  console.log(`  Governance: ${sc.scores?.governance?.value ?? "N/A"}`);
  console.log(`  Corruption: ${sc.scores?.corruption?.value ?? "N/A"}`);
}

async function screenName(name, mode = "all") {
  const body = { name, mode, type: "person", minScore: 0.35 };
  const resp = await fetch(`${BASE}/api/screen`, {
    method: "POST",
    headers: { ...HEADERS, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const result = await resp.json();
  (result.matches ?? []).slice(0, 3).forEach(m => {
    console.log(`  ${m.designated_name}  [${m.source}]  ${Math.round(m.score * 100)}%`);
  });
  console.log(`  Total matches: ${result.total ?? 0}`);
}

(async () => {
  console.log("=== List countries ===");
  await listCountries();
  console.log("\n=== Ukraine scorecard ===");
  await getScorecard("UKR");
  console.log("\n=== Screen 'Viktor Bout' ===");
  await screenName("Viktor Bout", "sanctions");
})();
