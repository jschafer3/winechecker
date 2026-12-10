// Cloudflare Worker for WineChecker: serves site/ as static assets and /api/stars for shared stars.
// KV binding STARS: key "stars:<auction>" = {"<lot_id>": ["Jared", "Ann"], ...}
const json = (obj, status = 200) => new Response(JSON.stringify(obj), {
  status, headers: { "content-type": "application/json", "cache-control": "no-store" },
});
const clean = (s) => String(s || "").replace(/[^\p{L}\p{N} ._-]/gu, "").trim().slice(0, 20);

async function stars(request, env) {
  if (!env.STARS) return json({ error: "STARS KV binding missing" }, 500);
  if (request.method === "GET") {
    const a = clean(new URL(request.url).searchParams.get("auction")) || "187";
    return json((await env.STARS.get("stars:" + a, "json")) || {});
  }
  if (request.method !== "POST") return json({ error: "method" }, 405);
  let b;
  try { b = await request.json(); } catch { return json({ error: "bad json" }, 400); }
  const a = clean(b.auction) || "187", lot = String(parseInt(b.lot_id, 10)), name = clean(b.name);
  if (!name || lot === "NaN") return json({ error: "need lot_id and name" }, 400);
  const key = "stars:" + a;
  const all = (await env.STARS.get(key, "json")) || {};
  const who = (all[lot] || []).filter((n) => n !== name);
  if (b.on) who.push(name);
  if (who.length) all[lot] = who; else delete all[lot];
  await env.STARS.put(key, JSON.stringify(all));
  return json(all);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/stars") return stars(request, env);
    return env.ASSETS.fetch(request);
  },
};
