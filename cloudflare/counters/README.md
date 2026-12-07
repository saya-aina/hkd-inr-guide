# Cloudflare counters worker

A tiny public Worker backing the "comparisons run this month" and "₹ saved" counters
on the homepage hero. See worker.js.

What it is **not**: a precise ledger. It's a best-effort vanity counter (no atomic
increments, no bot filtering beyond an origin check) — fine for a hero stat, not for
anything that needs to be exact.

## Setup (Cloudflare dashboard)

1. **Create the KV namespace**: Workers & Pages -> KV, Create namespace, name it
   `nriremit-counters`.
2. **Create the Worker**: Workers & Pages, Create, Create Worker, name it
   `nriremit-counters`, Deploy, then Edit code and paste `worker.js`.
3. **Bind the KV namespace**: on the Worker, Settings -> Bindings -> Add binding ->
   KV namespace. Variable name must be exactly `COUNTERS`, bound to the
   `nriremit-counters` namespace you created in step 1.
4. **Get a public URL for the site to call**: either use the Worker's default
   `https://nriremit-counters.<your-subdomain>.workers.dev` URL, or add a custom
   route/domain (Settings -> Triggers -> Routes) such as `counters.nriremit.com/*` if
   you'd rather call it from your own domain.
5. **Point the frontend at it**: open `assets/counters.js` on the site and set
   `COUNTER_API` to the URL from step 4. Until that's set, the frontend silently does
   nothing (no counter sent, no counter displayed) — nothing breaks either way.
6. **Test**: `curl -X POST https://<your-worker-url>/event -H "Origin: https://nriremit.com" -H "Content-Type: application/json" -d '{"type":"comparison","saved_inr":500}'`
   then `curl https://<your-worker-url>/stats` and confirm the count went up.

## Notes

- `ALLOWED_ORIGINS` in `worker.js` only allows `https://nriremit.com` and
  `https://www.nriremit.com` to send events. Add any other host you serve the site
  from, or `/stats` reads will still work cross-origin but `/event` POSTs will be
  rejected with 403.
- The monthly comparisons counter resets naturally because its KV key includes the
  year-month (`comparisons:2026-12`); nothing to clean up.
- The cumulative "saved" total never resets. If you ever want to start it over,
  delete the `saved_total` key in the KV namespace (Workers & Pages -> KV -> your
  namespace -> find the key -> delete).
