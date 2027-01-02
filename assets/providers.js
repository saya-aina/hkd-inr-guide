/* Shared provider model: used by the home page widget and the remittance page. */
const PROVIDERS = [
  // ===== Fintechs — verified from provider sites on 2026-10-31 (HKD 10,000 → INR) =====
  { id: "wise", payout: { upi: { rate: 11.9288, fee_hkd: 60.62, fee_included: true, checked: "2027-01-01", note: "Fee comes out of the HK$10,000. Wise quoted the same for a bank transfer when checked." } }, card_price: { bank_debit: { rate: 11.9288, fee_hkd: 476.50, fee_included: true, checked: "2027-01-01" }, bank_credit: { rate: 11.9288, fee_hkd: 488.27, fee_included: true, checked: "2027-01-01" } }, card_note: "Bank transfer or FPS price. Paying by debit card costs far more.", fps: true, upi: true, upi_limit_inr: 200000, hk_license: { entity: "Wise Payments Hong Kong Limited", licence_no: "25-03-03263", regulator: "C&ED MSO" }, name: "Wise", host: "wise.com", avatar: "W", fee_flat_hkd: 60.63, aff: true, fee_curve: [[1000, 13.18], [10000, 60.63], [50000, 271.51]], fee_note: "Fee scales with the amount (about 1.3% at HK$1,000, 0.6% at 10,000, 0.5% at 50,000). Mid-market rate. Bank transfer or FPS; paying by debit card costs far more (about 4.8% at HK$10,000).", fx_margin_pct: 0.00, delivery_minutes: 1, delivery_label: "Seconds", max_single_transfer_hkd: 1000000, high_value_friendly: true, iam_smart: false, nre: true, firc: true, weekend_processing: true, instant_imps: true, affiliate_url: "https://wise.prf.hn/click/camref:1100l6zoeY", last_verified: "2026-11-18" },
  { id: "wu", payout: { upi: { rate: 11.8740, fee_hkd: 5, checked: "2027-01-01" }, cash: { rate: 11.7965, fee_hkd: 5, checked: "2027-01-01" } }, card_price: { bank_debit: { rate: 11.7986, fee_hkd: 280, checked: "2027-01-01" }, bank_credit: { rate: 11.7986, fee_hkd: 280, checked: "2027-01-01" }, upi_debit: { rate: 11.7905, fee_hkd: 280, checked: "2027-01-01" }, upi_credit: { rate: 11.7905, fee_hkd: 280, checked: "2027-01-01" }, cash_debit: { rate: 11.4532, fee_hkd: 280, checked: "2027-01-01" }, cash_credit: { rate: 11.4532, fee_hkd: 280, checked: "2027-01-01" } }, card_note: "The fee is charged on top. Western Union may show a different offer, so confirm the price before you send.", upi: true, upi_limit_inr: 200000, fee_additive: true, hk_license: { entity: "Western Union Online Limited", licence_no: null, regulator: "C&ED MSO" }, name: "Western Union", host: "westernunion.com", avatar: "W", fee_flat_hkd: 5, fx_margin_pct: 0.10, fee_note: "Hand-checked on 31 Dec 2026 at HK$10,000 on Western Union's own Hong Kong converter page: fee HK$0, 11.9311 INR per HKD (119,311 INR). The page does not say whether that price is open to existing customers, and the 7 Nov quote was a new-customer offer, so we rank on the live feed figure (fee about HK$5, a little lower rate), which is the more cautious of the two. Western Union charges its fee on top of the amount sent (the full amount is converted; the fee is an extra charge to the sender, confirmed against Western Union's own stated fee model, 8 Dec 2026) — not deducted from the amount before conversion.", delivery_minutes: 1, delivery_label: "Real-time", max_single_transfer_hkd: 15000, high_value_friendly: false, iam_smart: false, nre: true, firc: true, weekend_processing: true, instant_imps: true, affiliate_url: "https://www.westernunion.com/", last_verified: "2026-12-31" },
  { id: "panda", payout: { upi: { note: "Panda Remit lists bank account and UPI. Its public price is for new users and is not split by method." } }, card_note: "New-customer price. Returning customers pay more.", fps: true, upi: true, fee_additive: true, hk_license: { entity: "Wo Transfer (HK) Limited", licence_no: "20-01-02962", regulator: "C&ED MSO" }, name: "Panda Remit", host: "pandaremit.com", avatar: "P", aff: true, cta_note: "New customers only", fee_flat_hkd: 100, fx_margin_pct: 0.42, fee_note: "New-customer promo, hand-checked on 31 Dec 2026 at HK$10,000 on Panda Remit's own Hong Kong page: fee HK$0 (HK$100 struck through), 11.9157 INR per HKD (119,157 INR), shown only to new users. Existing customers pay the standard price, which appears to be about HK$100 fee. Treated as additive (fee charged on top, full amount converted), matching the \"Transfer fee\" shown as a separate line rather than folded into the sent amount — the same pattern confirmed for WireBarley, OFX, Western Union and MoneyGram. We haven't been able to confirm this with a non-zero fee, since Panda's own quote page only shows pricing at the promotional HK$0 rate, and a waived fee looks identical under either formula.", delivery_minutes: 120, delivery_label: "2 Hrs", max_single_transfer_hkd: 100000, high_value_friendly: false, iam_smart: false, nre: true, firc: false, weekend_processing: true, instant_imps: true, affiliate_url: "https://pandaremit.sjv.io/yZ1YQB?subId1=hk", last_verified: "2026-12-31" },
  { id: "ofx", card_note: "The fee is charged on top, and there is none from HK$50,000.", fps: true, fee_additive: true, hk_license: { entity: "OzForex (HK) Limited", licence_no: "12-08-00582", regulator: "C&ED MSO" }, name: "OFX", host: "ofx.com", avatar: "O", fee_flat_hkd: 60, fee_steps: [[0, 60], [50000, 0]], margin_curve: [[1000, 4.31], [10000, 3.65], [50000, 3.16]], fee_note: "HK$60 fee below HK$50,000, none above, charged on top of the amount sent — OFX converts the full declared amount and bills the fee separately (confirmed directly against OFX's own quote page, 8 Dec 2026). The rate is 3–4% below mid-market, much worse than the fintechs.", fx_margin_pct: 3.65, delivery_minutes: 1440, delivery_label: "1–2 Days", max_single_transfer_hkd: 1000000, high_value_friendly: true, iam_smart: false, nre: true, firc: false, weekend_processing: false, instant_imps: false, affiliate_url: "https://www.ofx.com/", last_verified: "2026-11-18" },
  { id: "mg", payout: { upi: false, cash: {} }, card_note: "Estimate: the margin from our last hand check, applied to today’s mid-market rate.", upi: true, fee_additive: true, manual_quote: true, name: "MoneyGram", host: "moneygram.com", avatar: "M", fee_flat_hkd: 8, fx_margin_pct: 1.18, fee_note: "Checked by hand on 1 Jan 2027 on MoneyGram's own Hong Kong page: HK$10,000 gave 117,976.00 INR (1 HKD = 11.7976) with an HK$8 fee charged on top, about 1.2% below mid-market. The comparison applies that margin to today\u2019s mid-market rate, so the figure shown moves and can differ from the checked amount. The same rate was quoted at HK$100, so we apply it at every amount. The page advertises no fee on a first send; we count the HK$8 standard fee.", delivery_minutes: 1440, delivery_label: "1 Day", max_single_transfer_hkd: 1500000, high_value_friendly: true, iam_smart: false, nre: true, firc: true, weekend_processing: true, instant_imps: true, affiliate_url: "https://www.moneygram.com/", last_verified: "2027-01-01" },
  { id: "wirebarley", card_note: "Estimate: the margin from our last hand check, applied to today’s mid-market rate. NRE and FIRC support not confirmed.", fee_additive: true, manual_quote: true, name: "WireBarley", host: "wirebarley.com", avatar: "W", fee_flat_hkd: 20, margin_curve: [[1000, 1.25], [5000, 0.94], [10000, 0.91], [25000, 0.90], [35000, 0.90]], fee_note: "Flat HK$20 fee, bank transfer (deposit) to an Indian bank account. Checked by hand on 2 Jan 2027 on WireBarley's own Hong Kong page (mid-market 11.9288): HK$1,000 gave 11,779.84 INR (11.7798 per HKD, about 1.2% below mid-market) and HK$25,000 gave 295,540.02 INR (11.8216, about 0.9%); HK$35,000 quoted the same rate as HK$25,000. The comparison applies that margin to today\u2019s mid-market rate, so the figure shown moves and can differ from the checked amount. The HK$10,000 point is from 1 Jan and the HK$5,000 point from 19 Dec. The fee is charged on top of the amount sent. New customers see a welcome coupon (HK$28 off) that is not included here. Limit HK$35,000 per transfer, shown on its own quote page on 2 Jan 2027. NRE and FIRC support not confirmed.", fx_margin_pct: 0.91, delivery_minutes: 1440, delivery_label: "1–2 Days", max_single_transfer_hkd: 35000, high_value_friendly: false, iam_smart: false, nre: false, firc: false, weekend_processing: false, instant_imps: false, affiliate_url: "https://www.wirebarley.com/en/hk/send-money/india", last_verified: "2027-01-02" },
  { id: "singx", payout: { upi: { note: "SingX lists UPI (up to \u20b91,00,000) on its Singapore page. Not confirmed for transfers from Hong Kong." } }, card_note: "Checked by hand, not a live quote. NRE and FIRC support not confirmed.", manual_quote: true, rate_dated: "2027-01-02", fps: true, upi: true, upi_limit_inr: 100000, hk_license: { entity: "SingX (HK) Co Limited", licence_no: "16-09-01908", regulator: "C&ED MSO" }, name: "SingX", host: "singx.co", avatar: "S", fee_flat_hkd: 0, fx_margin_pct: 0.21, fee_note: "Checked by hand on 2 Jan 2027 on SingX's own Hong Kong page (mid-market 11.9288): HK$1,000, 10,000, 25,000, 50,000 and 100,000 each quoted 11.9041 INR per HKD with a HK$0 fee, about 0.2% below mid-market. The same rate at every amount points to a standard price rather than a first-transfer offer, though SingX does not say so. We have no rate feed, so the figure shown applies that margin to today\u2019s mid-market rate, and SingX is listed but not ranked. SingX (HK) Co Limited appears on the Customs and Excise Money Service Operator register (checked 31 Dec 2026). The licence number, 16-09-01908, is the one SingX states on its own site. SingX lists funding by bank transfer, FPS or card, and no limit on personal (C2C) bank payouts; our 2 Jan quotes ran to HK$100,000 with no cap warning. UPI payouts are capped at INR 100,000. Transfers sent before 5 pm Singapore time are processed the same day, later ones the next day; we show the slower figure. The per-transfer cap field holds a large placeholder because SingX states no limit on personal bank payouts. NRE and FIRC support are unconfirmed. Check the quote on SingX before you send.", delivery_minutes: 1440, delivery_label: "1–2 Days", max_single_transfer_hkd: 10000000, high_value_friendly: false, iam_smart: false, nre: false, firc: false, weekend_processing: false, instant_imps: false, affiliate_url: "https://singx.co/hk/", last_verified: "2027-01-02" },
  // ===== Indian bank NRI remittance services — INDICATIVE (needs manual verification) =====
  { id: "currencyfair", card_note: "Live rate and fee from CurrencyFair's own feed. It serves Hong Kong to India.", rate_dated: "2026-11-18", name: "CurrencyFair", host: "currencyfair.com", avatar: "C", fee_flat_hkd: 10, fx_margin_pct: 0.74, fee_note: "Indicative only. Rate and a fee of about HK$10 come from the provider's converter page (18 Nov 2026). CurrencyFair serves the Hong Kong to India corridor, confirmed 2 Jan 2027.", fee_note_live: "Rate and fee come from CurrencyFair's own public quote feed, so they update hourly like the other live providers. CurrencyFair serves the Hong Kong to India corridor, confirmed 2 Jan 2027. We have not taken a hand quote from it.", delivery_minutes: 1440, delivery_label: "1–2 Days", max_single_transfer_hkd: 1000000, high_value_friendly: true, iam_smart: false, nre: false, firc: false, weekend_processing: false, instant_imps: false, affiliate_url: "https://www.currencyfair.com/", last_verified: "2027-01-02" },
  { id: "axisremit", card_note: "Bank board rate, not a quote; account holders may get better. The fee shown is for Prime and Easy accounts.", rate_dated: "2027-01-01", group: "bank", name: "Axis Remit", host: "axisbank.com", avatar: "A", fee_note: "Indicative: Axis Bank's published TT buying rate for HKD, 11.59 INR (published 1 Jan 2027, 12:10 IST, checked by hand), about 3% below mid-market. It is a board rate, not a quote; account holders may get better. The HK$8 fee is Axis Bank's Rs.100 inward-remittance commission for Prime/Easy accounts (Schedule of Charges, checked 27 Dec 2026); it may be lower or nil for other tiers. Check with your bank.", fee_flat_hkd: 8, fx_margin_pct: 2.95, delivery_minutes: 1440, delivery_label: "1 Day", max_single_transfer_hkd: 2500000, high_value_friendly: true, iam_smart: false, nre: true, firc: true, weekend_processing: false, instant_imps: false, affiliate_url: null, last_verified: null },
  { id: "hdfc", card_note: "Bank board rate, not a quote; account holders may get better. Other banks in the chain may deduct charges.", rate_dated: "2026-11-18", group: "bank", name: "HDFC RemitNow", host: "hdfcbank.com", avatar: "H", fee_note: "Rate is indicative, based on HDFC Bank's published TT buying rate for inward remittance (11.54 INR per HKD, sheet dated 18 Nov 2026, 09:21 IST), about 3.2% below mid-market; it is a board rate, not a quote, and account holders may get better. The HK$0 fee is sourced: HDFC Bank's own Fees and Charges page for fund transfer (checked 27 Dec 2026) states \"Remittance Inward: No Charge\". Correspondent/intermediary banks may still deduct their own charges before the funds reach HDFC. Check with your bank.", fee_flat_hkd: 0, fx_margin_pct: 3.2, delivery_minutes: 1440, delivery_label: "1 Day", max_single_transfer_hkd: 2500000, high_value_friendly: true, iam_smart: false, nre: true, firc: true, weekend_processing: false, instant_imps: false, affiliate_url: null, last_verified: null },
  { id: "kotak", card_note: "Bank board rate, not a quote; account holders may get better. The zero fee is our assumption, not confirmed.", rate_dated: "2027-01-01", group: "bank", name: "Kotak Remit", host: "kotak.com", avatar: "K", fee_note: "Indicative: Kotak Mahindra Bank's published TT buying rate for HKD, 11.59 INR (card rates for 1 Jan 2027, checked by hand), about 3% below mid-market. It is a board rate, not a quote; account holders may get better. The HK$0 fee is an assumption we have not confirmed. Check with your bank.", fee_flat_hkd: 0, fx_margin_pct: 2.95, delivery_minutes: 1440, delivery_label: "1 Day", max_single_transfer_hkd: 2500000, high_value_friendly: true, iam_smart: false, nre: true, firc: true, weekend_processing: false, instant_imps: false, affiliate_url: null, last_verified: null },
  { id: "icici", card_note: "Bank board rate, not a quote; account holders may get better. The zero fee is unconfirmed; ICICI may charge a commission.", rate_dated: "2026-11-19", group: "bank", name: "ICICI Money2India", host: "money2india.com", avatar: "I", fee_note: "Indicative, based on ICICI Bank's published TT buying rate for inward remittance (11.56 INR per HKD, last updated 19 Nov 2026, 09:16 IST), about 2.8% below mid-market. It is a board rate, not a quote; account holders may get better. The HK$0 fee assumption is unconfirmed against ICICI's own schedule — third-party summaries suggest ICICI may charge a small inward-remittance commission (reported around ₹300), but we have not verified this against ICICI's own published tariff; open item for a direct check. Check with your bank.", fee_flat_hkd: 0, fx_margin_pct: 2.8, delivery_minutes: 1440, delivery_label: "1 Day", max_single_transfer_hkd: 2500000, high_value_friendly: true, iam_smart: false, nre: true, firc: true, weekend_processing: false, instant_imps: false, affiliate_url: null, last_verified: null },
  { id: "federalbank", card_note: "Bank board rate, not a quote; account holders may get better. Other banks in the chain may deduct charges.", rate_dated: "2027-01-01", group: "bank", name: "Federal Bank NRI", host: "federalbank.co.in", avatar: "F", fee_note: "Indicative: Federal Bank's published TT buying rate for HKD, 11.74 INR (1 Jan 2027, 09:01 IST, checked by hand), about 1.7% below mid-market. It is a board rate, not a quote; account holders may get better. The HK$21 fee is from Federal Bank's Schedule of Charges for Trade & Forex Services (effective 7 Sep 2026, checked 28 Dec 2026): Rs.250 for a non-trade inward remittance, converted at mid-market. Correspondent banks may deduct their own charges. Check with your bank.", fee_flat_hkd: 21, fx_margin_pct: 1.7, delivery_minutes: 1440, delivery_label: "1 Day", max_single_transfer_hkd: 2500000, high_value_friendly: true, iam_smart: false, nre: true, firc: true, weekend_processing: false, instant_imps: false, affiliate_url: null, last_verified: "2027-01-01" },
  // ===== HK banks — indicative only (existing-customer product; sites require login for live quote) =====
  { id: "hsbc", card_note: "Rough estimate, not a quote. The fee is waived only for your own HSBC India account, or a payee’s NRI account at HSBC India.", rate_dated: "2026-11-19", group: "bank", name: "HSBC Global Transfers", host: "hsbc.com.hk", avatar: "H", fee_note: "Rate is ballpark only, not a quote: estimated from the Hong Kong Association of Banks reference selling rate for INR (HK$9.05 per 100 INR, 19 Nov 2026); HSBC HK's USD board rates sit within about 0.05% of the same reference, roughly 7.1% below mid-market. The HK$50 fee is sourced: HSBC HK's own Bank Tariff Guide for Wealth and Personal Banking customers (checked 27 Dec 2026) lists a standard HK$50 outward telegraphic transfer fee to an overseas bank account via HSBC Internet/Mobile Banking (branch is higher). This waives to free only for transfers to the sender's own HSBC India account, or to a beneficiary's NRI/NRE/FCNR account specifically at HSBC India — it is not free when the beneficiary's account is at another Indian bank. Correspondent bank charges may apply on top. Check with your bank.", fee_flat_hkd: 50, fx_margin_pct: 7.1, delivery_minutes: 60, delivery_label: "1 Hr", max_single_transfer_hkd: 5000000, high_value_friendly: true, iam_smart: true, nre: true, firc: true, weekend_processing: false, instant_imps: false, affiliate_url: null, last_verified: "2026-12-27" },
  { id: "dbs", card_note: "Rough estimate of a telegraphic transfer, not the DBS Remit price, which may differ.", rate_dated: "2026-11-19", group: "bank", name: "DBS Remit (DBS HK)", host: "dbs.com.hk", avatar: "D", fee_note: "Ballpark only, not a quote. The 7.1% margin is estimated from the Hong Kong Association of Banks reference selling rate for INR (HK$9.05 per 100 INR, 19 Nov 2026); DBS HK's USD board rates sit within about 0.05% of the same reference. This estimates a standard outward telegraphic transfer, not DBS's own \"DBS Remit\" service, which DBS advertises as fee-free with its own (separately set) exchange rate for supported corridors including India — that product's actual margin is unconfirmed here and may be better or worse than this board estimate; open item for a direct check. Check with your bank.", fee_flat_hkd: 0, fx_margin_pct: 7.1, delivery_minutes: 60, delivery_label: "1 Hr", max_single_transfer_hkd: 3000000, high_value_friendly: true, iam_smart: true, nre: true, firc: true, weekend_processing: false, instant_imps: false, affiliate_url: null, last_verified: null },
  { id: "bochk", card_note: "Rough estimate, not a quote. The fee is unconfirmed.", rate_dated: "2026-11-19", group: "bank", name: "Bank of China (HK)", host: "bochk.com", avatar: "B", fee_note: "Ballpark only, not a quote. Estimated from BOCHK's remittance rate sheet (1 USD = 91.7893 INR, 19 Nov 2026), converting HKD to USD at the HKAB reference USD selling rate (7.876). Roughly 2.0% below mid-market. The HK$50 fee remains unconfirmed against BOCHK's own current tariff (its PDF fee schedule was not reachable in a form we could verify); a third-party survey (Wise, research dated September 2020 — now over 5 years old) reported HK$65 for an online outward transfer and HK$210 at a branch, which is the closest figure we have but is both dated and secondhand. Check with your bank.", fee_flat_hkd: 50, fx_margin_pct: 2.0, delivery_minutes: 1440, delivery_label: "1 Day", max_single_transfer_hkd: 3000000, high_value_friendly: true, iam_smart: true, nre: true, firc: true, weekend_processing: false, instant_imps: false, affiliate_url: null, last_verified: null }
];
let liveOverrides = {};
function interpClamp(c, x) {
  const n = c.length;
  if (x <= c[0][0]) return c[0][1];
  for (let i = 1; i < n; i++) if (x <= c[i][0]) return c[i-1][1] + (x - c[i-1][0]) * (c[i][1] - c[i-1][1]) / (c[i][0] - c[i-1][0]);
  return c[n-1][1];
}
function marginFor(p, hkd) { return p.margin_curve ? +interpClamp(p.margin_curve, hkd).toFixed(2) : p.fx_margin_pct; }
function feeFor(p, hkd) {
  if (p.fee_steps) { let f = p.fee_steps[0][1]; p.fee_steps.forEach(st => { if (hkd >= st[0]) f = st[1]; }); return f; }
  if (p.fee_curve) {
    const c = p.fee_curve, n = c.length;
    if (hkd <= c[0][0]) return +(c[0][1] * hkd / c[0][0]).toFixed(2);
    for (let i = 1; i < n; i++) {
      if (hkd <= c[i][0]) return +(c[i-1][1] + (hkd - c[i-1][0]) * (c[i][1] - c[i-1][1]) / (c[i][0] - c[i-1][0])).toFixed(2);
    }
    const slope = (c[n-1][1] - c[n-2][1]) / (c[n-1][0] - c[n-2][0]);
    return +(c[n-1][1] + (hkd - c[n-1][0]) * slope).toFixed(2);
  }
  if (p.fee_pct != null) return +(hkd * p.fee_pct / 100).toFixed(2);
  return p.fee_flat_hkd;
}
async function loadLiveOverrides() {
  try {
    const r = await fetch("rates.json?t=" + Date.now(), { cache: "no-store" });
    if (!r.ok) return;
    const data = await r.json();
    if (data && data.providers) liveOverrides = Object.fromEntries(data.providers.map(p => [p.id, p]));
  } catch (_) {}
}
// Providers whose live feed carries fee/margin points at several amounts (OFX, Western Union): interpolate between them.
function liveFromPoints(id, hkd) {
  const o = liveOverrides[id];
  if (!o || o.source !== "api" || !Array.isArray(o.points) || !o.points.length || !o.fetched_at) return null;
  if (Date.now() - new Date(o.fetched_at).getTime() > 36 * 3600 * 1000) return null;
  // A wise-comparison-sourced quote can have a fresh fetched_at every hour while the
  // underlying quote itself is frozen (found 8 Dec 2026: Instarem's fallback quote was
  // stuck at 2 Dec for 6+ days while fetched_at kept refreshing). The scraper now
  // screens this out before it reaches rates.json, but we check it here too as a
  // second line of defense, independent of what any given commit of rates.json says.
  if (o.via === "wise-comparison" && o.quote_collected_at) {
    const quoteAgeH = (Date.now() - new Date(o.quote_collected_at).getTime()) / 3600000;
    if (quoteAgeH > 48) return null;
  }
  const pts = o.points.slice().sort((a, b) => a.amount_hkd - b.amount_hkd);
  const lerp = (k) => {
    if (hkd <= pts[0].amount_hkd) return pts[0][k];
    for (let i = 1; i < pts.length; i++) {
      if (hkd <= pts[i].amount_hkd) { const a = pts[i - 1], b = pts[i], t = (hkd - a.amount_hkd) / (b.amount_hkd - a.amount_hkd); return a[k] + (b[k] - a[k]) * t; }
    }
    return pts[pts.length - 1][k];
  };
  // Fees step with the amount (e.g. OFX waives its fee from HK$50,000), so take the nearest point at or below; margin is interpolated.
  let fee = pts[0].fee_hkd;
  for (const q of pts) if (hkd >= q.amount_hkd) fee = q.fee_hkd;
  return { flat: +fee.toFixed(2), margin: lerp("fx_margin_pct"), at: o.fetched_at };
}
// Bank board rates (ICICI, Axis, Federal, and HKAB-based HSBC / DBS): a daily published rate, not a quote.
function liveFromBoard(p) {
  const o = liveOverrides[p.id];
  if (!o || o.source !== "board" || o.fx_margin_pct == null || !o.published_at) return null;
  if (Date.now() - new Date(o.published_at).getTime() > 7 * 24 * 3600 * 1000) return null;
  if (p.rate_dated && o.published_at.slice(0, 10) < p.rate_dated) return null; // a newer hand check beats an older feed entry
  const when = new Date(o.published_at).toLocaleString("en-GB", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", timeZone: o.kind === "hkab_reference" ? "Asia/Hong_Kong" : "Asia/Kolkata" }) + (o.kind === "hkab_reference" ? " HKT" : " IST");
  const m = o.fx_margin_pct.toFixed(1);
  const note = o.kind === "hkab_reference"
    ? "Ballpark only, not a quote. Estimated from the Hong Kong Association of Banks reference selling rate for INR (HK$" + o.hkab_selling_hkd_per_100_inr.toFixed(2) + " per 100 INR, " + when + "); " + p.name.replace(/ \(.*\)$/, "") + "'s own board rates are expected to sit close to it. Roughly " + m + "% below mid-market. Check with your bank."
    : "Indicative, based on the bank's published TT buying rate for inward remittance (" + o.rate_inr_per_hkd.toFixed(2) + " INR per HKD, published " + when + "), about " + m + "% below mid-market. It is a board rate, not a quote; account holders may get better. Check with your bank.";
  return { margin: o.fx_margin_pct, note: note, at: o.published_at };
}
// Panda Remit - live promo rate (new customers only). Shown but not crowned.
function livePandaPromo(p) {
  if (p.id !== "panda") return null;
  const o = liveOverrides.panda;
  if (!o || o.source !== "api_promo" || o.fx_margin_pct == null || !o.fetched_at) return null;
  if (Date.now() - new Date(o.fetched_at).getTime() > 36 * 3600 * 1000) return null;
  return { flat: o.fee_flat_hkd, margin: o.fx_margin_pct, at: o.fetched_at, published_at: o.published_at };
}
// Most providers deduct their fee from the amount before converting it ("netted" —
// confirmed for Wise, which explicitly take the fee out of the
// stated send amount). A few charge the fee as a separate add-on and convert the full
// declared amount instead ("additive" — confirmed directly against OFX's and Western
// Union's own quote pages, and against MoneyGram's stated fee model, 8 Dec 2026). Mixing
// these up changes who looks cheapest, so this is looked up per provider, not assumed.
// Providers not yet checked either way keep the netted default — the pre-existing
// behaviour — rather than guess; see methodology.html#rates for which is which.
function principalFor(p, hkd, fee) {
  return p.fee_additive ? hkd : Math.max(0, hkd - fee);
}
// Ranking figure. "net_inr" is what arrives on an order of `hkd`; a provider that adds its fee on
// top takes hkd + fee from the sender for it, so orders are not equal spends. "value" is the rupees
// per HK$ actually paid, scaled back to `hkd`, and every ranking sorts on it.
function effectiveINR(p, hkdIn) {
  const hkd = hkdIn != null ? hkdIn : (parseFloat(document.getElementById("hkd").value) || 0);
  const e = quoteFor(p, hkd);
  if (!e) return null;
  e.on_top = p.fee_additive && e.flat > 0 ? e.flat : 0;
  e.paid = hkd + e.on_top;
  e.value = e.net_inr * hkd / e.paid;
  return e;
}
function quoteFor(p, hkd) {
  const midRate = window.__midRate;
  if (!midRate || !hkd) return null;
  // A manually-flagged service outage (see service_notice on the provider object)
  // overrides every live/promo/board path below: while a provider has told us
  // directly that its service is down, we show only our last independently
  // checked figure, never a "live" or "promo" number, however fresh that feed
  // claims to be.
  if (p.service_notice) {
    const f = p.fee_flat_hkd || 0;
    const m = p.fx_margin_pct || 0;
    return { net_inr: principalFor(p, hkd, f) * midRate * (1 - m / 100), rate: midRate * (1 - m / 100), flat: f, margin: m, live_source: "service_notice", live_at: null };
  }
  const pp = livePandaPromo(p);
  if (pp) { return { net_inr: principalFor(p, hkd, pp.flat) * midRate * (1 - pp.margin / 100), rate: midRate * (1 - pp.margin / 100), flat: pp.flat, margin: pp.margin, live_source: "api_promo", live_at: pp.at, live_published: pp.published_at }; }
  const bd = liveFromBoard(p);
  if (bd) { const f = p.fee_flat_hkd || 0; return { net_inr: principalFor(p, hkd, f) * midRate * (1 - bd.margin / 100), rate: midRate * (1 - bd.margin / 100), flat: f, margin: bd.margin, live_source: "board", live_at: null }; }
  const pts = liveFromPoints(p.id, hkd);
  if (pts) return { net_inr: principalFor(p, hkd, pts.flat) * midRate * (1 - pts.margin / 100), rate: midRate * (1 - pts.margin / 100), flat: pts.flat, margin: pts.margin, live_source: "api", live_at: pts.at };
  const scaled = !!(p.fee_curve || p.fee_pct != null || p.fee_steps);
  // Amount-based providers use our checked fee/margin model; the hourly feed is a single 10k snapshot and its margin is distorted by a different mid-market source.
  const feed = liveOverrides[p.id] || {};
  // Bank board entries are used only through liveFromBoard() above, which rejects old ones. Reading one here
  // would bring back a rate that was just rejected, under the date of the hand check.
  const live = scaled || feed.source === "board" ? {} : feed;
  // Wise: amount-based fee curve, scaled to the live fee fetched at HK$10,000 (kept within 0.5x-2x of the curve as a sanity bound).
  const wLive = p.id === "wise" ? liveOverrides.wise : null;
  const wOk = !!(wLive && wLive.source === "api" && wLive.fee_flat_hkd != null && wLive.fetched_at && (Date.now() - new Date(wLive.fetched_at).getTime()) < 36 * 3600 * 1000);
  let wScale = 1;
  if (wOk) { const ref = feeFor(p, wLive.reference_amount_hkd || 10000); const r = ref ? wLive.fee_flat_hkd / ref : 1; if (r >= 0.5 && r <= 2) wScale = r; }
  const flat = (scaled ? +(feeFor(p, hkd) * wScale).toFixed(2) : (live.fee_flat_hkd != null ? live.fee_flat_hkd : p.fee_flat_hkd));
  const margin = (p.margin_curve ? marginFor(p, hkd) : (live.fx_margin_pct != null ? live.fx_margin_pct : p.fx_margin_pct));
  return { net_inr: principalFor(p, hkd, flat) * midRate * (1 - margin / 100), rate: midRate * (1 - margin / 100), flat, margin, live_source: wOk ? "api" : (live.source || "curated"), live_at: (wOk ? wLive.fetched_at : null) };
}

/* ===== nriremit Score (see methodology.html#score for the published formula) =====
   A 0-10 score for Checked/Live providers only — never computed for Indicative ones,
   same rule as the "Best Value" badge. Published weights (of 100%):
     Rate & fee   40%  fx margin at a fixed HK$10,000 reference amount
     Speed        15%  delivery_minutes, banded
     NRE routing  15%  routes to NRE/NRO with purpose code
     eFIRC        10%  issues eFIRC
     Weekend FX   10%  processes on HK Saturday/Sunday
     HK licensing 10%  provider entity verified on the C&ED Money Service Operator
                       register (or, for banks, HKMA Authorized Institution status)
   HK licensing is only ever scored when a provider's registration has been verified
   against a citable public source (see methodology.html#score for the list and
   sources) — it is never guessed. When a provider has no verified `hk_license`,
   its score is computed over the other five criteria only, with their weights
   renormalized to sum to 100%, so an unverified provider is never penalized for
   licensing status we simply haven't confirmed yet, and a verified provider's
   licensing credit is never diluted by criteria we didn't need. */
const SCORE_REF_HKD = 10000;
const SCORE_WEIGHTS = { rateFee: 40, speed: 15, nre: 15, firc: 10, weekend: 10, licensing: 10 };
function rateFeeSubscore(p) {
  const eff = effectiveINR(p, SCORE_REF_HKD);
  if (!eff || eff.margin == null) return null;
  return Math.max(0, Math.min(10, 10 - eff.margin * 2)); // 0% margin -> 10, 5%+ margin -> 0
}
function speedSubscore(p) {
  const m = p.delivery_minutes;
  if (m == null) return null;
  if (m <= 60) return 10;
  if (m <= 120) return 9;
  if (m <= 360) return 7;
  if (m <= 1440) return 6;
  if (m <= 2880) return 3;
  return 1;
}
function nriremitScore(p) {
  if (!p.last_verified) return null; // indicative/board-rate providers are never scored, same as "Best Value"
  if (p.service_notice) return null; // reported service outage: do not score a provider customers can't currently use
  const rateFee = rateFeeSubscore(p);
  if (rateFee == null) return null; // rates not loaded yet
  const speed = speedSubscore(p);
  const parts = [
    { key: "rateFee", score: rateFee, weight: SCORE_WEIGHTS.rateFee },
    { key: "speed", score: speed, weight: SCORE_WEIGHTS.speed },
    { key: "nre", score: p.nre ? 10 : 0, weight: SCORE_WEIGHTS.nre },
    { key: "firc", score: p.firc ? 10 : 0, weight: SCORE_WEIGHTS.firc },
    { key: "weekend", score: p.weekend_processing ? 10 : 0, weight: SCORE_WEIGHTS.weekend },
  ];
  const licOk = !!(p.hk_license && p.hk_license.licence_no); // an entity with no licence number on record earns no licensing credit
  if (licOk) parts.push({ key: "licensing", score: 10, weight: SCORE_WEIGHTS.licensing });
  const totalWeight = parts.reduce((s, x) => s + x.weight, 0);
  const total = parts.reduce((s, x) => s + x.score * x.weight, 0) / totalWeight;
  const breakdown = {};
  parts.forEach(x => { breakdown[x.key] = x.score; });
  return { total: Math.round(total * 10) / 10, breakdown, licensingVerified: licOk };
}
