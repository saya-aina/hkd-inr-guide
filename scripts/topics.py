"""Editorial NRI topic pages (Phase 3). Facts come from official sources listed on each page;
moving numbers come from api/v1/rates.json through the ctx helpers. Called by build_provider_pages.py."""

def src(items):
    return "<h2 id=\"sources\">Sources</h2>\n<ul>" + "".join(f'<li><a href="{u}" rel="nofollow noopener">{t}</a></li>' for t, u in items) + "</ul>"

DISC = '<div class="callout"><strong>Not legal or tax advice.</strong> Rules change; confirm with your bank, a qualified adviser or the official source before acting. nriremit is independent and does not accept payment to change a ranking; this page has no affiliate link.</div>'

RELATED = {
    "purpose": ("rbi-purpose-codes-hong-kong.html", "RBI purpose codes for money sent to India"),
    "high": ("high-value-transfers-hong-kong-india.html", "Sending HK$120,000 or more to India"),
    "tax": ("tax-on-nro-income-hong-kong-india.html", "India–Hong Kong tax treaty and NRO income"),
    "upi": ("upi-from-hong-kong-nri.html", "Using UPI from Hong Kong"),
    "safe": ("send-money-to-india-safely-hong-kong.html", "Sending money to India safely from Hong Kong"),
    "prop": ("buy-property-in-india-from-hong-kong.html", "Buying property in India from Hong Kong"),
    "family": ("send-money-to-family-india-from-hong-kong.html", "Sending money to family in India"),
}
# Each topic page links to the comparison view already filtered to what that page is about,
# instead of the unfiltered list. Keys match the argument passed to related() below; a page
# with no sensible filter (e.g. "safe", about licensing) keeps the plain link.
FILTERED = {
    "purpose": ("nre", "Compare providers that route to an NRE account"),
    "high": ("high_value", "Compare providers that carry HK$120,000 or more"),
    "tax": ("firc", "Compare providers that issue an eFIRC"),
    "upi": ("upi", "Compare providers that pay out to a UPI ID"),
    "prop": ("nre,firc", "Compare providers with NRE routing and an eFIRC"),
    "family": ("instant", "Compare providers that deliver instantly by IMPS"),
}

def related(me):
    li = "".join(f'<li><a href="{u}">{t}</a></li>' for k, (u, t) in RELATED.items() if k != me)
    return ("<h2>Related guides</h2><ul>" + li +
            '<li><a href="send-money-hong-kong-to-india.html">Complete guide: send money from Hong Kong to India</a></li>'
            '<li><a href="nre-from-hk.html">NRE account from Hong Kong</a></li><li><a href="firc-hong-kong.html">FIRC from Hong Kong</a></li>'
            '<li><a href="guides.html">All guides</a></li><li><a href="providers.html">Provider reviews</a></li>'
            + (f'<li><a href="remittance.html?filter={FILTERED[me][0]}#providers">{FILTERED[me][1]}</a></li>'
               if me in FILTERED else '<li><a href="remittance.html">Compare HKD to INR rates live</a></li>')
            + '</ul>')

def build(c):
    inr, hk, P, AS_OF, MID, fd = c["inr"], c["hk"], c["P"], c["AS_OF"], c["MID"], c["fmt_date"]
    out = []

    # 1. Purpose codes
    body = f'''<div class="in-brief"><p style="margin:0 0 10px;font-weight:700;color:var(--dark)">In brief</p><ul>
<li>Every inward remittance to India carries an RBI purpose code. For money you send to your own family it is usually <strong>P1301</strong> (family maintenance and savings) or <strong>P1302</strong> (personal gifts).</li>
<li>P1301 is for regular support and savings sent by an NRI to an individual. P1302 is for one-off gifts to an individual, not for onward charity.</li>
<li>Choose the code that matches the real purpose. A wrong code can delay the credit or trigger questions from the Indian bank.</li></ul></div>
<h2 id="what">What a purpose code is</h2>
<p>India's foreign-exchange rules require banks to report every inward remittance to the RBI, and the purpose code is how the reason for the money is reported. Providers usually show it as a drop-down ("family support", "gift") and fill in the code for you. Your Indian bank sees it and uses it on your certificate if you later ask for an eFIRC (see the <a href="firc-hong-kong.html">FIRC guide</a>).</p>
<h2 id="table">Codes NRIs in Hong Kong use most</h2>
<table><tr><th>Code</th><th>Meaning</th><th>Typical use</th></tr>
<tr><td>P1301</td><td>Inward remittance from Indian non-residents towards family maintenance and savings</td><td>Monthly support to parents, spouse or children; moving savings into your own account</td></tr>
<tr><td>P1302</td><td>Personal gifts and donations</td><td>Birthday, wedding or festival gift to an individual</td></tr>
<tr><td>P1303</td><td>Donations to religious and charitable institutions in India</td><td>Gifts to a temple, trust or charity</td></tr>
<tr><td>P1304</td><td>Grants and donations to governments and charitable institutions established by governments</td><td>Rare for individuals</td></tr></table>
<p>These are only the common retail codes; the full RBI list is much longer and covers business services, salaries and investments.</p>
<h2 id="choose">How to choose</h2>
<ul><li><strong>Regular support to family:</strong> P1301. The recipient should be an individual, and some banks ask for a note from the beneficiary stating the relationship and purpose.</li>
<li><strong>One-off gift to an individual:</strong> P1302. Banks generally do not ask for supporting documents when both sides are individuals.</li>
<li><strong>Your own savings into your own NRE account:</strong> your provider's "savings" or "family maintenance and savings" option maps to P1301.</li>
<li><strong>Charity:</strong> P1303, not P1302.</li>
<li><strong>Paying a business or a freelancer, or a salary:</strong> not P1301 or P1302; these have different codes and different paperwork.</li></ul>
<h2 id="mistakes">Common mistakes</h2>
<ul><li>Using the gift code for regular support, or the family code for a gift to a friend.</li><li>Using a retail code for a payment that is really for a service.</li><li>Not keeping the bank reference and a note of the purpose for large transfers.</li></ul>
{DISC}{related("purpose")}
{src([("IDFC FIRST Bank: RBI purpose codes for inward remittance", "https://www.idfcfirst.bank.in/finfirst-blogs/nri/rbi-purpose-codes-inward-remittance"), ("ESAF Small Finance Bank: purpose-code checklist for inward remittances (June 2026)", "https://www.esaf.bank.in/wp-content/uploads/2026/06/Purpose-code-wise-checklist-Inward.pdf"), ("Razorpay: P1301 purpose code explained", "https://razorpay.com/blog/p1301-purpose-code/")])}'''
    faqs = [("Which purpose code do I use to send money to my parents in India?", "Usually P1301, family maintenance and savings, when you are an NRI sending to an individual family member. One-off gifts use P1302."),
            ("What is the difference between P1301 and P1302?", "P1301 is for regular family support and savings. P1302 is for personal gifts to an individual and not for onward charity."),
            ("What happens if I choose the wrong purpose code?", "The Indian bank can delay or query the credit, and your eFIRC will show the wrong purpose. Ask the provider or bank to correct it before you rely on the certificate.")]
    out.append(dict(slug="rbi-purpose-codes-hong-kong.html", title="RBI Purpose Codes for Money Sent to India from HK", desc="Which RBI purpose code to use when sending money from Hong Kong to India: P1301 family support, P1302 gifts, P1303 charity, and common mistakes.",
        eyebrow="NRI guide", h1="RBI purpose codes for money you send to India from Hong Kong", sub="Which code to pick for family support, gifts and savings, and what goes wrong when you pick the wrong one.", body=body, faqs=faqs, crumbs=[("Home", ""), ("Guides", "guides.html"), ("RBI purpose codes", "rbi-purpose-codes-hong-kong.html")]))

    # 2. High-value
    big = [p for p in P.values() if p["flags"]["high_value_friendly"] and p["max_single_transfer_hkd"] >= 120000 and "100000" in p["quotes"] and not p.get("service_notice")]
    big.sort(key=lambda p: -p["quotes"]["100000"]["net_inr_equal_spend"])
    rows = "".join(f"<tr><td>{p['name']}</td><td>{inr(p['quotes']['100000']['net_inr'])}</td><td>{hk(p['max_single_transfer_hkd'])}</td><td>{'Checked' if p['checked'] else 'Indicative'}</td></tr>" for p in big)
    cap = sorted([p for p in P.values() if not p.get("service_notice") and p["max_single_transfer_hkd"] < 120000], key=lambda p: p["max_single_transfer_hkd"])
    capl = ", ".join(f"{p['name']} ({hk(p['max_single_transfer_hkd'])})" for p in cap)
    body = f'''<div class="in-brief"><p style="margin:0 0 10px;font-weight:700;color:var(--dark)">In brief, {fd(AS_OF)}</p><ul>
<li>HK$120,000 is a soft threshold, not a legal limit. Above it most providers run an extra, one-time check that can delay a first large transfer by hours or days.</li>
<li>These providers can carry a single transfer of HK$120,000 or more: {", ".join(p['name'] for p in big)}. Listed against a HK$100,000 benchmark below.</li>
<li>These cannot, because their cap is lower: {capl}.</li></ul></div>
<h2 id="table">Providers that can carry a large transfer (HK$100,000 benchmark)</h2>
<p>Full ranking for this amount: <a href="rates-hkd-to-inr-100000.html">HK$100,000 to INR today</a>.</p>
<table><tr><th>Provider</th><th>Recipient gets for HK$100,000</th><th>Per-transfer cap</th><th>Data</th></tr>{rows}</table>
<p>Mid-market rate {MID} INR per HKD. Figures are indicative; bank figures are board rates and can be negotiated. See the <a href="remittance.html">live comparison</a> for your exact amount.</p>
<h2 id="edd">What the extra check looks like</h2>
<ul><li><strong>Source of funds:</strong> a payslip, employment letter, or a sale deed if the money comes from a property sale.</li><li><strong>Purpose:</strong> a clear reason, matching the <a href="rbi-purpose-codes-hong-kong.html">purpose code</a>.</li><li><strong>Beneficiary checks:</strong> extra verification of the recipient, sometimes a confirmation call.</li></ul>
<h2 id="plan">How to plan a large transfer</h2>
<ol><li>Do the first transfer with that provider before you need it urgently, so verification is already done.</li><li>Send to your own NRE account if the money is your foreign earnings (see the <a href="nre-from-hk.html">NRE guide</a>).</li><li>Ask for an eFIRC at the time of transfer if you will need proof for a property purchase or a loan (see the <a href="firc-hong-kong.html">FIRC guide</a>).</li><li>Compare a fintech with a bank: banks offer higher caps, but the rate gap on a large amount is large in rupees. On our indicative figures a HK$100,000 transfer through a bank route gives noticeably fewer rupees than Wise; see <a href="banks-vs-fintechs-hkd-inr.html">banks vs fintechs</a>.</li><li>If your amount is near a cap, do not split it across days to avoid checks; providers watch for that and it can trigger more questions.</li></ol>
{DISC}{related("high")}'''
    faqs = [("Is there a legal limit on sending money from Hong Kong to India?", "There is no HKMA cap on outbound personal remittance. Providers set their own per-transfer caps and run extra checks above about HK$120,000."),
            ("Which providers can send more than HK$120,000 in one transfer?", f"On our data: {', '.join(p['name'] for p in big)}."),
            ("Will a large transfer be delayed?", "A first large transfer with a new provider often is, because of the extra one-time check. Having source-of-funds documents ready shortens it.")]
    out.append(dict(slug="high-value-transfers-hong-kong-india.html", title="Sending HK$120,000+ to India: Limits & Checks", desc=f"Large HKD to INR transfers: which providers carry HK$120,000 or more, the extra checks to expect and how to plan, with figures dated {fd(AS_OF)}.",
        eyebrow="NRI guide", h1="Sending HK$120,000 or more to India: limits, checks and who can carry it", sub="Which providers can handle a large single transfer, and what to prepare.", body=body, faqs=faqs, crumbs=[("Home", ""), ("Guides", "guides.html"), ("High-value transfers", "high-value-transfers-hong-kong-india.html")]))

    # 3. Tax
    body = f'''<div class="in-brief"><p style="margin:0 0 10px;font-weight:700;color:var(--dark)">In brief</p><ul>
<li>Sending your own money from Hong Kong to India is not a taxable event in itself. Tax depends on the kind of income the money earns in India.</li>
<li>The India–Hong Kong tax treaty (in force since 2018) allows India to tax dividends at 5% and interest, royalties and technical fees at 10%, instead of the higher domestic rates, if you qualify.</li>
<li>To claim it you generally need a Hong Kong certificate of resident status from the Inland Revenue Department, plus Form 10F. The IRD aims to issue it within 21 working days of a complete application.</li></ul></div>
<h2 id="nre-nro">NRE and NRO: where tax shows up</h2>
<p>Interest on an NRE account is tax-exempt in India while you keep non-resident status. NRO accounts hold India-sourced income such as rent and dividends, and their interest is taxed, with TDS at 30% plus surcharge and cess by default. Money earned in Hong Kong belongs in NRE; see the <a href="nre-from-hk.html">NRE guide</a>.</p>
<h2 id="treaty">What the treaty changes</h2>
<table><tr><th>Income from India</th><th>Treaty rate (India–Hong Kong)</th></tr><tr><td>Dividends</td><td>5%</td></tr><tr><td>Interest</td><td>10% (interest earned by governments and certain bodies such as the RBI is exempt in the source country)</td></tr><tr><td>Royalties</td><td>10%</td></tr><tr><td>Fees for technical services</td><td>10%</td></tr></table>
<p>India applies whichever is more beneficial, the treaty or its domestic law. The treaty benefit carries conditions, including a beneficial-ownership test and an anti-abuse rule, so it is not automatic for every payment. Confirm the article that applies to your income with a chartered accountant.</p>
<h2 id="claim">How to claim the treaty rate</h2>
<ol><li>Apply to the Hong Kong Inland Revenue Department for a certificate of resident status. Individuals use form IR1314B (paper) or the e-application on the IRD's Individual Tax Portal. IRD's target is to issue the certificate or ask for more information within 21 working days of a properly completed application. Check the IRD site for any fee.</li>
<li>Give the Indian payer or bank the certificate and Form 10F, with your PAN and a self-declaration of residence.</li>
<li>If your real tax liability is lower than the TDS deducted, you can also apply to the Indian tax office for a lower or nil deduction certificate.</li></ol>
<h2 id="repatriate">Taking NRO money back out</h2>
<p>Banks usually ask for tax-compliance forms and proof of source for NRO repatriation, up to US$1 million a financial year. NRE principal and interest can generally leave India freely. India renumbered its tax law (the Income-tax Act, 2025), so form and section numbers have changed; ask your CA for the current ones.</p>
<h2 id="hk">Hong Kong side</h2>
<p>Hong Kong salaries tax and its territorial rules are outside this page. India and Hong Kong exchange account information, so declare income correctly in both places.</p>
{DISC}{related("tax")}
{src([("EY Global Tax News: Hong Kong and India sign income tax treaty (March 2018)", "https://globaltaxnews.ey.com/news/2018-5479-hong-kong-and-india-sign-income-tax-treaty"), ("ClearTax: India–Hong Kong DTAA", "https://cleartax.in/s/india-hong-kong-dtaa"), ("Income Tax Department India: DTAA vs Income-tax Act rates", "https://www.incometaxindia.gov.in/w/%E2%80%8Btax-rates-dtaa-v.-income-tax-act"), ("Hong Kong IRD: Certificate of Resident Status", "https://www.ird.gov.hk/eng/tax/dta_cor.htm"), ("Hong Kong IRD: Certificate of Resident Status FAQ", "https://www.ird.gov.hk/eng/faq/dta_cor.htm")])}'''
    faqs = [("Do I pay tax in India when I send money from Hong Kong to my NRE account?", "No. Moving your own money to India is not taxable in itself. NRE interest is exempt in India while you are a non-resident; tax applies to Indian-sourced income such as NRO interest, rent and dividends."),
            ("What is the India–Hong Kong treaty rate on interest?", "10% on interest, 5% on dividends, and 10% on royalties and fees for technical services, subject to the treaty's conditions."),
            ("How do I get a Hong Kong tax residency certificate?", "Apply to the Inland Revenue Department using IR1314B or its e-application. The IRD aims to respond within 21 working days of a complete application."),
            ("Is the treaty rate automatic?", "No. You generally need the certificate and Form 10F, and you must satisfy the treaty's conditions.")]
    out.append(dict(slug="tax-on-nro-income-hong-kong-india.html", title="India–Hong Kong Tax Treaty for NRIs: Rates & TRC", desc="India–Hong Kong DTAA for NRIs: 5% dividends, 10% interest, how to get the IRD certificate and Form 10F, and NRE vs NRO tax. Not tax advice.",
        eyebrow="NRI guide", h1="India–Hong Kong tax treaty for NRIs: treaty rates, the IRD certificate and NRO income", sub="What the treaty changes for Indian income, and the paperwork to claim it.", body=body, faqs=faqs, crumbs=[("Home", ""), ("Guides", "guides.html"), ("Tax and the treaty", "tax-on-nro-income-hong-kong-india.html")]))

    # 4. UPI
    body = f'''<div class="in-brief"><p style="margin:0 0 10px;font-weight:700;color:var(--dark)">In brief</p><ul>
<li>NRIs with a Hong Kong (+852) mobile number can use UPI in India by linking it to an NRE or NRO account at a participating Indian bank. Hong Kong is on the supported-country list.</li>
<li>UPI moves money that is already in India. It does not bring Hong Kong dollars into India; for that you still need a remittance route.</li>
<li>UPI transfers from an NRO account to an NRE account are not permitted.</li></ul></div>
<h2 id="how">How to set it up</h2>
<ol><li>Hold an NRE or NRO account at an Indian bank that offers UPI for NRIs (HDFC, ICICI, Axis, SBI, IDFC FIRST and others list it).</li><li>Register your Hong Kong mobile number with the bank for that account.</li><li>Install a UPI app that supports international numbers (BHIM, PhonePe, Google Pay, Paytm, or the bank's app) and register with the +852 number. You need to receive an SMS on that number.</li><li>Link the account and set your UPI PIN.</li></ol>
<h2 id="uses">What it is good for</h2>
<ul><li>Paying Indian merchants, utility bills and family from money already in your NRE or NRO account.</li><li>Not for funding the account from Hong Kong: the money has to arrive first through a <a href="remittance.html">remittance</a>.</li></ul>
<h2 id="upi-payout">UPI as a payout option</h2>
<p>Some providers pay out to a recipient's UPI ID. On our data: {", ".join(p["name"] for p in P.values() if p["flags"]["upi"] and p["id"] in ("wise","wu","mg"))} are flagged as supporting it. Wise and Western Union are shown with a ₹200,000 per-transfer UPI limit on their comparison pages. Check the provider's own page before you rely on it.</p>
<h2 id="limits">Things to check</h2>
<ul><li>Bank support and per-day limits differ by bank; ask yours.</li><li>If you move away from a supported country, the number may stop working for UPI.</li><li>Keep your international SIM active; registration needs an SMS.</li></ul>
{DISC}{related("upi")}
{src([("ICICI Bank: UPI for NRIs (supported countries, NRO to NRE restriction)", "https://www.icici.bank.in/nri-banking/money-transfer/upi"), ("IDFC FIRST Bank: UPI payments for NRIs", "https://www.idfcfirst.bank.in/finfirst-blogs/nri/upi-payments-for-nri"), ("PhonePe: NRE/NRO UPI", "https://www.phonepe.com/nro/"), ("Axis Bank: UPI for NRI", "https://www.axis.bank.in/blogs/nri-banking/upi-for-nri")])}'''
    faqs = [("Can I use UPI from Hong Kong?", "Yes, if you hold an NRE or NRO account at a participating Indian bank and register your Hong Kong number. Hong Kong is on the supported-country list."),
            ("Can I send HKD to India with UPI?", "No. UPI moves rupees already in India. To bring money in from Hong Kong you need a remittance provider or bank transfer."),
            ("Can I move money from NRO to NRE using UPI?", "No. UPI transfers from an NRO account to an NRE account are not permitted.")]
    out.append(dict(slug="upi-from-hong-kong-nri.html", title="UPI from Hong Kong for NRIs: Setup & Limits", desc="Use UPI in India with a Hong Kong +852 number: banks, setup steps, what it cannot do (it does not bring HKD into India), and the NRO to NRE rule.",
        eyebrow="NRI guide", h1="Using UPI from Hong Kong as an NRI", sub="Set-up steps, what UPI is good for, and what it cannot do.", body=body, faqs=faqs, crumbs=[("Home", ""), ("Guides", "guides.html"), ("UPI from Hong Kong", "upi-from-hong-kong-nri.html")]))

    # 5. Safety
    body = f'''<div class="in-brief"><p style="margin:0 0 10px;font-weight:700;color:var(--dark)">In brief</p><ul>
<li>In Hong Kong, running a remittance service needs a Money Service Operator (MSO) licence from the Customs and Excise Department. Banks are regulated separately by the HKMA.</li>
<li>Check any non-bank provider on Customs' online licensee register before you send. A provider that is not on it, or a social-media "rate" offer, is a red flag.</li>
<li>Customs reported 23 unlicensed money-service cases in 2025, 22 of them using social media.</li></ul></div>
<h2 id="check">How to check a provider in four steps</h2>
<ol><li>Search the licensee register on the Customs and Excise Department's MSO website (the "Online Licensee Register").</li><li>Match the legal entity name on the provider's terms with the register entry, not just the brand name.</li><li>Look for licence details on the provider's own site. We list the ones we have confirmed on each <a href="providers.html">provider page</a>; where we have not found a public source we say so.</li><li>Pay only to an account in the provider's own name, never to a personal account.</li></ol>
<h2 id="red">Red flags</h2>
<ul><li>A rate or fee offered on WhatsApp, Facebook or Instagram.</li><li>A rate far better than the mid-market rate. Compare against the <a href="remittance.html">live table</a>.</li><li>Pressure to pay quickly, or to a personal bank account.</li><li>No licence number, no registered entity, no written terms.</li></ul>
<h2 id="penalties">Why it matters</h2>
<p>Operating a money service without a licence is an offence. Customs says the maximum penalty for unlicensed operation was raised from 1 April 2023, and has stepped up enforcement against unlicensed services on social media. In several cases Customs also arrested account holders whose accounts were used for the transactions, so using an unlicensed operator can expose you too.</p>
<p>To report a suspected unlicensed operator, Customs lists a 24-hour hotline, 2545 6182.</p>
{DISC}{related("safe")}
{src([("Hong Kong Government: Customs strengthens enforcement against unlicensed money services on social media (13 January 2026)", "https://www.info.gov.hk/gia/general/202601/13/P2026011200597.htm"), ("Customs and Excise Department: Money Service Operators online system and licensee register", "https://eservices.customs.gov.hk/MSOS/index"), ("Customs and Excise Department: MSO licensing guide", "https://eServices.customs.gov.hk/MSOS/download/guideline/Licensing_Guide_en.pdf")])}'''
    faqs = [("How do I check if a money transfer provider is licensed in Hong Kong?", "Search the Customs and Excise Department's online MSO licensee register for the provider's legal entity name. Banks are regulated by the HKMA."),
            ("Is it safe to send money through WhatsApp or Instagram agents?", "It is risky. Customs has stepped up enforcement against unlicensed money services on social media, and most 2025 unlicensed cases involved social media."),
            ("What should I do if I suspect an unlicensed operator?", "Do not send money. Report it to the Customs and Excise Department, which lists a 24-hour hotline.")]
    out.append(dict(slug="send-money-to-india-safely-hong-kong.html", title="Is Your HK to India Remitter Licensed? How to Check", desc="Check a Hong Kong money transfer provider is licensed by Customs and Excise, spot red flags like social-media rate offers, and why unlicensed ones are risky.",
        eyebrow="NRI guide", h1="Sending money to India safely from Hong Kong: check the licence first", sub="A four-step licence check and the red flags to avoid.", body=body, faqs=faqs, crumbs=[("Home", ""), ("Guides", "guides.html"), ("Sending money safely", "send-money-to-india-safely-hong-kong.html")]))

    # 6. Property
    body = f'''<div class="in-brief"><p style="margin:0 0 10px;font-weight:700;color:var(--dark)">In brief</p><ul>
<li>An NRI can buy most residential and commercial property in India. Agricultural land, plantation property and farm houses are excluded.</li>
<li>Pay out of money received through normal banking channels, an inward remittance from abroad, or debit to your NRE, FCNR(B) or NRO account.</li>
<li>Large transfers draw an extra check. Keep proof of source and ask for an eFIRC; your Indian lawyer or the bank may need it.</li></ul></div>
<h2 id="rules">What the RBI rules say</h2>
<p>Under the RBI Master Direction on acquisition of immovable property, an NRI or OCI can buy any immovable property in India other than agricultural land, plantation property or a farm house. The consideration must come from funds received in India through banking channels as an inward remittance, or from debit to a non-resident account. Check the Master Direction itself, or a lawyer, for your case.</p>
<h2 id="how">How the money should travel</h2>
<ol><li>Open or use an <a href="nre-from-hk.html">NRE account</a> and send your Hong Kong earnings to it.</li><li>Use a provider that can carry the amount in a single transfer; see <a href="high-value-transfers-hong-kong-india.html">large transfers</a> for caps and the extra checks.</li><li>Choose the right <a href="rbi-purpose-codes-hong-kong.html">purpose code</a>.</li><li>Ask for an eFIRC for the transfer (see the <a href="firc-hong-kong.html">FIRC guide</a>). The sub-registrar, your lawyer, or a lender can ask for evidence that the money came from abroad.</li><li>Pay the seller or builder from the Indian account by banking channels. Do not pay in cash.</li></ol>
<h2 id="cost">What the transfer costs</h2>
<p>See the <a href="rates-hkd-to-inr-100000.html">HK$100,000 ranking</a>. On a HK$100,000 transfer today ({fd(AS_OF)}), Wise gives about {inr(P["wise"]["quotes"]["100000"]["net_inr"])} and the average of the bank routes we track gives about {inr(sum(P[i]["quotes"]["100000"]["net_inr"] for i in ("hdfc","icici","axisremit","kotak","federalbank","hsbc","dbs","bochk"))/8)}. On a property-sized amount that gap is large; compare before you send. Bank figures are indicative board rates.</p>
<h2 id="selling">Selling later</h2>
<p>The RBI allows NRIs to remit sale proceeds of property (other than agricultural land, farm houses or plantation property) subject to conditions, including that the property was acquired in line with the foreign exchange rules. Ask your bank about the current conditions and tax forms.</p>
{DISC}{related("prop")}
{src([("RBI Master Direction: acquisition or transfer of immovable property under FEMA", "https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=10196"), ("RBI FAQs: purchase of immovable property", "https://www.rbi.org.in/scripts/FS_FAQs.aspx?Id=117")])}'''
    faqs = [("Can an NRI buy property in India?", "Yes, other than agricultural land, plantation property or a farm house."),
            ("How should I pay for property in India as an NRI?", "Through banking channels: an inward remittance from abroad, or debit to your NRE, FCNR(B) or NRO account. Not in cash."),
            ("Do I need an eFIRC to buy property?", "Not always, but your lawyer, the sub-registrar or a lender may ask for proof that the money came from abroad. Ask for one at the time of transfer.")]
    out.append(dict(slug="buy-property-in-india-from-hong-kong.html", title="Buying Property in India from Hong Kong: NRI Rules", desc="NRI property purchase in India: what you can buy, how to pay from Hong Kong, eFIRC and large-transfer checks, with RBI sources. Not legal advice.",
        eyebrow="NRI guide", h1="Buying property in India from Hong Kong: how to move the money", sub="What the RBI allows, the payment route, and the paperwork to keep.", body=body, faqs=faqs, crumbs=[("Home", ""), ("Guides", "guides.html"), ("Buying property in India", "buy-property-in-india-from-hong-kong.html")]))

    # 7. Family
    body = f'''<div class="in-brief"><p style="margin:0 0 10px;font-weight:700;color:var(--dark)">In brief</p><ul>
<li>Money you send to relatives in India is not taxed in their hands. Gifts from a defined list of relatives are exempt with no upper limit; gifts from non-relatives above ₹50,000 a year are taxable.</li>
<li>Use P1301 for regular support, P1302 for one-off gifts. See the <a href="rbi-purpose-codes-hong-kong.html">purpose code guide</a>.</li>
<li>For a routine amount a fintech route usually leaves more rupees with your family than a bank board rate. HK$10,000 today: Wise about {inr(P["wise"]["quotes"]["10000"]["net_inr"])} against {inr(P["hdfc"]["quotes"]["10000"]["net_inr"])} indicative via HDFC RemitNow ({fd(AS_OF)}).</li></ul></div>
<h2 id="tax">Is it taxable for your family?</h2>
<p>Gifts received from a relative as defined in the Income Tax Act are exempt, whatever the amount. The list includes spouse, siblings, parents, and certain in-laws and descendants; cousins are not on it. A gift from a friend or other non-relative is taxable if the total in a year exceeds ₹50,000. Some people choose to record even exempt gifts in the return and keep the bank proof. See the <a href="tax-on-nro-income-hong-kong-india.html">tax guide</a> for NRI income.</p>
<h2 id="how">Pick the cheapest route</h2>
<p>Compare the rupees that arrive, not the headline rate: <a href="remittance.html">live HKD to INR comparison</a>. For recurring support, a provider with a low margin and a cap above your usual amount matters most; see <a href="providers.html">provider reviews</a>. If the recipient has no bank account, cash pickup providers exist; Western Union's cap is HK$15,000 per transfer.</p>
<h2 id="school">Paying school or college fees</h2>
<p>Fees go to an institution, not an individual. P1301 and P1302 require an individual beneficiary, so ask your provider or bank how it classifies a payment to a school, or send to a family member's account and have them pay the school. Keep the fee receipt with the transfer receipt.</p>
<h2 id="tips">Practical tips</h2>
<ul><li>Add the recipient's name exactly as on the bank account.</li><li>Keep the transfer reference for each payment.</li><li>For weekend or urgent needs see <a href="weekend-transfers.html">weekend transfers</a>.</li><li>Sending to your own NRE account first, then paying family from India, is also an option; see the <a href="upi-from-hong-kong-nri.html">UPI guide</a>.</li></ul>
{DISC}{related("family")}
{src([("Income Tax Department India: gifts received by an individual or HUF", "https://www.incometaxindia.gov.in/w/tax-treatment-of-gifts-received-by-an-individual-or-huf"), ("Income Tax Department India: who is a relative", "https://www.incometaxindia.gov.in/w/gifts-received-from-relatives-are-exempt-from-tax.-who-will-be-considered-as-relative-for-the-purpose-of-claiming-such-exemption-"), ("Business Today: NRI sending money to India, rules (June 2026)", "https://www.businesstoday.in/nri/invest/story/nri-sending-money-to-india-a-simple-mistake-can-trigger-i-t-notice-here-are-the-rules-you-should-know-539525-2026-06-27"), ("Razorpay: P1301 vs P1302", "https://razorpay.com/blog/p1301-purpose-code/")])}'''
    faqs = [("Is money I send to my parents in India taxable?", "Gifts from a defined list of relatives, including parents, are exempt for the recipient with no upper limit."),
            ("Are gifts from friends taxable in India?", "Yes, if the total from non-relatives in a year exceeds ₹50,000."),
            ("Which purpose code should I use for family support?", "P1301 for regular support, P1302 for one-off gifts."),
            ("Can I pay school fees in India from Hong Kong?", "Fees go to an institution, so ask your provider how it classifies the payment, or send to a family member's account.")]
    out.append(dict(slug="send-money-to-family-india-from-hong-kong.html", title="Send Money to Family in India from Hong Kong", desc="Sending money to family in India from Hong Kong: gift tax rules, P1301 vs P1302, school fees, and the cheapest route with dated figures.",
        eyebrow="NRI guide", h1="Sending money to family in India from Hong Kong: tax, codes and the cheapest route", sub="What your family owes (usually nothing), which code to use, and how to compare routes.", body=body, faqs=faqs, crumbs=[("Home", ""), ("Guides", "guides.html"), ("Sending money to family", "send-money-to-family-india-from-hong-kong.html")]))
    return out
