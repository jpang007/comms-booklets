# Report: Email deliverability and compliance

Research pass 3 for the Twilio SendGrid email onboarding booklet. Compiled 2026-12-11.
Audience: incoming Senior Deliverability Consultant. Priority: concrete numbers, SendGrid levers, and flagged conflicts.

Conventions:
- "FLAG:" means the item is dated, unverified, or needs re-checking before print.
- "CONFLICT:" means two sources disagree. Both are given.
- Each section ends with its source URLs. A full list is at the bottom.
- sendgrid.com/docs is retired. Docs live at twilio.com/docs/sendgrid. A parallel tree at twilio.com/docs/email covers the newer **Twilio Email** product (comms.twilio.com). Its pages sometimes hold different numbers, so watch which tree a number comes from.

---

## 0. One-page cheat sheet (numbers to memorize)

| Item | Number | Source owner |
|---|---|---|
| Bulk sender threshold (Gmail, Yahoo, Microsoft consumer) | ~5,000 msgs/day to that provider's personal mailboxes, counted per primary domain | Google / Yahoo / Microsoft |
| Orange (FR) DMARC threshold | >1,000 msgs/day | Twilio docs |
| Spam rate target / ceiling (Gmail) | <0.10% target; never reach 0.30% | Google |
| Spam rate ceiling (Yahoo) | <0.3%, measured on inbox-delivered mail | Yahoo |
| Gmail mitigation re-eligibility | 7 consecutive days below 0.3% | Google |
| Honor unsubscribe (Gmail/Yahoo) | within 2 days (48 h) | Google / Yahoo |
| Honor opt-out (CAN-SPAM) | 10 business days; opt-out must work >=30 days after send | FTC |
| Honor opt-out (CASL) | 10 business days; mechanism valid >=60 days | CRTC / ISED |
| One-click unsubscribe deadline (Gmail, for senders with an existing link) | June 1, 2024 | Google |
| Gmail enforcement ramp | Feb 2024 deferrals -> Apr 2024 partial rejections -> Nov 2025 "temporary and permanent rejections" | Google / Twilio |
| Microsoft Outlook.com enforcement | May 5, 2025; rejects with `550 5.7.515` (no junk phase) | Microsoft |
| DKIM key length | >=1024 bits, 2048 recommended | Google / Yahoo |
| DMARC minimum | `p=none` (BIMI needs `quarantine`/`reject` with pct=100) | Google / Yahoo / SendGrid |
| SendGrid deferral retry window | 72 hours, exponential backoff, then marked `blocked` | SendGrid |
| Hard bounce guidance | keep <5% of attempted messages | SendGrid |
| Spam complaint guidance (SendGrid) | investigate above 0.1% at any single provider | SendGrid |
| Unique open rate red line (SendGrid) | below 5% is "extremely problematic" | SendGrid |
| Suppress Mailbox Unavailable after | 3-5 rejections (SendGrid does not auto-suppress) | SendGrid |
| SEQ scale / eligibility | 1-5; open tracking on and >=1,000 msgs in prior 30 days; kept 90 days | SendGrid |
| Re-warm a dormant dedicated IP | no sends in >30 days | SendGrid |
| Generic manual warmup | Day 1 = 50 ... Day 21 = 1,000,000 | SendGrid PDF |
| Automated warmup | 41-day hourly schedule, 20/hr on day 0 to 19.6M/hr on day 41 | SendGrid |
| Dedicated IP count | >=2 IPs at 250k msgs/month (split marketing/transactional); ~1 IP per 3-4M msgs/day | SendGrid |
| IP pools | up to 100 per user; IPs need reverse DNS first | SendGrid |
| Deferrals from volume on one IP | 250k-500k/day through a single IP can cause deferrals | SendGrid support |
| Suspended account mail hold | queued up to 72 h, then expires | SendGrid |
| CAN-SPAM max civil penalty | $53,088 per violating email (effective Jan 17, 2025) | FTC / 16 CFR 1.98 |
| CASL max penalty | C$1M individual / C$10M business per violation | CRTC |

---

## 1. Mailbox provider bulk sender requirements

### 1.1 Gmail (Google) — announced Oct 3, 2023, effective Feb 1, 2024

**All senders to personal Gmail accounts:**
- SPF **or** DKIM on the sending domain.
- Valid forward and reverse DNS (PTR) for sending IPs. "The sending IP address must match the IP address of the hostname specified in the Pointer (PTR) record" (forward-confirmed rDNS).
- TLS for transmission. Google's page update table says this was added in Dec 2023.
- Spam rate (Postmaster Tools) below 0.30%.
- RFC 5322 message formatting.
- No impersonating Gmail From: headers. Gmail applies a DMARC quarantine policy to gmail.com.
- Forwarders and mailing lists should add ARC headers. Google covers this in its forwarding guidance.

**Bulk senders (close to 5,000+ messages in 24 h to personal Gmail accounts):**
- SPF **and** DKIM.
- A published DMARC record. `p=none` is acceptable.
- DMARC alignment: the From: domain must align with either the SPF domain or the DKIM domain (relaxed alignment is fine).
- One-click unsubscribe for marketing and subscribed mail, per RFC 8058. Both headers are required:
  - `List-Unsubscribe-Post: List-Unsubscribe=One-Click`
  - `List-Unsubscribe: <https://...>` with one HTTPS URL. A mailto or landing-page link does not satisfy one-click.
  - A clearly visible unsubscribe link must also appear in the body.
- Unsubscribes must be processed within **48 hours / 2 days**. Missing this makes the sender ineligible for delivery support and mitigation.
- One-click is not required for transactional mail.

**Bulk sender classification details (Google FAQ):**
- Counted per **primary domain**. Example: 2,500 from solarmora.com plus 2,500 from promotions.solarmora.com equals 5,000.
- **Bulk status is permanent.** Once you cross the threshold, changing practices does not remove the classification.
- Only mail to personal @gmail.com / @googlemail.com accounts counts. Google Workspace mailboxes do not (per Twilio's FAQ).
- All mail from the domain counts toward volume: transactional plus marketing, SendGrid plus other ESPs, plus CRM tools.
- A "new domain" is one that has not sent more than 5,000/day to personal Gmail since **Jan 1, 2024**. New domains get an **accelerated** enforcement schedule.

**Spam rate (Google):**
- Calculated daily in Postmaster Tools.
- Target below 0.1%. Above 0.1% already hurts inbox placement. 0.3% or higher has a larger effect.
- From **June 2024**, senders above 0.3% are ineligible for mitigation. Eligibility returns after **7 consecutive days below 0.3%**, provided all other requirements are met.

**Enforcement timeline:**
- **Feb 1, 2024:** Non-compliant mail may be deferred (temporary errors) for a portion of traffic. Per Twilio, SendGrid retries deferrals, so mail usually arrives late.
- **Apr 1, 2024:** A percentage of non-compliant traffic is rejected, and the share grows over time (Twilio FAQ). FLAG: Google's current FAQ does not mention April 2024. It appears only in Twilio's Feb 2024 FAQ.
- **June 1, 2024:** One-click unsubscribe deadline for senders who already had an unsubscribe link. The 0.3% mitigation-ineligibility rule also starts.
- **November 2025:** "Gmail is ramping up its enforcement on non-compliant traffic. Messages that fail to meet the email sender requirements will experience disruptions, including temporary and permanent rejections." Enforcement is "gradual and progressive." Practitioner reading: repeated 4.7.x deferrals now escalate to 5.7.x hard blocks.

**Gmail SMTP codes for requirement failures:**

| Temporary (rate-limited) | Permanent (blocked) | Meaning |
|---|---|---|
| 4.7.23 | 5.7.25 | PTR / reverse DNS problem |
| 4.7.27 | 5.7.27 | SPF failure |
| 4.7.29 | 5.7.29 | No TLS |
| 4.7.30 | 5.7.30 | DKIM failure |
| 4.7.31 | — | Missing DMARC record/policy |
| 4.7.32 | — | From: not aligned with SPF or DKIM |
| — | 5.7.26 | Unauthenticated / DMARC failure |
| 4.7.28 | — | Rate/quota limit. Pause at least 10 min, resume on 1 connection, add connections one at a time |

- The most common SendGrid support case is `421 4.7.23 ... does not have a PTR record, or the corresponding forward DNS entry does not match the sending IP`. Fix the PTR/A pair and retest after 24-48 hours.
- Google's deferral recovery playbook, relayed by a Twilio blog:
  1. Pause 15 minutes.
  2. Send a single message.
  3. Stay below the deferred volume for 24 h.
  4. Then raise volume about 25% per day.
- FLAG / CONFLICT: Twilio's Google inbox-provider page shows `550 5.7.40 Your email has been blocked because the From: header (RFC5322) ... isn't aligned` for missing DMARC. 5.7.40 is not in Google's published code list. Google uses 4.7.32 (temporary alignment) and 5.7.26 (permanent). Confirm before quoting.
- CONFLICT: Twilio's inbox-provider pages say Google requires SPF **and** DKIM "at any volume." Google requires SPF **or** DKIM for all senders and both only for bulk senders. Twilio's wording is the stricter best practice, not Google's rule.
- CONFLICT (minor): Google writes both "more than 5,000" and "5,000 or more" / "close to 5,000." Treat ~5,000 as the line.

**Google Postmaster Tools (GPT):**
- Free. Verify the domain via DNS.
- Twilio docs say GPT shows spam rate, IP reputation, domain reputation, authentication, encryption, delivery errors, and the feedback loop.
- The Gmail FBL works only for gmail.com and needs a `Feedback-ID` header for granular complaint data.
- Gmail has no per-address FBL. SendGrid gets anonymous aggregate reports, so Gmail complaints show up as deferrals and blocks, not as suppressions.
- FLAG (2025-2026 change): GPT v2 **dropped the Domain Reputation and IP Reputation dashboards** and added a **Compliance status** dashboard.
  - Third-party reports: API v2 went GA Feb 3, 2026, and a "Deliverability analysis" diagnostic was added June 2026.
  - Reports disagree on whether the v1 UI was fully shut off in Aug 2026.
  - Twilio's Google page (modified 2026-06-26) still lists IP and domain reputation. That is dated.
  - Do not train customers to look for "High/Medium/Low/Bad" reputation in GPT v2.

Sources:
- https://support.google.com/a/answer/81126
- https://support.google.com/mail/answer/14229414
- https://www.twilio.com/en-us/blog/insights/new-sending-requirements-for-gmail-yahoo
- https://www.twilio.com/en-us/blog/insights/gmail-yahoo-updates-faq
- https://www.twilio.com/en-us/blog/insights/gmail-top-10-sender-issues
- https://support.sendgrid.com/hc/en-us/articles/41494822145307-How-to-Verify-and-Troubleshoot-rDNS-Reverse-DNS-for-SendGrid-Dedicated-IPs
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights/google
- Third-party, for GPT v2: https://prospeo.io/s/google-postmaster-tools, https://www.suped.com/learn/email-deliverability/why-is-google-postmaster-tools-not-showing-domain-or-ip-reputation, https://smtpedia.com/google-postmaster-tools/, https://dmarcpal.com/learn/google-enforcement-after-november-2025-bulk-sender-rejections

### 1.2 Yahoo (and AOL) — effective Feb 2024, rolled out through H1 2024

**All senders:**
- SPF or DKIM.
- Spam rate below 0.3%.
- Valid forward and reverse DNS.
- RFC 5321 and RFC 5322 compliance.

**Bulk senders:**
- SPF **and** DKIM.
- DMARC at least `p=none`, and "DMARC must pass." Relaxed alignment is OK: the From: domain aligns with the SPF or DKIM domain.
- An `rua=` tag is "strongly recommended." Twilio notes this is not formally required but may affect deliverability.
- One-click List-Unsubscribe for marketing and subscribed mail. POST (RFC 8058) is "highly recommended," and Yahoo still accepts mailto:.
- Visible body unsubscribe link, which can point to a preference page.
- Honor unsubscribes **within 2 days**.
- Spam rate below 0.3%, calculated on **inbox-delivered** mail.

**Recommendations:**
- Non-generic PTR records that reflect your domain.
- DKIM key of at least 1024 bits.
- Enroll every DKIM domain in the Complaint Feedback Loop (CFL).
- Implement ARC if you forward mail.

**SendGrid specifics:**
- Yahoo's FBL is keyed on the DKIM d= domain. Twilio double-DKIM-signs mail to Yahoo domains so FBL reports flow back to SendGrid, which auto-suppresses complainers.
- Yahoo runs mail for aol.com, att.net, comcast.net, and verizon.net (Twilio doc).
- Yahoo "defers mail at higher rates than other inbox providers," especially when sending departs from established patterns.
- Yahoo uses Spamhaus for blocklisting.
- FLAG: A secondary source (Mailer To Go) says Yahoo increased blocking in April 2025. Not verified on a Yahoo primary page.

Sources:
- https://senders.yahooinc.com/best-practices/
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights/yahoo
- https://www.twilio.com/en-us/blog/insights/gmail-yahoo-updates-faq

### 1.3 Microsoft Outlook.com consumer — announced Apr 2, 2025, enforced May 5, 2025

- **Scope:** Consumer outlook.com, hotmail.com, live.com, and msn.com. Microsoft 365 business tenants are excluded.
- **Threshold:** Domains sending more than 5,000 emails/day to Microsoft consumer addresses.
- **Requirements:**
  - SPF must pass.
  - DKIM must pass.
  - DMARC at least `p=none`, aligned with SPF or DKIM (ideally both).
- **Recommended practices:**
  - A valid From/Reply-To that accepts replies. The post labels this "P2 (Primary)" sender address.
  - A visible unsubscribe link.
  - Regular list hygiene ("monthly or quarterly").
  - No deceptive subjects or headers.
- **Enforcement:**
  - Original plan (Apr 2): send failing mail to Junk first, reject later.
  - **Apr 29/30, 2025 update:** reject from day one, May 5, 2025.
  - Error: `550; 5.7.515 Access denied, sending domain [SendingDomain] does not meet the required authentication level.`
- CONFLICT: Microsoft's own post still contains the stale paragraph about Junk first. Many secondary articles repeat it. The update (rejection) governs.
- CONFLICT / FLAG: Twilio's Microsoft inbox-provider page quotes the bounce as `550; 5.7.15`. This is a typo for **5.7.515**.
- **Microsoft FAQ points:**
  - SPF fails beyond 10 DNS lookups.
  - Multiple DKIM selectors are OK.
  - Microsoft sends DMARC aggregate (rua) reports but no forensic (ruf) reports.
  - ARC is recommended for forwarders.
  - "Safe Sender list won't be honored" for non-compliant mail.
- **Twilio note:** Microsoft is "especially sensitive" to mail sent to recipients unengaged for more than **6 months**. Set sunset policies accordingly. Reputation problems at one Microsoft consumer domain apply to all of them.
- **Microsoft tools:**
  - SNDS (Smart Network Data Services): IP-level data and color-coded reputation.
  - JMRP (Junk Mail Reporting Program): a free complaint feedback loop inside SNDS. Feedback starts in as little as 72 hours.
- CONFLICT: Twilio's inbox-provider overview says "Microsoft doesn't offer a FBL," but the same page and the Microsoft subpage describe JMRP, which is an FBL. JMRP reports go to the enrolled IP owner. For dedicated IPs that is effectively SendGrid or the customer, so don't promise per-recipient Microsoft complaint suppression.
- Microsoft uses its own blocklist plus Return Path data for Outlook domains, and a separate proprietary list for M365.

Sources:
- https://techcommunity.microsoft.com/blog/microsoftdefenderforoffice365blog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights/microsoft
- https://www.mailercloud.com/blog/microsoft-sender-requirements (secondary)

### 1.4 Apple iCloud and Orange (Twilio docs)

**Apple iCloud:**
- Covers icloud.com, me.com, and mac.com.
- Twilio's summary: SPF and DKIM at any volume; DMARC above 5,000/day.
- Apple uses **Proofpoint** for blocklisting. Apple offers no FBL.
- iCloud Private Relay (`@privaterelay.appleid.com`) forwarding "can require additional configuration."
- FLAG: Apple has no single public "bulk sender requirements" page comparable to Google's. Twilio's table is a synthesis.

**Orange (France):**
- DMARC required above **1,000/day**.
- Uses its own blocklist plus Abusix, Spamhaus, and Cloudmark.
- Its FBL is Signal Spam. **Twilio doesn't subscribe**, so Orange complaints are not auto-suppressed.

Sources:
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights/apple

### 1.5 How SendGrid helps meet each requirement

| Requirement | SendGrid lever | Caveats |
|---|---|---|
| SPF + DKIM | **Domain Authentication** with Automated Security (default ON). 3 CNAMEs: `em####` (return-path/SPF), `s1._domainkey`, `s2._domainkey` (DKIM). The wizard also suggests a `_dmarc` TXT `v=DMARC1; p=none;` | DNS verification can take up to 48 h. Single Sender Verification cannot provide SPF/DKIM for your domain. Twilio says that mail "will be rejected" by Gmail/Yahoo bulk rules, so use it for testing only |
| DMARC alignment | Relaxed alignment passes automatically: DKIM d=yourdomain.com via the CNAMEs; SPF on em123.yourdomain.com aligns relaxed with yourdomain.com | Strict `aspf=s` breaks SPF alignment unless you use **Custom Return Path** (set at creation only) or send From the same subdomain. DKIM alignment still passes with `adkim=r` |
| PTR / rDNS | **Reverse DNS** (formerly IP Whitelabel) for dedicated IPs: an A record maps e.g. `o1.ptr1234.yourdomain.com` to the IP, and SendGrid sets the PTR | Dedicated IPs only. Shared-pool PTRs are SendGrid's. Required before an IP can join an IP Pool |
| TLS | SendGrid delivers over TLS opportunistically. Enforced TLS is an optional setting | — |
| One-click unsubscribe | **Subscription Tracking** (Settings > Tracking) auto-inserts `List-Unsubscribe` (HTTPS + mailto) and `List-Unsubscribe-Post: List-Unsubscribe=One-Click` on SMTP and v2/v3 API mail. **Marketing Campaigns** always adds the headers when global or group unsubscribes are used. **ASM / Unsubscribe Groups** work as long as both headers are present | Without Subscription Tracking or Marketing Campaigns, API/SMTP senders must add the headers themselves. Unsubscribes via the mailto: address are **the sender's responsibility to process**. The header URL uses the Link Branding domain. With SSL click tracking via a CDN, the CDN must allow POST and non-browser user agents, or one-click unsubscribes silently fail |
| Honor within 2 days | Unsubscribes via Subscription Tracking/ASM go on the suppression list immediately | Custom unsubscribe links in Marketing Campaigns shift processing to the customer |
| Spam rate | FBL complainers (Yahoo, etc.) are auto-suppressed to the Spam Reports list. Gmail is aggregate-only, so use GPT and `Feedback-ID` | Orange is not subscribed. Microsoft JMRP is not per-recipient for shared pools |
| ARC | Not needed. SendGrid transmits on your behalf, which is not forwarding | — |
| Valimail partnership | Free DMARC monitoring by adding `rua=mailto:dmarc_agg@vali.email`. Paid products: Enforce, Align. Partnership announced Mar 11, 2024 | — |

Sources:
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-domain-authentication
- https://www.twilio.com/docs/sendgrid/api-reference/domain-authentication
- https://support.sendgrid.com/hc/en-us/articles/21415314709147-Managing-SendGrid-Automatic-Security-for-CNAME-Authentication
- https://support.sendgrid.com/hc/en-us/articles/13925777447451-How-to-Use-Custom-Return-Path
- https://www.twilio.com/docs/sendgrid/ui/sending-email/list-unsubscribe
- https://www.twilio.com/docs/sendgrid/ui/sending-email/subscription-tracking
- https://support.sendgrid.com/hc/en-us/articles/20631133325467-How-to-Add-List-Unsubscribe-and-List-Unsubscribe-Post-Headers-to-Comply-with-MailBox-Provider-Requirements
- https://support.sendgrid.com/hc/en-us/articles/35193713295515-SSL-for-Click-Tracking-and-List-Unsubscribe-Headers
- https://www.twilio.com/docs/sendgrid/api-reference/reverse-dns
- https://www.twilio.com/en-us/blog/insights/twilio-sendgrid-valimail-partnership

---

## 2. Authentication: SPF, DKIM, DMARC, BIMI, ARC

### 2.1 SPF
- SPF authenticates the **Return-Path (envelope-from / MAIL FROM)** domain against authorized IPs. It does not authenticate the visible From.
- One SPF record per domain. Exceeding **10 DNS lookups** causes a permerror and fails SPF (Microsoft FAQ).
- **SendGrid Automated Security:**
  - The customer CNAMEs a subdomain (e.g., `em123.yourdomain.com`) to SendGrid.
  - SendGrid hosts the SPF TXT and MX for that subdomain, so the customer's root SPF is untouched.
  - New dedicated IPs are added automatically.
  - The Return-Path becomes `bounces+...@em123.yourdomain.com`.
- **Automated Security OFF:** The customer gets 2 TXT + 1 MX and must maintain them, including adding new IPs. Use this when the DNS host rejects underscores in CNAMEs.

### 2.2 DKIM
- A cryptographic signature on headers and body. The `d=` domain is what DMARC aligns against.
- **SendGrid:** `s1._domainkey` and `s2._domainkey` CNAMEs. SendGrid **rotates DKIM keys** behind the CNAMEs automatically.
- Key size: at least 1024 bits, 2048 recommended (Google, Yahoo).
- Unauthenticated SendGrid mail is signed `d=sendgrid.net` (or sendgrid.info historically). That shows "via sendgrid.net" and does not align.
- Limit: 3,000 authenticated domains and 3,000 link brandings **per user**. Each subuser gets its own 3,000.

### 2.3 DMARC
- Format: a TXT at `_dmarc.domain`. Must start with `v=DMARC1;`, at most 512 bytes. Required tags are `v` and `p`.

| Tag | Values | Notes |
|---|---|---|
| `p` | `none` / `quarantine` / `reject` | none = deliver and monitor; quarantine = spam folder; reject = refuse/bounce |
| `sp` | same | subdomain policy |
| `rua` | mailto: URIs | aggregate XML reports, daily by default (`ri=86400`), zipped; filename `reporter!domain!begin!end.zip` |
| `ruf` | mailto: URIs | forensic per-failure reports; Microsoft doesn't send them; many MBPs don't |
| `fo` | `0` (both fail, default) / `1` (either fails) / `d` / `s` | forensic trigger |
| `pct` | 1-100 | share of failing mail the policy applies to; only meaningful with quarantine/reject |
| `adkim` / `aspf` | `r` (relaxed, default) / `s` (strict) | alignment mode |

**Alignment.** DMARC passes if **either** SPF or DKIM passes **and** aligns with the From domain.
- Relaxed: the organizational domains match (`mail.example.com` aligns with `example.com`).
- Strict: exact match.
- With SendGrid Automated Security, both DKIM (d=example.com) and SPF (em123.example.com, relaxed) align for From @example.com.
- SendGrid advises against `aspf=s` in most cases.

**Policy lookup.** Receivers check the subdomain's own `_dmarc` record first, then fall back to the organizational domain (Twilio FAQ).

**Recommended progression (Microsoft, Twilio):**
1. Start at `p=none` with `rua`.
2. Fix all legitimate senders.
3. Move to `quarantine` (optionally ramping `pct`).
4. Finish at `reject`.

**Free-mail From addresses.** Sending From @yahoo.com, @gmail.com, or @aol.com through SendGrid fails DMARC. Those domains publish `p=reject`/`quarantine`, so receivers reject the mail, for example `521 5.2.1 ... (DMARC) This message failed DMARC Evaluation`. SendGrid logs these as **Blocks**. Fix: authenticate a domain you own.

Twilio's stance: the requirement is "p=none," but "publishing a DMARC record at enforcement has and will remain a best practice."

### 2.4 BIMI, VMC, CMC
- **SendGrid's role:** BIMI is configured outside SendGrid. Mail from an authenticated domain can be BIMI-aligned.
- **Prerequisites:**
  - DMARC at `p=quarantine` or `p=reject` with **pct=100**.
  - An SVG Tiny PS logo hosted on the domain.
  - A TXT record at `default._bimi.example.com`.
- **Record syntax:** `l=` is the **logo (SVG)** URL and `a=` is the **authority evidence (VMC/CMC .pem)** URL, e.g. `v=BIMI1; l=https://example.com/logo.svg; a=https://example.com/vmc.pem`.
- CONFLICT: SendGrid's support article reverses the tags. It shows `a=` pointing to the SVG and `l=` to the VMC. Per the BIMI spec, `l=` is the logo and `a=` is the certificate.
- **VMC (Verified Mark Certificate):** Requires a registered trademark. In Gmail it displays the logo plus the **blue verified checkmark** (added on Android/iOS Gmail apps in 2024).
- **CMC (Common Mark Certificate):** Gmail has accepted CMCs since **Sept 2024**. No trademark needed, but the logo must have been in public use for at least 12 months. Logo shows with **no checkmark**. Yahoo also accepts CMCs (per Sectigo).
- **Certificate issuers:** DigiCert, GlobalSign, and SSL.com are on the BIMI Group's issuer list. Sectigo sells VMC/CMC as of 2025, but its listing status is disputed by third parties.
- **Price signals (Sectigo):** CMC from ~$990/yr, VMC from ~$1,350/yr. Certificates last 1 year.
- FLAG (dated): SendGrid's BIMI support article says "only two authorized CAs: Entrust and DigiCert" and mentions only VMCs. This is out of date. Entrust's public-trust certificates were distrusted by major browsers in late 2024, and its VMC business status should be checked. CMC is not mentioned at all.
- **Verification:** SendGrid recommends MxToolbox's BIMI check.

### 2.5 ARC
- ARC preserves authentication results across forwarders and mailing lists. Google, Yahoo, and Microsoft recommend it for forwarders.
- Twilio FAQ: "Sending email to SendGrid [is not] forwarding. Email that is sent through SendGrid does not require ARC."

Sources:
- https://www.twilio.com/docs/sendgrid/ui/sending-email/dmarc
- https://support.sendgrid.com/hc/en-us/articles/21415314709147-Managing-SendGrid-Automatic-Security-for-CNAME-Authentication
- https://support.sendgrid.com/hc/en-us/articles/13925777447451-How-to-Use-Custom-Return-Path
- https://support.sendgrid.com/hc/en-us/articles/15263626617371-Overview-of-BIMI-and-SendGrid
- https://workspaceupdates.googleblog.com/2024/09/gmail-additional-bimi-protections.html
- https://www.sectigo.com/resource-library/sectigo-vmc-cmc-enterprise-email-trust
- https://www.twilio.com/en-us/blog/insights/gmail-yahoo-updates-faq

---

## 3. Reputation, IPs, pools, warmup, rDNS

### 3.1 IP reputation vs domain reputation
- **IP reputation** attaches to the sending IP. It is evaluated over rolling windows, about **30 days** per the Twilio Email doc. It is portable only as long as you keep the IP, and on shared pools you share it.
- **Domain reputation** attaches to the From, DKIM d=, and Return-Path domains, plus linked domains. It follows you across IPs and ESPs. Since 2024 the major providers have weighted domain reputation heavily, and bulk classification itself is per primary domain.
- Microsoft and Google evaluate content, authentication, and both IP and domain reputation (Twilio Microsoft page).
- Practical point: moving to a new IP does **not** escape a bad domain reputation, and a pristine dedicated IP cannot rescue a domain with poor engagement.
- Use subdomains (e.g., `mktg.example.com` vs `notify.example.com`) to separate streams. Bulk volume still aggregates to the primary domain for Gmail classification.
- The SendGrid **Reputation score** (the percentage in the dashboard sidebar) is an approximation from bounces, spam reports, and similar metrics. **Twilio sets daily sending limits on shared plans from this score.** It is distinct from SEQ.

### 3.2 Shared vs dedicated IPs

**Shared pools (Free/Trial, Essentials):**
- SendGrid dynamically sorts users into pools by engagement quality.
- Improving behavior moves you to better pools "**within 48 hours**." A degrading neighbor is moved out "within a day."
- Shared pool assignments can change without notice.
- No warmup needed.
- Poorly suited to critical transactional mail: other tenants' marketing mail affects pool reputation, and delays are more common.
- Smaller-provider blocks on shared IPs: contact Support, or ask the receiving postmaster to allowlist the domain.

**Dedicated IPs:**
- 1 dedicated IP included with **Pro** Email API and **Advanced** Marketing Campaigns plans. Premier also has them.
- Required for **EU-pinned subusers** (EU-based dedicated IPs).
- Benefits: full reputation control, insulation from neighbors' blocklistings, segmentation via IP Pools.
- Costs: warmup, minimum steady volume to stay warm, a monthly fee, and repairs taking 4+ weeks (Twilio Email doc).

**When to buy and how many:**
- At **250,000 messages/month**, allocate at least **2** dedicated IPs (one marketing, one transactional) (SendGrid dedicated IP doc).
- About **1 IP per 3-4 million messages/day** (same doc).
- Running 250k-500k/day through a single IP can cause deferrals, so add IPs (SendGrid deferral support article).
- Low or sporadic volume: stay shared. A cold dedicated IP can underperform a good shared pool.
- Don't over-provision. Spreading volume over too many IPs looks like **snowshoeing** (warmup PDF), and snowshoeing is prohibited by the Email Policy.

IP allocation fact sheet (page 2 of the Generic IP Warmup Schedule PDF):

| Total daily volume | IPs |
|---|---|
| 25k / 50k / 100k / 200k / 400k / 800k / 1.5M / 2M / 3M | 1-2 |
| 5M / 8M | 2-3 |
| 10M / 12M | 3-4 |
| 14M / 16M | 4-5 |
| 18M / 20M | 5-6 |
| 22M | 6-7 |
| 25M | 7-8 |
| 30M | 8-10 |
| 35M | 10-12 |

CONFLICT: The "1-2 IPs up to 3M/day" PDF table, the "1 IP per 3-4M/day" doc guidance, and the "250-500k/day on one IP can defer" support article are all SendGrid sources and are not fully consistent. Present them as ranges that depend on ISP mix and engagement.

CONFLICT (product scoping): The twilio.com/docs/email shared-vs-dedicated page says "each Twilio account can send a maximum of 1,000,000 emails per month in a shared IP pool" and "up to five dedicated IP addresses." That page is for **Twilio Email (comms API)**, not SendGrid plans. Don't quote those limits for SendGrid.

### 3.3 IP Pools
- Group dedicated IPs by stream, e.g. "transactional" and "marketing." Specify the pool via `ip_pool_name` in Mail Send.
- If no pool is specified, mail can go out over **any** available IP, including pooled ones. Unpooled traffic can therefore contaminate a pool's IPs.
- Each IP **must have reverse DNS** and be active ("Allow my account to send mail using this IP address").
- Up to **100 IP pools per user**. Pool name max 64 characters.
- Use SEQ scores per subuser to group subusers into pools by sending habits and reputation (ISV pattern).

### 3.4 IP warmup

General rules:
- Re-warm any IP that hasn't sent in more than **30 days**.
- The slower the better.
- Start with the most engaged segments.
- If reputation blocks rise, hold volume for several days and keep sending; don't stop.
- Transactional streams can't be strictly scheduled, so migrate them by splitting traffic gradually from the old provider.

**Manual schedule: SendGrid Generic IP Warm Up Schedule PDF** (assumes a 1M/day target):

| Day | Daily volume | Day | Daily volume | Day | Daily volume |
|---|---|---|---|---|---|
| 1 | 50 | 8 | 16,000 | 15 | 200,000 |
| 2 | 100 | 9 | 25,000 | 16 | 275,000 |
| 3 | 500 | 10 | 35,000 | 17 | 375,000 |
| 4 | 1,000 | 11 | 50,000 | 18 | 500,000 |
| 5 | 2,000 | 12 | 75,000 | 19 | 650,000 |
| 6 | 4,000 | 13 | 100,000 | 20 | 825,000 |
| 7 | 8,000 | 14 | 150,000 | 21 | 1,000,000 |

Pro tips from the PDF:
- Send most-engaged to least-engaged.
- Schedules vary with list age, hygiene, complaints, engagement, content, and domain mix.
- Following the schedule "does not guarantee success."
- If metrics underperform, keep the previous day's volume.

**Automated IP Warmup:**
- Enable under Settings > IP Addresses > Edit > "Use Automated IP warmup," or via the IP Warmup API: `POST /v3/ips/warmup`, `GET /v3/ips/warmup`, `DELETE /v3/ips/warmup/{ip}`.
- SendGrid throttles the IP **per hour**. Overflow goes to other available IPs on the account, which can include other warming IPs with capacity.
- If no other IP is available, quick retries follow, then about every 15 min, with expiry at **72 hours**.
- After day 41 the IP is removed from warmup.

Automated hourly limits by day:

| Days | Hourly limit |
|---|---|
| 0-6 | 20, 28, 39, 55, 77, 108, 151 |
| 7-13 | 211, 295, 413, 579, 810, 1,000, 1,587 |
| 14-20 | 2,222, 3,111, 4,356, 6,098, 8,583, 11,953, 16,734 |
| 21-27 | 23,427, 32,798, 45,917, 64,284, 89,998, 125,997, 176,395 |
| 28-34 | 246,953, 345,735, 484,029, 677,640, 948,696, 1,328,175, 1,859,444 |
| 35-41 | 2,603,222, 3,644,511, 5,102,316, 7,143,242, 10,000,539, 14,000,754, 19,601,056 |

Support best practice:
- Have **at least one already-warm dedicated IP** on the account before using automated warmup. Otherwise mail beyond the hourly cap sits in retry and expires at 72 h.
- Use internal or most-recent-signup recipients first.
- A misconfigured automated warmup is a listed cause of deferrals. The status reads "Deferred (no IPs are available for this account)," which is common on subusers.

CONFLICT (overflow to shared pools):
- The **Twilio Email** warmup doc (twilio.com/docs/email/...) says overflow goes to other IPs, and "if none are available, messages overflow to shared Twilio IP pools with volume limits."
- A Twilio blog says automated warmup splits "daily volume between your new IPs and our shared IP Pools."
- The **SendGrid** warmup doc and the support article say overflow goes only to other IPs on the account, otherwise retry, then expire at 72 h.
- Treat SendGrid behavior as **no shared-pool overflow** unless confirmed internally.

Ultra-high-volume senders: follow a manual schedule or engage Expert Services for a custom plan (Twilio blog).

### 3.5 Reverse DNS (rDNS / PTR)
- Available for dedicated IPs only.
- SendGrid provides an **A record** (e.g., `o1.ptr####.yourdomain.com` -> IP). After it is verified, SendGrid publishes the PTR.
- The PTR must forward-confirm, meaning the A record resolves back to the same IP. Gmail requires this (4.7.23 / 5.7.25).
- Yahoo wants "meaningful, non-generic" PTRs.
- Support tip: verify with `dig -x <IP>` and `dig A <ptr-hostname>`, then allow 24-48 h for propagation.

Sources:
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/dedicated-ip-addresses
- https://support.sendgrid.com/hc/en-us/articles/17326626295579-Understanding-Shared-IP-Pools-for-SendGrid-Trial-Essentials-Plans
- https://www.twilio.com/docs/email/concepts/reputation/shared-ip-addresses (Twilio Email; contrast only)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/ip-pools
- https://www.twilio.com/docs/sendgrid/api-reference/ip-pools
- https://www.twilio.com/docs/sendgrid/concepts/reputation/warm-up-ip-addresses
- https://www.twilio.com/docs/email/concepts/reputation/warm-up-ip-addresses (Twilio Email; contrast only)
- https://docs-resources.prod.twilio.com/documents/Generic_IP_Warmup_Schedule.pdf
- https://www.twilio.com/docs/sendgrid/api-reference/ip-warmup
- https://support.sendgrid.com/hc/en-us/articles/20426771291291-Best-Practices-for-Automated-IP-Warmup
- https://www.twilio.com/en-us/blog/insights/ip-warm-up-for-email-deliverability
- https://www.twilio.com/docs/sendgrid/api-reference/reverse-dns
- https://www.twilio.com/docs/sendgrid/glossary/email-reputation-score

---

## 4. SendGrid Engagement Quality (SEQ) score

**What it is:**
- A composite deliverability score that correlates with data quality and how "wanted" the mail is. It focuses on engagement-related mailbox-provider feedback.
- SEQ API went GA **Aug 21, 2023** (changelog).

**Scale:**
- The overall score and each of the 5 metrics run **1 (worst) to 5 (best)**.
- The 1-5 band maps to an internal weighted score that SendGrid doesn't expose.
- Each account and each subuser has its own score.

**Eligibility:**
- Available on all plans, including free.
- Requires **open tracking enabled** and **at least 1,000 messages sent in the previous 30 days**. Otherwise `score` and `metrics` are omitted.
- Scores are stored for at most **90 days**.
- **Not accurate for EU regional subusers** because of data residency.

**The five metrics:**

| Metric (API field) | Calculation | Improve by |
|---|---|---|
| Engagement recency (`engagement_recency`) | Of unique recipients sent to in the past **30 days**, the share who opened or clicked in the past **90 days**. Apple machine opens excluded | Graduated sunset: reduce frequency after **1 month** unengaged, further after **3 months**, re-engagement campaign at **6 months**, remove if no response. Double opt-in, the "gold standard." Set expectations at signup |
| Unique open rate (`open_rate`) | Unique opens / delivered over the last **7 and 30 days** for your **top 5 mailbox providers**; the **lowest** value is used. Machine opens, blocks, and bounces excluded | Dynamic lifecycle; A/B tests; stop marketing to people inactive **3-6 months**; separate marketing and transactional via subusers; at a weak MBP, send only to the recently engaged for a few weeks |
| Bounce rate (`bounce_rate`) | Permanent bounces to non-existent addresses / attempted, over **7 and 30 days**; the **highest** value is used | Confirmed opt-in, Email Address Validation at signup, sunsetting before addresses die |
| Bounce classification (`bounce_classification`) | Counts only **Reputation** and **Content** classified bounces/blocks | Sunset; validate before adding to the lifecycle; avoid third-party sends; A/B test content; check blocklists; use Deliverability Insights / Event Webhook by MBP |
| Spam rate (`spam_rate`) | Recent spam complaints over a **7-day** window | Explicit opt-in and brand recognition; frequency matched to engagement; state cadence at opt-in; frequency preferences |

FLAG: The doc says "the lowest rate of these three measures" for open rate, but it describes 2 windows across 5 MBPs. The wording is internally inconsistent; quote the doc's intent ("lowest of the measured rates").

**API:**
- Account scores: `GET https://api.sendgrid.com/v3/engagementquality/scores?from=YYYY-MM-DD&to=YYYY-MM-DD`.
- Subusers / reseller customer accounts: `GET /v3/engagementquality/subusers/scores?date=YYYY-MM-DD`, with optional `limit` and `after_key` for pagination.
- EU base `https://api.eu.sendgrid.com` exists but EU scores are unreliable.
- Responses:
  - **200** with a `result[]` array of `{user_id, username, date, score, metrics{engagement_recency, open_rate, bounce_classification, bounce_rate, spam_rate}}`.
  - **202** when scores aren't computed yet. Calculation is asynchronous, so retry later.

**Uses:**
- Triage which lever to pull. Example: overall 4 with engagement recency 4 means tighten targeting.
- Group subusers into IP Pools.
- Find underperforming subusers at ISV scale.
- For a customized plan, SendGrid points to its "Email Deliverability consultants."

Sources:
- https://www.twilio.com/docs/sendgrid/api-reference/sendgrid-engagement-quality-api
- https://www.twilio.com/docs/sendgrid/api-reference/sendgrid-engagement-quality-api/get-engagement-quality-scores
- https://www.twilio.com/docs/sendgrid/api-reference/sendgrid-engagement-quality-api/get-subusers-engagement-quality-scores
- https://www.twilio.com/en-us/changelog/SEQ

---

## 5. Bounces, blocks, deferrals, drops

### 5.1 Vocabulary (SendGrid event model)

| Term | Event | Meaning | Suppressed? |
|---|---|---|---|
| **Delivered** | `delivered` | Receiving server accepted (250). It may still go to spam or be silently dropped | — |
| **Deferred** | `deferred` | Temporary 4xx; SendGrid retries; `attempt` count included | No (retrying) |
| **Bounce (hard)** | `bounce`, `"type":"bounce"` | Permanent rejection, usually an invalid address | **Yes**, added to the Bounces list; future sends **dropped** |
| **Block (soft)** | `bounce`, `"type":"blocked"` | Rejected for reasons other than a bad address (reputation, content, policy), or deferred for the full 72 h | Recorded on the **Blocks** list, but **not suppressed**: "Email sent to addresses on your block list will not have their mail suppressed; a block is not considered a bounce" |
| **Dropped** | `dropped` | SendGrid did not attempt delivery: suppression lists (bounce, unsubscribe, spam report, invalid), invalid SMTPAPI header, etc. | — |
| **Spam report** | `spamreport` | FBL complaint | **Yes**, Spam Reports list |

**Synchronous vs asynchronous bounces:**
- Synchronous bounces happen in the SMTP conversation. Most big MBPs only generate synchronous bounces.
- Asynchronous bounces arrive as a DSN/NDR after acceptance, so a message can have both `delivered` and `bounce` events. Message ID and IP may be missing. These are more common at B2B and corporate domains.

### 5.2 The seven bounce/block classifications
API values: `Invalid Address`, `Technical Failure`, `Content`, `Reputation`, `Frequency or Volume Too High`, `Mailbox Unavailable`, `Unclassified`. They appear in the Event Webhook `bounce_classification` field.

Endpoints:
- `GET /v3/suppression/bounces/classifications` for totals.
- `GET /v3/suppression/bounces/classifications/{classification}` for a daily series; CSV is available via `Accept: text/csv`.

| Class | What it means | Key actions and numbers |
|---|---|---|
| **Invalid Address** | Bad syntax or non-existent mailbox (hard bounce). Valid addresses can die when MBPs purge inactive mailboxes | Keep hard bounces **<5%** of attempted. CAPTCHA on forms, Email Validation, never buy/rent/scrape, confirmed opt-in, engagement-based sunsetting. First identify *when* it started |
| **Technical** | DNS, authentication, network, dropped connections, MBP outages; often unclear which side is at fault | Verify DKIM/SPF/MX/rDNS; confirm SPF/DKIM/DMARC pass; use an authenticated From domain. A short spike at one MBP needs no action; days or weeks means re-check DNS. More common outside the "Big 4" (Gmail, Hotmail, Yahoo/AOL, iCloud) |
| **Content** | MBP thinks the content is spam, malicious, or untrustworthy | Avoid generic shorteners (bit.ly); brand all links; vouch for every linked domain. Size limits: **Gmail 25 MB, Hotmail 10 MB, some legacy providers 2 MB**; trim if regularly **>5 MB**. Test without attachments. **At least 2 sentences of text per image.** "Fiddling with subject lines and new templates is almost never the answer" |
| **Reputation** | Domain or IP reputation issues, driven by engagement and behavior | Spam rate **>0.1%** at any MBP means investigate. Temporarily tighten sunsetting (e.g., 6 -> 5 or 4 months). Hard bounces **>5%** means fix acquisition; avoid social-login opt-ins. Warm over several weeks; if blocks rise in warmup, hold volume several days. Unique opens **<5%** is "extremely problematic." Reduce frequency |
| **Frequency/Volume Too High** | MBP unable or unwilling to accept the volume or rate; can be temporary, or permanent if far over limits | Identify the single MBP; reduce hourly/daily volume there; spread sends (e.g., 4 smaller sends instead of one 1 pm blast); then the Reputation steps |
| **Mailbox Unavailable** | Mailbox exists but is full, deactivated, temporarily disabled, or suspended | **SendGrid does not auto-suppress.** Suppress after **3-5** such rejections (expert guidance) via Event Webhook / Email Activity |
| **Unclassified** | Ambiguous responses (e.g., "550 There was a problem") | Read the raw response string; the category is shrinking |

**Email Insights > Delivery Errors** shows classification trends by domain and IP. A "View Logs" link drills into Email Logs (30-day message history).

### 5.3 Deferrals and the 72-hour retry window
- On a 4xx response, SendGrid retries for **up to 72 hours from the first deferral**, using **exponential backoff**. The warmup docs describe "quick retries, then approximately every 15 minutes."
- If the message is still deferred at 72 h, the event becomes `blocked` and the address goes on the **Block** list (not suppressed).
- Causes:
  - Busy receiving server
  - Reputation throttling
  - Hourly/daily rate limits
  - Misconfigured automated warmup
  - Transient DNS or network faults
  - Cold IP
  - Full mailbox
- "All senders receive deferrals." Judge impact by **end-to-end time** (`delivered` minus `processed` timestamp): many deferrals with low end-to-end time means low impact.
- Gmail/Yahoo-era note: non-compliant mail is deferred first, and post-Nov 2025 deferrals can become permanent rejections. Persistent 4.7.x responses at Gmail are a leading indicator.

### 5.4 Common SMTP codes (SendGrid SMTP errors page plus MBP docs)
- **2xx** success. **4xx** temporary, treated as a deferral and retried up to 72 h. **5xx** permanent, generally not retried.

| Code | Typical text | Meaning / action |
|---|---|---|
| 250 | Queued mail for delivery | Accepted |
| 403 | You are not authorized to send from that email address | From doesn't match a verified Sender Identity (SendGrid-side) |
| 421 | Message from (x.x.x.x) temporarily deferred | Recipient policy: too many messages or connections too fast. Retried up to 72 h; send less to that domain. Gmail `421 4.7.23` = PTR problem; `421 4.7.28` = rate limit |
| 450 | too frequent connects ... try again later | Volume deferral; reduce volume to that domain |
| 451 | Temporary local problem - please try later | Usually a far-end server error; retried. (`451 Authentication failed: Maximum credits exceeded` is a SendGrid credit limit; contact Support) |
| 452 | Too many recipients received this hour (throttled) | Throttle/storage deferral |
| 550 | e.g. `550 5.1.1 The email account that you tried to reach does not exist` | Permanent. 5.1.1 = invalid mailbox (hard bounce). `550 5.7.26` Gmail unauthenticated/DMARC; `550 5.7.515` Outlook.com authentication level; `550 Unauthenticated Senders Not Allowed` = SMTP AUTH missing to smtp.sendgrid.net |
| 521 | 5.2.1 (DMARC) ... failed DMARC Evaluation | DMARC policy reject; logged as a Block |
| 554 | ERROR: Mail refused | Generic refusal; read the human-readable portion |
| Other | Delayed Bounce - Unable to Parse Server Reason | Receiving server returned a blank reason |

FLAG: Enhanced status codes (x.y.z) matter more than the 3-digit code. Example: Gmail sends `421-4.7.0` and `550-5.7.1` variants for reputation. Train readers to read the full string.

Sources:
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/bounce-and-block-classifications
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/event
- https://www.twilio.com/docs/sendgrid/api-reference/bounces-api/retrieve-bounces-by-specific-classification
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-insights/delivery-errors
- https://www.twilio.com/docs/glossary/bounces
- https://www.twilio.com/docs/sendgrid/concepts/deliverability/deferrals
- https://www.twilio.com/docs/sendgrid/glossary/deferrals
- https://support.sendgrid.com/hc/en-us/articles/360041316874-Troubleshooting-Email-Delivery-Deferrals-and-Server-Retry-Delays
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/smtp-errors-and-troubleshooting
- https://www.twilio.com/docs/sendgrid/api-reference/bounces-api/retrieve-all-bounces

---

## 6. List hygiene, acquisition, and monitoring

### 6.1 Acquisition and consent quality
- **Double / confirmed opt-in** is recommended throughout SendGrid docs ("gold standard" in SEQ). It confirms that the address is valid and owned and that the person is interested.
- **CAPTCHA** on every signup form stops bot-submitted pristine traps and typo floods.
- **Purchased, rented, or scraped lists** are prohibited by the Email Policy. They cause high Invalid Address rates and pristine-trap hits, and lead to suspension.
- **Social-login opt-ins** often yield old or unused addresses; SendGrid advises avoiding them.
- **Set expectations** at signup on content and cadence, and consider letting subscribers pick frequency.
- **Allowlist ask:** ask subscribers to add the From address to their contacts (support article).

### 6.2 Sunsetting and re-engagement
- Twilio's reputation doc: "No one-size-fits-all sunset policy exists." Reduce sending to non-openers and non-clickers after a set period, then remove them.
- Concrete windows found in SendGrid sources:
  - **SEQ doc:** reduce after 1 month unengaged, reduce further after 3 months, re-engagement at 6 months, then remove. Also "stop sending marketing emails to customers who haven't engaged in the last three to six months."
  - **Bounce classification doc:** when reputation blocks rise, tighten from 6 to 5 or 4 months.
  - **Gmail spam-complaint support article:** stop after "a few weeks to 3 months, depending on your sending frequency."
  - **Spam traps glossary:** identify contacts with no opens in more than 6 months, send one last confirmation, then delete. Lists with a year or more between sends are high risk.
  - **Microsoft page:** recipients unengaged for more than 6 months cause reputation issues at Microsoft.
- CONFLICT: These windows range from "a few weeks" to 6 months. Frame them as frequency-dependent: high-frequency senders sunset sooner.
- **Reconfirmation:** The Email Policy requires obtaining affirmative consent **again** after an "extended period of non-engagement." The period is not quantified. FLAG: no number is given.
- **Machine opens:** Under Apple MPP, opens inflate engagement. Base sunset logic on non-machine opens (`sg_machine_open=false`), clicks, and site/app activity.

### 6.3 Spam traps (SendGrid glossary)
- Addresses with no active owner, run by MBPs, filtering companies, and blocklist operators. They never engage. One hit can block all mail from your IPs.
- **Pristine (honeypot):** never signed up. They reach lists through purchased, rented, or scraped lists or bots on unsecured forms. Most severe.
- **Recycled:** formerly real, abandoned, then repurposed. They signal missing sunset and hygiene.
- **Typo:** e.g., `gmall.com`, `yaho.com`. They signal collection problems. Email Validation's `suggestion` field catches these.
- Avoidance:
  - No non-opted-in lists.
  - Double opt-in.
  - Verify spelling for single or notified opt-in.
  - Purge contacts not mailed in a year or more.
  - Segment out contacts with no opens in more than 6 months.

### 6.4 Email Address Validation API (SendGrid)
- Availability: Pro and higher (separate validation API key). FLAG: confirm current plan eligibility and pricing.
- Accounts in **Warned** review state lose access (support article).
- **Real-time:**
  - `POST /v3/validations/email`, one address per call, rate limit **7 requests/second**.
  - Call from the backend only, never client-side JS (the key would leak).
  - Don't block form submission on it.
  - Optional `source` parameter for tracking.
- **Bulk:** upload a CSV via a bulk job (`/v3/validations/email/jobs`). Results are emailed as CSV.
- **Response fields:**
  - `verdict`: Valid / Risky / Invalid.
  - `score`: 0-1 likelihood of being valid. Role addresses (admin@) and disposable domains (mailinator) both return **Risky at 0.5**. Example policy: send only at 0.8 or above but allow disposables.
  - `checks`: `has_valid_address_syntax`, `has_mx_or_a_record`, `is_suspected_disposable_address`, `is_suspected_role_address`, `has_known_bounces` (bounced previously on SendGrid), `has_suspected_bounces` (ML).
  - `suggestion`: typo-corrected domain, e.g. gmial.com -> gmail.com.
- Calibrated for **low false negatives**, so it rarely calls a real address invalid.
- The dashboard shows the last **30 days** of real-time results, with CSV export.

### 6.5 In-app monitoring
- **Deliverability Insights** (Stats > Deliverability Insights):
  - Tabs: Overview, Mailbox Providers, Bounced & Blocked, Spam & Unsubscribes.
  - Metrics: Processed, Delivered %, Bounce & Blocked %, Unique Opens.
  - Data lags up to **48 h** behind real time; use the Event Webhook for real time.
  - "Delivered" does not equal inbox. Accepted mail can go to spam, a tab, or be silently deleted, and that cannot be detected.
- **Email Insights** (newer, near real-time):
  - Found at Stats > Email Insights, and in the Twilio Console at Monitor > Insights > Email.
  - Tabs: Overview, Delivery Errors, Audience Health.
  - Aggregate history starts **Aug 20, 2026** and is building toward 13 months.
  - Pairs with **Email Logs** (30-day message-level history) via "View Logs."
  - Audience Health has an "Exclude machine opens" filter; machine opens are included by default.
  - FLAG: Deliverability Insights and Email Insights now coexist. Check whether Deliverability Insights is being deprecated before the booklet ships.
- **Expert Insights** report:
  - Periodic report comparing Gmail, Microsoft (hotmail/outlook/live/msn), Yahoo (yahoo/ymail), AOL (aol/aim), "Other," and "All" as the baseline.
  - "Leakage" = bounced + blocked.
- **Reputation %** in the dashboard sidebar; on shared plans it drives sending limits.
- **Event Webhook:** `bounce_classification`, `sg_machine_open`, `deferred.attempt`, `reason`/`response` strings.

### 6.6 Mailbox provider tools
- **Google Postmaster Tools:** spam rate (daily), authentication, encryption, delivery errors, Compliance status (v2), and an FBL via `Feedback-ID` (gmail.com only). See 1.1 for the v2 reputation-dashboard removal.
- **Microsoft SNDS:** IP-level data and color-coded reputation by date, based on consumer-domain traffic.
- **Microsoft JMRP:** free complaint feedback, starting in as little as 72 h.
- **Yahoo Sender Hub / CFL:** DKIM-keyed complaint FBL. SendGrid is enrolled via double DKIM signing.
- **Who contacts MBPs:**
  - SendGrid Support **does not** contact Gmail, Yahoo, or Microsoft on a customer's behalf.
  - Dedicated-IP customers can use the MBPs' sender support forms themselves: Google, Microsoft (needs a Microsoft account email), Yahoo/AOL, iCloud.
  - Shared-pool customers go through SendGrid Support.
  - **Expert Services** works directly with providers (paid).

Sources:
- https://www.twilio.com/docs/sendgrid/glossary/spam-traps
- https://www.twilio.com/docs/sendgrid/concepts/reputation/establish-maintain-reputation
- https://support.sendgrid.com/hc/en-us/articles/360041790653-Monitoring-Gmail-Spam-Complaints-and-Throttling-in-SendGrid
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/email-address-validation/real-time-email-address-validation-overview
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/email-address-validation/bulk-email-address-validation-overview
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/deliverability-insights
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-insights
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-insights/audience-health
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/interpreting-expert-insights
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights
- https://support.sendgrid.com/hc/en-us/articles/26308245378331-Contacting-Service-Providers-to-address-Deliverability-issues
- https://support.sendgrid.com/hc/en-us/articles/360041790293-Understanding-Twilio-SendGrid-Account-Review-and-Deactivation-States

---

## 7. Content

**Image/text ratio:**
- SendGrid support article: "at least **40%** of your email content be composed of words."
- Bounce classification doc: "at least **two sentences of text per image**."
- Avoid image-only mail, even images containing text.
- CONFLICT (soft): Industry rules of thumb (60/40 or 80/20 text:image) differ from SendGrid's "40% words minimum." Use SendGrid's numbers in the booklet.

**Spammy signals (support article):**
- Prominent "Money"/"$$$" in the subject.
- Red text.
- Misleading "Re:"/"Fwd:" subjects, deceptive display names, and emoji imitating verification badges. These are Gmail top-10 issues.

**Link shorteners and URL reputation:**
- Generic public shorteners (bit.ly, etc.) are a Content-block cause. Use only shorteners **owned by your organization**.
- **Link Branding** (CNAME, e.g. `url1234.example.com`) rewrites tracked links onto your domain and is used for List-Unsubscribe URLs. Mismatched or untrusted link domains hurt reputation.
- SendGrid monitors domain blocklists, **SURBL** among others. A linked domain listed on SURBL (compromised, phishing, malware, redirects) can **trigger account suspension even if it's your own domain**.
  - Remediation: check SURBL lookup, clean the site, request delisting.
  - Audit template links regularly and verify third-party linked domains.

**Message size:** Gmail 25 MB, Hotmail 10 MB, some providers 2 MB; trim if over 5 MB. See 5.2.

**Engagement beats tweaks.** "Fiddling with subject lines and new templates is almost never the answer." Content changes should be A/B tested against engagement.

**Apple Mail Privacy Protection (MPP):**
- Launched with iOS 15, iPadOS 15, watchOS 8, and macOS 12 Monterey (Sept 2021).
- Only in the Apple Mail app, but it affects any mailbox read there, including Gmail accounts.
- Apple prefetches and caches images, including the tracking pixel, whether or not the user reads the mail. Effects:
  1. Machine and human opens are indistinguishable.
  2. Unique opens are inflated.
  3. IP and user agent are anonymized, and repeat opens served from cache are invisible.
- **SendGrid's Apple Open Indicator** is the `sg_machine_open` boolean on every open event. It is `true` for suspected MPP opens. Even a real human open in Apple Mail by an MPP user returns `true`, by design, to honor privacy.
- Exclusions: SEQ excludes machine opens from engagement recency and open rate. Email Insights can exclude them via a filter.
- Troubleshooting: If `sg_machine_open` is never true, check SSL click tracking through a proxy/CDN that strips the originating IP (`X-Forwarded-For` must be passed) or a Link Branding misconfiguration.
- Sender guidance: rely on opens only where `sg_machine_open=false`; weight clicks (intentional, lower volume) and conversions.

Sources:
- https://support.sendgrid.com/hc/en-us/articles/360041317534-Preventing-Email-Spam-Filters-and-Content-Flagging-in-SendGrid
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/bounce-and-block-classifications
- https://support.sendgrid.com/hc/en-us/articles/41053477783835-Why-was-my-SendGrid-Account-Suspended-Due-to-a-SURBL-Domain-Listing
- https://www.twilio.com/en-us/blog/insights/gmail-top-10-sender-issues
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/understanding-apple-mail-privacy-protection-and-open-events
- https://support.sendgrid.com/hc/en-us/articles/4452853929115-Apple-Devices-not-Triggering-sg-machine-open
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights/apple

---

## 8. Compliance

### 8.1 Twilio SendGrid Email Policy (aligned with the Twilio AUP)

**Consent:**
- **Affirmative consent** is required for all email **except transactional**.
- Transactional means non-marketing mail about an action or transaction the recipient took or agreed to, plus updates about it.

**Affirmative consent requirements (glossary plus opt-in article):**
1. The recipient must be offered the **choice to provide or withhold** consent **before** receiving email.
2. Sender identification must be given at collection and maintained throughout.
3. Disclose how the address will be used and the subject matter.
4. Explain how to withdraw at any time.
5. Consent is **not transferable** and is limited to the subject matter consented to.
6. No blanket or third-party consent: none from purchased lists, lead generators, or affiliates. "You need to be the one who got the consent."
7. **Retain proof of consent** until it is withdrawn.
8. **Reconfirm** after an extended period of non-engagement.

**Prohibited actions:**
- Unsolicited bulk email.
- Mailing addresses harvested from the internet or social media, or generic aliases (info@, webmaster@), without prior consent.
- Using third-party addresses or domains without authorization.
- Tracking pixels or cookies before legally required consent.
- Purchased or rented lists.
- Filter evasion, including **snowshoeing** (spreading across domains or IPs to dilute metrics) and **waterfalling** (cycling an illicit list through ESPs to scrub bounces before using a good ESP).
- Falsified headers, subject, or transmission path.

**Prohibited content regardless of consent:**
- Pornography.
- Escort or mail-order-spouse services.
- Unapproved health claims.
- Prescription drug advertising that cannot legally be sold over-the-counter.
- Phishing, chain letters, pyramid schemes, malware.
- Illegal or harmful content, including confirmed criminal misinformation.

**Age gating:**
- Alcohol, firearms, gambling, tobacco, cannabis, and other adult content requires verifying legal age before consent.
- Provide proof on Twilio's written request.

**Performance risks that can be violations (case-by-case):**
- Complaints from third parties such as MBPs or law enforcement.
- An "unreasonable number" of recipient complaints.
- Excessive blocklistings, or listings that take unreasonably long to resolve.

**ISVs:** Responsible for their End Users' compliance.

### 8.2 Account review and suspension

**What triggers review:**
- Twilio docs say only "apparent abnormal activity." **No numeric bounce or spam thresholds are published.**
- FLAG: Any "X% spam rate triggers suspension" figure circulating internally is not in public docs.
- Documented triggers in support articles:
  - New-signup vetting (questions emailed within a few hours)
  - Billing delinquency
  - SURBL or other blocklisted domains in content
  - Purchased lists ("can result in your account getting suspended")
  - Spam complaints from MBPs or recipients
  - Excessive blocklistings
- Abuse reports go to `abuse@sendgrid.com` with full headers.

**Review states:**

| State | Sending | Details |
|---|---|---|
| **Warned** | Full sending | Respond or risk suspension |
| **Suspended** | Mail accepted and **queued up to 72 h**, then expires | Previously delivered mail's tracking and redirects still work. Billing continues |
| **Deactivated** | No mail accepted; queued mail deleted | Tracking links disabled. Parent "log in as" blocked, but subusers can still log in directly. Billing continues |
| **Banned** | No UI/API access | Dedicated IPs removed; subusers can't send. Auto-renew stops, but current-month overages and contact storage are still charged |

- **Fastest path to reactivation:** reply directly to the review ticket email. Contacting Support separately "may delay reactivation." Support usually cannot reactivate.
- CONFLICT (Warned state):
  - The docs page (modified 2025-09-25) says Warned accounts "can still upgrade their usage plan, or create new subusers."
  - The support article says Warned accounts **cannot** access the Email Address Validation API and that "subuser creation or plan downgrade will be blocked."
  - Treat the support article as more specific: no subuser creation, no downgrade, no validation API.

### 8.3 CAN-SPAM (US)
- Applies to **all commercial email**, including B2B. There is no bulk-only exemption.
- **Requirements (FTC):**
  1. Accurate header and routing information.
  2. Non-deceptive subject lines.
  3. Identify the message as an ad (flexible format).
  4. A **valid physical postal address**: street address, USPS P.O. box, or registered private mailbox.
  5. A clear opt-out explanation. A preference menu must include an "all marketing" opt-out.
  6. Honor opt-outs within **10 business days**. The mechanism must work for **at least 30 days** after sending. No fees, no data beyond the email address, and no more than a reply or a single web page.
  7. Don't sell or transfer opted-out addresses, except to a compliance vendor.
  8. You **can't contract away** liability. Both the brand and the sender can be liable.
- **Primary purpose test:**
  - Commercial content means all rules apply.
  - Transactional/relationship messages (5 categories: transaction confirmation; warranty, recall, or safety; account changes or balances; employment or benefits; delivery of goods or services) only need non-misleading routing.
  - Mixed messages are commercial if the subject implies an ad or the transactional content isn't mainly at the beginning.
- **Penalty:** up to **$53,088 per violating email**, the inflation-adjusted figure effective **Jan 17, 2025** (16 CFR 1.98; 2024 was $51,744).
  - CONFLICT / FLAG: The FTC compliance guide shows $53,088 labeled "Edited January 2024." The Federal Register says $53,088 took effect Jan 2025. A 2026 adjustment may exist (eCFR Oct 2026 version), so verify the current figure before print.
- CAN-SPAM is **opt-out**: mail is allowed until the recipient opts out. SendGrid's Email Policy and MBP rules are stricter (opt-in). Twilio calls the law the "bare minimum."

### 8.4 CASL (Canada, in force July 1, 2014)
- Covers commercial electronic messages (CEMs) to recipients in Canada, regardless of where the sender is.
- **Opt-in regime:** consent is required **before** the first CEM.
- **Express consent** doesn't expire, though it can be withdrawn.
- **Implied consent** windows:
  - **2 years** after a purchase, lease, contract, or business opportunity.
  - **6 months** after an inquiry or application.
  - Abandoned carts don't count as purchases but may count as inquiries.
- Messages must identify the sender, include contact info, and include an unsubscribe mechanism.
- Unsubscribe must be processed within **10 business days**, and the mechanism must stay valid for at least **60 days**.
- Strict record-keeping of opt-in proof (Twilio glossary).
- **Penalties:** up to **C$1M per violation for individuals and C$10M for businesses** (administrative monetary penalties).

### 8.5 GDPR (EU, effective May 25, 2018)
- Consent must be obtained **and documented**, kept current, and as easy to withdraw as to give.
- Data minimization: if the email address suffices, store nothing else.
- Privacy by design and by default.
- Data-subject rights: access, rectification, erasure (in some cases), and portability (machine-readable).
- **Roles:** the sender is the **controller**; SendGrid is the **processor**.
- Tracking pixels may require consent under ePrivacy/GDPR. The Twilio Email Policy explicitly prohibits pre-consent tracking where law requires consent.
- Penalties: the Twilio glossary gives no figures. GDPR's maximum is up to €20M or 4% of global annual turnover, whichever is higher (general knowledge; not from Twilio sources).
- **EU data residency:** EU-pinned subusers use `api.eu.sendgrid.com` and need EU dedicated IPs. SEQ is unreliable for them.
- FLAG (dated): The Twilio GDPR glossary says Twilio is "Privacy Shield certified." EU-US Privacy Shield was invalidated in July 2020 (Schrems II). The successor is the EU-US Data Privacy Framework (2023). Don't repeat the Privacy Shield line.

### 8.6 Other laws
- The Twilio blog lists **CCPA** (California) among the key laws.
- FLAG: not researched in depth in this pass.

Sources:
- https://support.sendgrid.com/hc/en-us/articles/4404316003483-Email-Prohibited-Content-Types-and-Uses
- https://support.sendgrid.com/hc/en-us/articles/4404315959835-Email-Opt-in-and-Opt-out-Requirements
- https://www.twilio.com/docs/sendgrid/glossary/affirmative-consent
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/account-under-review
- https://support.sendgrid.com/hc/en-us/articles/360041790293-Understanding-Twilio-SendGrid-Account-Review-and-Deactivation-States
- https://support.sendgrid.com/hc/en-us/articles/8830363760411-How-to-Report-Spam-Sent-by-a-SendGrid-Customer
- https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business
- https://www.federalregister.gov/documents/2025/01/17/2025-01361/adjustments-to-civil-penalty-amounts
- https://www.ecfr.gov/current/title-16/chapter-I/subchapter-A/part-1/subpart-L
- https://www.twilio.com/docs/sendgrid/glossary/can-spam
- https://www.twilio.com/docs/sendgrid/glossary/casl
- https://crtc.gc.ca/eng/com500/guide.htm
- https://crtc.gc.ca/eng/com500/faq500.htm
- https://ised-isde.canada.ca/site/canada-anti-spam-legislation/en/getting-consent-send-email
- https://www.twilio.com/docs/sendgrid/glossary/gdpr
- https://www.twilio.com/en-us/blog/insights/10-tips-to-keep-email-out-of-the-spam-folder
- https://support.sendgrid.com/hc/en-us/articles/360041790453-Best-Practices-for-Improving-SendGrid-Email-Deliverability-Rates

---

## 9. SendGrid deliverability services (Expert Services / Professional Services)

**Today:**
- Expert Services is a paid "premium offering" delivered as **Twilio Professional Services**.
- It consists of experienced delivery consultants with industry connections who "work directly with recipient service providers," which standard Support does not do.
- It builds custom warmup plans for ultra-high-volume senders.
- The SEQ docs also refer to "Email Deliverability consultants."

**Package catalog (Apr 2, 2019 press release):**
- **Implementation:**
  - Email Bootcamp (webinar)
  - Email Implementation (dedicated expert for account architecture and setup)
  - Email Implementation & Strategy
- **One-time:**
  - Expert Analysis (advanced report plus one consult)
  - Expert Consultation (in-depth analysis and recommendations)
  - Expert Optimization (**90-day** partnership)
- **Ongoing:**
  - Expert Insights (monthly health report)
  - Expert on Demand (monthly report and call, plus up to **4** in-depth consults per year)
  - Expert Partnership
  - Enterprise Expert Partnership (strategic projects, proactive monitoring, fast technical support)
- **Claim:** Expert Services customers averaged **97% deliverability vs an 85% industry average** (Return Path stat that 15% of email never reaches the inbox).

FLAG (dated):
- The package names and the 97%/85% claim are from **2019**. The old pricing URL (sendgrid.com/solutions/expert-services) is legacy.
- Current packaging is under Twilio Professional Services. Confirm current SKUs, pricing, and whether the "Expert Insights" report (see `interpreting-expert-insights` doc) is still sold.
- The booklet should describe the service generically and defer SKUs to the internal catalog.

**How this maps to the consultant role:**
- Typical engagements: warmup plans, IP allocation and pool design, subuser stream separation, DMARC rollout to enforcement, MBP escalations, sunset and re-engagement design, SEQ-driven remediation, and post-block recovery plans.

Sources:
- https://support.sendgrid.com/hc/en-us/articles/26308245378331-Contacting-Service-Providers-to-address-Deliverability-issues
- https://www.twilio.com/en-us/press/releases/twilio-sendgrid-introduces-new-expert-service-offerings-developers-and-marketers
- https://www.twilio.com/en-us/blog/insights/ip-warm-up-for-email-deliverability
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/interpreting-expert-insights

---

## 10. Consolidated FLAG / CONFLICT register

1. **CONFLICT: Warmup overflow.** The Twilio Email doc and a Twilio blog say overflow goes to shared pools; the SendGrid doc and support article say retry, then expire at 72 h. Treat SendGrid as no shared overflow.
2. **CONFLICT: Microsoft bounce code.** The Twilio doc says `550 5.7.15`; Microsoft says `550 5.7.515`. Use 5.7.515.
3. **CONFLICT: Microsoft FBL.** The Twilio overview says Microsoft has none; the same page and the Microsoft subpage describe JMRP.
4. **CONFLICT: Microsoft junk-vs-reject.** Microsoft's post contains both. The Apr 29, 2025 update (reject) governs.
5. **CONFLICT: Google "SPF and DKIM at any volume."** Twilio says both; Google says SPF **or** DKIM for all senders and both for bulk senders.
6. **FLAG: Gmail code 5.7.40** in the Twilio Google page is not in Google's published list (4.7.32 / 5.7.26).
7. **FLAG: GPT v2** removed IP and domain reputation dashboards. The Twilio Google page still lists them.
8. **CONFLICT: BIMI tag usage.** The SendGrid article swaps `l=` and `a=`. **FLAG:** the "only Entrust and DigiCert" and VMC-only claims are dated; CMC has existed since Sept 2024.
9. **CONFLICT: IP sizing.** The PDF (1-2 IPs to 3M/day), the doc (1 IP per 3-4M/day), and the support article (250-500k/day on one IP can defer) don't fully agree.
10. **CONFLICT: Sunset windows.** Sources range from a few weeks to 6 months, depending on frequency.
11. **CONFLICT: Warned account capabilities.** The docs and the support article disagree on subuser creation and plan changes.
12. **FLAG: CAN-SPAM penalty.** $53,088 effective Jan 2025. The FTC page label says Jan 2024. Check for a 2026 adjustment.
13. **FLAG: GDPR "Privacy Shield certified"** glossary line is obsolete.
14. **FLAG: Expert Services** packages and the 97% claim date from 2019.
15. **FLAG: No public numeric suspension thresholds.** Don't cite any.
16. **FLAG: Twilio Email (comms) vs SendGrid docs.** The 1M/month shared-pool cap and 5-dedicated-IP cap are Twilio Email figures, not SendGrid.
17. **FLAG: Gmail April 2024 rejection milestone** appears in Twilio's FAQ but not in Google's current FAQ.
18. **FLAG: SEQ open-rate wording** ("lowest of these three measures") is internally inconsistent.
19. **FLAG: Deliverability Insights vs Email Insights** coexist; Email Insights data starts Aug 20, 2026. Confirm the deprecation plan.
20. **FLAG: Image/text guidance.** SendGrid's ">=40% words" and "2 sentences per image" differ from common industry 60/40 heuristics.

---

## Sources (all URLs used)

Twilio / SendGrid docs (twilio.com/docs):
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/bounce-and-block-classifications
- https://www.twilio.com/docs/sendgrid/api-reference/sendgrid-engagement-quality-api
- https://www.twilio.com/docs/sendgrid/api-reference/sendgrid-engagement-quality-api/get-engagement-quality-scores
- https://www.twilio.com/docs/sendgrid/api-reference/sendgrid-engagement-quality-api/get-subusers-engagement-quality-scores
- https://www.twilio.com/docs/sendgrid/concepts/reputation/warm-up-ip-addresses
- https://www.twilio.com/docs/sendgrid/api-reference/ip-warmup
- https://docs-resources.prod.twilio.com/documents/Generic_IP_Warmup_Schedule.pdf
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/dedicated-ip-addresses
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/ip-pools
- https://www.twilio.com/docs/sendgrid/api-reference/ip-pools
- https://www.twilio.com/docs/sendgrid/api-reference/ip-pools/create-an-ip-pool
- https://www.twilio.com/docs/sendgrid/api-reference/reverse-dns
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-domain-authentication
- https://www.twilio.com/docs/sendgrid/api-reference/domain-authentication
- https://www.twilio.com/docs/sendgrid/ui/sending-email/dmarc
- https://www.twilio.com/docs/sendgrid/ui/sending-email/list-unsubscribe
- https://www.twilio.com/docs/sendgrid/ui/sending-email/subscription-tracking
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights/google
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights/microsoft
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights/yahoo
- https://www.twilio.com/docs/sendgrid/concepts/inbox-provider-insights/apple
- https://www.twilio.com/docs/sendgrid/concepts/reputation/establish-maintain-reputation
- https://www.twilio.com/docs/sendgrid/concepts/deliverability/deferrals
- https://www.twilio.com/docs/sendgrid/glossary/deferrals
- https://www.twilio.com/docs/sendgrid/glossary/spam-traps
- https://www.twilio.com/docs/sendgrid/glossary/email-reputation-score
- https://www.twilio.com/docs/sendgrid/glossary/affirmative-consent
- https://www.twilio.com/docs/sendgrid/glossary/can-spam
- https://www.twilio.com/docs/sendgrid/glossary/casl
- https://www.twilio.com/docs/sendgrid/glossary/gdpr
- https://www.twilio.com/docs/sendgrid/glossary/unsubscribes
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/event
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/understanding-apple-mail-privacy-protection-and-open-events
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/smtp-errors-and-troubleshooting
- https://www.twilio.com/docs/sendgrid/api-reference/bounces-api/retrieve-bounces-by-specific-classification
- https://www.twilio.com/docs/sendgrid/api-reference/bounces-api/retrieve-all-bounces
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/deliverability-insights
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-insights
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-insights/delivery-errors
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-insights/audience-health
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/interpreting-expert-insights
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/email-address-validation/real-time-email-address-validation-overview
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/email-address-validation/bulk-email-address-validation-overview
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/account-under-review
- https://www.twilio.com/docs/glossary/bounces
- https://www.twilio.com/docs/email/concepts/reputation/warm-up-ip-addresses (Twilio Email, contrast)
- https://www.twilio.com/docs/email/concepts/reputation/shared-ip-addresses (Twilio Email, contrast)

SendGrid support (support.sendgrid.com):
- https://support.sendgrid.com/hc/en-us/articles/41494822145307-How-to-Verify-and-Troubleshoot-rDNS-Reverse-DNS-for-SendGrid-Dedicated-IPs
- https://support.sendgrid.com/hc/en-us/articles/20426771291291-Best-Practices-for-Automated-IP-Warmup
- https://support.sendgrid.com/hc/en-us/articles/20631133325467-How-to-Add-List-Unsubscribe-and-List-Unsubscribe-Post-Headers-to-Comply-with-MailBox-Provider-Requirements
- https://support.sendgrid.com/hc/en-us/articles/35193713295515-SSL-for-Click-Tracking-and-List-Unsubscribe-Headers
- https://support.sendgrid.com/hc/en-us/articles/21415314709147-Managing-SendGrid-Automatic-Security-for-CNAME-Authentication
- https://support.sendgrid.com/hc/en-us/articles/13925777447451-How-to-Use-Custom-Return-Path
- https://support.sendgrid.com/hc/en-us/articles/15263626617371-Overview-of-BIMI-and-SendGrid
- https://support.sendgrid.com/hc/en-us/articles/17326626295579-Understanding-Shared-IP-Pools-for-SendGrid-Trial-Essentials-Plans
- https://support.sendgrid.com/hc/en-us/articles/360041316874-Troubleshooting-Email-Delivery-Deferrals-and-Server-Retry-Delays
- https://support.sendgrid.com/hc/en-us/articles/360041790653-Monitoring-Gmail-Spam-Complaints-and-Throttling-in-SendGrid
- https://support.sendgrid.com/hc/en-us/articles/360041317534-Preventing-Email-Spam-Filters-and-Content-Flagging-in-SendGrid
- https://support.sendgrid.com/hc/en-us/articles/41053477783835-Why-was-my-SendGrid-Account-Suspended-Due-to-a-SURBL-Domain-Listing
- https://support.sendgrid.com/hc/en-us/articles/4404316003483-Email-Prohibited-Content-Types-and-Uses
- https://support.sendgrid.com/hc/en-us/articles/4404315959835-Email-Opt-in-and-Opt-out-Requirements
- https://support.sendgrid.com/hc/en-us/articles/360041790293-Understanding-Twilio-SendGrid-Account-Review-and-Deactivation-States
- https://support.sendgrid.com/hc/en-us/articles/8830363760411-How-to-Report-Spam-Sent-by-a-SendGrid-Customer
- https://support.sendgrid.com/hc/en-us/articles/26308245378331-Contacting-Service-Providers-to-address-Deliverability-issues
- https://support.sendgrid.com/hc/en-us/articles/4452853929115-Apple-Devices-not-Triggering-sg-machine-open
- https://support.sendgrid.com/hc/en-us/articles/360041790453-Best-Practices-for-Improving-SendGrid-Email-Deliverability-Rates

Twilio blog / press / changelog:
- https://www.twilio.com/en-us/blog/insights/gmail-yahoo-updates-faq
- https://www.twilio.com/en-us/blog/insights/new-sending-requirements-for-gmail-yahoo
- https://www.twilio.com/en-us/blog/insights/twilio-sendgrid-valimail-partnership
- https://www.twilio.com/en-us/blog/insights/gmail-top-10-sender-issues
- https://www.twilio.com/en-us/blog/insights/ip-warm-up-for-email-deliverability
- https://www.twilio.com/en-us/blog/insights/10-tips-to-keep-email-out-of-the-spam-folder
- https://www.twilio.com/en-us/blog/insights/how-email-delivery-works
- https://www.twilio.com/en-us/resource-center/email-guide-ip-warm-up
- https://www.twilio.com/en-us/press/releases/twilio-sendgrid-introduces-new-expert-service-offerings-developers-and-marketers
- https://www.twilio.com/en-us/changelog/SEQ

Mailbox providers and regulators (primary):
- https://support.google.com/a/answer/81126
- https://support.google.com/mail/answer/14229414
- https://workspaceupdates.googleblog.com/2024/09/gmail-additional-bimi-protections.html
- https://senders.yahooinc.com/best-practices/
- https://techcommunity.microsoft.com/blog/microsoftdefenderforoffice365blog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730
- https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business
- https://www.ftc.gov/news-events/news/press-releases/2025/02/ftc-publishes-inflation-adjusted-civil-penalty-amounts-2025
- https://www.federalregister.gov/documents/2025/01/17/2025-01361/adjustments-to-civil-penalty-amounts
- https://www.ecfr.gov/current/title-16/chapter-I/subchapter-A/part-1/subpart-L
- https://crtc.gc.ca/eng/com500/guide.htm
- https://crtc.gc.ca/eng/com500/faq500.htm
- https://ised-isde.canada.ca/site/canada-anti-spam-legislation/en/getting-consent-send-email

Secondary (used only for flagged items):
- https://www.sectigo.com/resource-library/sectigo-vmc-cmc-enterprise-email-trust
- https://www.mailercloud.com/blog/microsoft-sender-requirements
- https://dmarcpal.com/learn/google-enforcement-after-november-2025-bulk-sender-rejections
- https://resources.mailertogo.com/guide/isp-email-authentication-requirements-changes-2025
- https://prospeo.io/s/google-postmaster-tools
- https://www.suped.com/learn/email-deliverability/why-is-google-postmaster-tools-not-showing-domain-or-ip-reputation
- https://smtpedia.com/google-postmaster-tools/
