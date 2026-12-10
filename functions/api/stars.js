// Cloudflare Pages Function: shared stars for WineChecker.
// Needs a KV namespace bound as STARS (Pages project > Settings > Bindings).
// Data: key "stars:<auction>" = {"<lot_id>": ["Jared", "Ann"], ...}
const ok = (obj) => new Response(JSON.stringify(obj), {
  headers: { "content-type": "application/json", "cache-control": "no-store" },
});
const clean = (s) => String(s || "").replace(/[^\p{L}\p{N} ._-]/gu, "").trim().slice(0, 20);

export async function onRequestGet({ request, env }) {
  const a = clean(new URL(request.url).searchParams.get("auction")) || "187";
  return ok((await env.STARS.get("stars:" + a, "json")) || {});
}

export async function onRequestPost({ request, env }) {
  let b;
  try { b = await request.json(); } catch { return new Response("bad json", { status: 400 }); }
  const a = clean(b.auction) || "187", lot = String(parseInt(b.lot_id, 10)), name = clean(b.name);
  if (!name || lot === "NaN") return new Response("need lot_id and name", { status: 400 });
  const key = "stars:" + a;
  const all = (await env.STARS.get(key, "json")) || {};
  const who = (all[lot] || []).filter((n) => n !== name);
  if (b.on) who.push(name);
  if (who.length) all[lot] = who; else delete all[lot];
  await env.STARS.put(key, JSON.stringify(all));
  return ok(all);
}
