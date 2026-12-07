// Cloudflare Worker: public "comparisons run" and "INR saved" counters for the homepage hero.
// Bindings (set in the Worker's Settings -> Bindings):
//   COUNTERS   KV namespace, used to store two keys:
//                comparisons:<YYYY-MM>  integer, resets naturally each month (new key each month)
//                saved_total            integer, cumulative INR saved estimate, never resets
//
// Allowed origins: the site calling this Worker. Add any other host you serve the site from.
const ALLOWED_ORIGINS = new Set([
  "https://nriremit.com",
  "https://www.nriremit.com",
]);

// A single comparison's "saved" estimate is bounded so one bad input (or a bot sending garbage)
// can't blow out the cumulative total. 500,000 INR is already a generous ceiling for a single
// HK$ transfer's saving over a bank board rate.
const MAX_SAVED_PER_EVENT = 500000;

function corsHeaders(origin) {
  const allow = ALLOWED_ORIGINS.has(origin) ? origin : "";
  return {
    "Access-Control-Allow-Origin": allow,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Vary": "Origin",
  };
}

function monthKey(d) {
  return d.getUTCFullYear() + "-" + String(d.getUTCMonth() + 1).padStart(2, "0");
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";
    const headers = corsHeaders(origin);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers });
    }

    if (url.pathname === "/stats" && request.method === "GET") {
      const key = "comparisons:" + monthKey(new Date());
      const [comparisons, savedTotal] = await Promise.all([
        env.COUNTERS.get(key),
        env.COUNTERS.get("saved_total"),
      ]);
      return new Response(
        JSON.stringify({
          comparisons_this_month: parseInt(comparisons, 10) || 0,
          inr_saved_total: parseInt(savedTotal, 10) || 0,
        }),
        {
          status: 200,
          headers: {
            ...headers,
            "Content-Type": "application/json",
            // Short public cache: this is a vanity counter, not a ledger, so a minute of staleness is fine
            // and keeps KV read volume low under real traffic.
            "Cache-Control": "public, max-age=60",
          },
        }
      );
    }

    if (url.pathname === "/event" && request.method === "POST") {
      // Only accept events from the site itself, not arbitrary callers.
      if (!ALLOWED_ORIGINS.has(origin)) {
        return new Response("Forbidden", { status: 403, headers });
      }
      let body;
      try {
        body = await request.json();
      } catch {
        return new Response("Bad request", { status: 400, headers });
      }
      if (body.type !== "comparison") {
        return new Response("Bad request", { status: 400, headers });
      }
      const saved = Math.max(0, Math.min(MAX_SAVED_PER_EVENT, Number(body.saved_inr) || 0));
      const key = "comparisons:" + monthKey(new Date());

      // Best-effort read-modify-write. KV has no atomic increment; under concurrent writes a
      // count can occasionally be undercounted by a few. That's an acceptable trade-off for a
      // homepage vanity counter and avoids needing Durable Objects for this.
      const [countRaw, savedRaw] = await Promise.all([
        env.COUNTERS.get(key),
        env.COUNTERS.get("saved_total"),
      ]);
      const nextCount = (parseInt(countRaw, 10) || 0) + 1;
      const nextSaved = (parseInt(savedRaw, 10) || 0) + saved;
      await Promise.all([
        env.COUNTERS.put(key, String(nextCount)),
        env.COUNTERS.put("saved_total", String(nextSaved)),
      ]);
      return new Response(null, { status: 204, headers });
    }

    return new Response("Not found", { status: 404, headers });
  },
};
