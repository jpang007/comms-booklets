# Report: Twilio Email deliverability, monitoring and compliance

Research pass 2 for the Twilio Email onboarding booklet (dated 2026-12-11).
Scope: Twilio Email, the Twilio-native email channel in the Twilio Console (send host `comms.twilio.com`, management host `api.twilio.com/v1/Email/...`). This is **not** SendGrid (`api.sendgrid.com`), but it runs on SendGrid infrastructure. Throughout, notes mark where Twilio Email docs reuse SendGrid behavior or differ from it.

Legend:
- **FLAG**: dated, beta, new, or likely to change.
- **CONFLICT**: two sources disagree, either inside the Twilio Email docs or Twilio Email vs SendGrid docs.
- **GAP**: the docs don't cover it. Don't invent an answer; ask Support or Sales.
- **SG-REUSE**: behavior or wording inherited from SendGrid.

Method: raw markdown pulled with `curl https://www.twilio.com/docs/<path>.md`, which returns front matter including `dateModified`. Supplemented by the twilio-docs MCP search, WebFetch of changelog, pricing and legal pages, and a brute-force probe of the Twilio error dictionary (72001–72022, all new in Dec 2026). The full source list with modified dates is at the end.

---

## 0. TL;DR for the booklet

1. **Domain authentication** happens in Console > Communications > Email > Domains. It creates 3 CNAMEs (custom return path, plus two DKIM selectors `<sel>` and `<sel>2`, all pointing to `*.sendgrid.net`) and 1 TXT DMARC record (`v=DMARC1; p=none;`). Automated setup goes through Entri / Domain Connect and supports ~55 DNS providers. Manual setup is copy/paste. You can't switch between the two once you pick one. Advanced options: custom return path, custom DKIM selector, Valimail monitoring, Auto-provision SSL.
2. **Shared vs dedicated IPs**: the shared pool is capped at **1,000,000 emails/month per account**. You can have up to **5 dedicated IPs** per account, bought in Console > Email > Settings > IP Addresses. Automated warmup runs **41 days**, from 20/hour on day 0 to 19.6M/hour on day 41. Overflow setting: "Default pool, then shared IPs" or "Shared IPs only", with an optional subaccount override. IP pools: there's a `default` pool, plus up to 100 pools per account and 100 IPs per pool. Pick a pool per send with `ipPoolName`. Dedicated IP price is **not documented** (GAP). Sending price is **$0.0013/email**, flat.
3. **Suppressions**: the Console lists Blocks, Bounces, Global Unsubscribes, Invalid Emails and Spam Reports, each with search, date filter, Delete all and Export all. You can add up to 500 global unsubscribes at a time. Group unsubscribes exist (the Logs event filter and Insights filter mention them), and a new `api.twilio.com/v1/Email/Suppressions/Groups` API appears in Dec 2026 error docs (200 groups max, 25 default). Bypass works through the **Address Allow List**, which ignores bounces and unsubscribes for listed addresses or domains. **List-Unsubscribe / one-click (RFC 8058) is not documented for Twilio Email** (GAP).
4. **Monitoring**:
   - Email Logs: Monitor > Logs > Email. 11 filters. Logs search retention is 30 days per error 72020.
   - Email Insights: Monitor > Insights > Email. GA 2026-11-05, free. Three dashboards: Overview, Delivery Errors and Audience Health. 13-month aggregates, with history starting 2026-08-20.
   - The API Email resource keeps data for **7 days**.
   - API email statuses: SCHEDULED/QUEUED/SENT/DELIVERED/UNDELIVERED/OPENED/FAILED/CANCELED/INBOUND.
   - Logs and Insights use SendGrid event vocabulary: processed/deferred/delivered/bounce/blocked/dropped/open/click/spam report/unsubscribe/group unsub/resub.
   - **No Event Streams email event types and no documented Twilio Email webhook** (GAP), even though concept pages mention an "Event Webhook" and `sg_machine_open` (SG-REUSE).
5. **Compliance**:
   - The Twilio Email Policy (updated 2026-04-09) requires affirmative consent for non-transactional email, bans purchased lists, and requires opt-outs to be honored within **10 days**. Non-transactional mail must include a physical address, an unsubscribe link and a privacy-policy link.
   - **Email is not HIPAA eligible** (Architecting for HIPAA guide).
   - No Twilio Email data residency or EU region doc exists (GAP). IPs do carry a "Region" attribute in Console.
6. **Big conflicts**:
   - Scheduling window: 7 days in the API docs vs **72 hours** in error 72022 (2026-12-11).
   - Retention: 7 days (API) vs 30 days (Logs search).
   - Is a block temporary or suppressed? Insights says you can mail the address again; the deferral glossary says a 72h deferral ends with the address on the "Block Suppression list".
   - Microsoft feedback loop: the overview says "Microsoft doesn't offer a FBL", but the Microsoft page describes JMRP.
   - The Twilio dev-kit skill (v0.3.1) says there are no dedicated IPs, no pool UI and no warmup. That's stale.

---

## 1. Product framing and timeline (FLAG: very new product)

| Date | Event | Source |
|---|---|---|
| 2026-04-09 | Twilio Email Policy (service-specific terms) last updated | legal/service-country-specific-terms/email |
| 2026-05-05 | **Twilio Email GA**: built-in channel in the Twilio Console, same account/API keys/billing; Mail Send API, automatic domain authentication, subaccounts | changelog (via search snippet) |
| 2026-08-06 | **Dedicated IPs and IP Management for Twilio Email** (tagged "Twilio Email GA"): automatic 41-day warmup, "shared pool overflow protection", custom pools, IP-to-subaccount assignment, fallback options | changelog/dedicated-ips |
| 2026-08-20 | Email Insights history start date | docs/email/insights |
| 2026-10 | Pricing page "current as of October 2026": **$0.0013/email**, no tiers | products/email-api/twilio-pricing |
| 2026-10-15 | Native High-Volume Delivery (Private Beta): single CohortID across Email API + Bulk Messaging API | changelog (search snippet) — FLAG beta |
| 2026-11-05 | **Email Insights GA** in both the Twilio Console and the SendGrid Console; existing SG Stats pages/APIs unchanged | changelog + docs/email/insights |
| 2026-11-10 | **Multiple IP Purchase and IP Overflow Logic**: up to 5 dedicated IPs; fallback set at account and subaccount level; overflow to other account IPs or "directly to the shared pools (limit of 1M per month)" | changelog/multiple-ip-purchase-and-ip-overflow-logic |
| 2026-12-09..11 | New error dictionary entries 72001–72022 revealing a management API at `api.twilio.com/v1/Email/...` (Domains, AutomatedDns, BrandedLinks, IpPools, Suppressions/Groups, Allowed addresses, Logs search, Settings) | docs/api/errors/720xx — FLAG: brand-new, no reference pages yet |
| 2026-12-10 | Settings page and Shared-vs-Dedicated IP page updated | docs/email/settings, shared-ip-addresses |

Pricing-page positioning: Twilio Email "runs on the same email infrastructure as SendGrid" but is a distinct product. It's meant for teams adding email to cross-channel workflows in the new Twilio Console. SendGrid stays the recommended choice for "high-volume transactional and marketing emails."

The docs landing page (/docs/email, mod 2026-08-20) frames the docs around three concepts that build on each other: **Security → Reputation → Deliverability** ("Good security improves reputation, which improves deliverability").

---

## 2. Sender authentication (domain authentication)

### 2.1 Console path and flow
Source: /docs/email/security/domains (mod 2026-09-25).

- From Console home: **Email > Try out Email > Set up domain authentication**.
- Canonical path: **left nav > Communications > Email > Domains > Create authenticated domain**.
- **CONFLICT (nav path)**: the reputation concept page (mod 2026-07-17) says to use the authentication wizard under "**Settings** > **Sender Authentication**" in the Twilio Email console. That's the SendGrid Console path (SG-REUSE). The domains page says Communications > Email > Domains.
- Steps:
  1. Type the domain.
  2. **Advanced Settings** (optional):
     - **Use custom return path**: type a subdomain.
     - **Use custom DKIM selector**: type the selector subdomain.
     - **Enable Valimail monitoring**.
     - **Auto provision SSL Certificate**.
  3. **Next**. The **Install DNS Records** page offers **Automated setup** or **Manual setup**.
     - **Once you choose one, you can't go back. Twilio Email removes the other option from the Console.**

### 2.2 Automated setup (Entri / Domain Connect)
- Twilio detects your DNS provider ("Analyzing your domain" modal), then shows **Authorize with \<Provider>**.
- The provider's login opens. You grant "**Give Entri authorization to connect \<your-domain>**".
  - On success: "\<your-domain> is now configured!" On failure: "Flow closed", then **Try again**.
- If the provider doesn't support Domain Connect, the Console falls back to manual setup.
- **Change provider** lets you pick another provider (described as "rare").
- About 55 supported providers: 123-Reg, Alibaba, All-Inkl, Amazon Route 53, Arsys, Aruba IT, Bluehost, Cloudflare, DigitalOcean, DNSimple, Domain.com, DreamHost, Dynadot, Enom, Fasthosts, Gandi, GoDaddy, Greengeeks, Hetzner, Home Pl, HostGator (+BR), Hosting.com, Hostinger, Hostpoint, Hover, Inmotion, IONOS, iwantmyname, Locaweb, Mijndomein, Name.com, NameBright, Namecheap, NameSilo, Netlify, Network Solutions, One.com, Openprovider, OpenSrs, OVH, Papaki, Porkbun, Register.com, Register.it, Registro, Simply, Spaceship, Squarespace, Strato, TransIP, United Domains DE, Vercel, Web.com, Wix, WordPress, Xneelo.
- API evidence (FLAG, Dec 2026):
  - `POST https://api.twilio.com/v1/Email/AutomatedDns/Token` issues a token for the DNS-provider flow.
  - Error **72002** means the token expired or is invalid (the flow ran longer than the token lifetime, the token was truncated, or it belongs to another account).

### 2.3 Manual setup: the records Twilio Email generates
| Type | Host | Value |
|---|---|---|
| CNAME | `<custom-return-path>` | `<subdomain>.sendgrid.net` |
| CNAME | `<dkim-selector>._domainkey` | `<dkim-selector>.domainkey.<subdomain>.sendgrid.net` |
| CNAME | `<dkim-selector>2._domainkey` | `<dkim-selector>2.domainkey.<subdomain>.sendgrid.net` |
| TXT | `_dmarc.<your-domain>` | `v=DMARC1; p=none;` |

- The confirmation button counts up from "**I have copied 0/4 records**". Then click **I have added 4/4 records…** > **Complete**.
- **What's automated vs manual:**
  - SPF and DKIM are delegated by CNAME, so Twilio/SendGrid maintains the actual SPF include and DKIM keys and can rotate them behind the CNAME. This is the equivalent of SendGrid "automated security", but Twilio Email offers **no "automated security off" option**. There's no MX/TXT-only variant.
  - DMARC is a plain TXT record you own, starting at `p=none`. Moving to quarantine/reject is up to you (GAP: no Twilio Email guidance on DMARC policy progression; SendGrid has /docs/sendgrid/ui/sending-email/how-to-implement-dmarc).
- **Differences from SendGrid:**
  - SendGrid's automated-security record set is 3 CNAMEs: `em####` return path, `s1._domainkey`, `s2._domainkey`. Manual security in SendGrid is MX + SPF TXT + DKIM TXT + DMARC TXT.
  - Twilio Email always uses the CNAME pattern, uses **`<selector>` and `<selector>2`** naming, and includes the DMARC TXT in the 4-record set.
  - SendGrid notes that automated security fails if the DNS provider doesn't accept underscores in CNAMEs. Twilio Email docs don't mention this (GAP).
- Yahoo page: "Twilio applies **two DKIM signatures** to each message sent to Yahoo domains" (needed for the Yahoo DKIM-based FBL).

### 2.4 Status, verify, edit
- Domain Authentication table statuses: **Verified**, **Pending** (click **Verify**) and **Failed**.
- Edit (eye icon) offers **Verify Status**, **Enable Valimail** and **Delete** (with confirmation modal).
- API evidence (FLAG):
  - `POST /v1/Email/Domains` creates a domain. Attributes include `domain`, `subdomain`, `customDkimSelector` and `owningAccountId`.
  - `GET /v1/Email/Domains?domain=` and `?assignedAccountId=` list domains.
  - `POST /v1/Email/Domains/{domainId}/Validation` validates a domain. If Twilio's own records are still propagating it returns **72004** with `Retry-After`.
  - `DELETE /v1/Email/Domains/{domainId}/AccountAssignments/{assignmentId}` removes an account assignment.
  - Creates are idempotent: the same attributes return `200` with the existing domain. Different attributes return **72001**, and immutable attributes require delete and recreate.
  - **72003**: "You can assign at most **five authenticated domains to an account**."
  - **72005**: domains "brought into your account from an earlier email setup" (legacy, likely SendGrid-originated) can't be validated through this endpoint. Recreate them through `POST /v1/Email/Domains`.
- **CONFLICT/SG difference**: SendGrid allows **3,000 authenticated domains and 3,000 link brandings per user/subuser**. Twilio Email allows **5 domain assignments per account** (72003).

### 2.5 Link branding and SSL
- The domain wizard includes **Auto provision SSL Certificate**. There's no standalone Twilio Email link-branding page (/docs/email/link-branding returns 404). GAP.
- API evidence (FLAG, errors 72006–72009):
  - `GET /v1/Email/BrandedLinks`.
  - An account can hold **at most one branded link** (72006).
  - `autoSsl` **defaults to true**. An Auto SSL link needs **4 DNS records**; `autoSsl: false` needs **2 records** and serves over HTTP only (72008).
  - There's a per-account cap on Auto SSL links, number not stated (72008).
  - Each **root domain** can have only one Auto SSL branded link. A new subdomain doesn't avoid the conflict (72009).
- The Proofpoint section of the blocklist page says: "set-up link branding as opposed to using the generic Email link branding" (SG-REUSE wording).
- SendGrid comparison: the SG link-branding wizard creates 2 CNAMEs, or 4 with SSL (+1 CNAME, +1 TXT). That matches the 2 vs 4 count above.

### 2.6 Valimail / DMARC monitoring
- Twilio Email offers a toggle at domain creation (**Enable Valimail monitoring**) and later (**Enable Valimail** on the domain page).
- No doc explains what the toggle changes, such as whether it adds `rua=mailto:dmarc_agg@vali.email` to the DMARC record, or what Valimail account is needed. GAP.
- SendGrid doc (sendgrid/ui/sending-email/dmarc): set up a Valimail account and add `rua=mailto:dmarc_agg@vali.email` to your DMARC record. Likely the same mechanism (SG-REUSE, unconfirmed).

### 2.7 Reverse DNS
- **Not documented for Twilio Email** (no /docs/email page). GAP.
- The only mention is on the blocklist-provider page: "Absence of reverse DNS records can lead to rejections on delisting requests. If using a dedicated IP and experiencing Proofpoint blocks, ensure you have reverse DNS configured."
- SendGrid requires rDNS before an IP can go into an IP pool ("IP pools can only be used with IP addresses for which you've set up a reverse DNS record"). Twilio Email's IP pool docs don't mention that prerequisite. CONFLICT/GAP: confirm whether Twilio Email sets rDNS automatically for dedicated IPs.

### 2.8 Sender identity prerequisite
- Getting started (mod 2026-08-20) requires "**A Verified Sender**: An approved domain identity in the Twilio Console that matches the domain of the `from` address."
- No Single Sender Verification flow is documented for Twilio Email. SendGrid has one. GAP / difference.
- API: `from` doesn't support Unicode encoding.
- Headers you can't override: `x-sg-id`, `x-sg-eid`, `received`, `dkim-signature`, `Content-Type`, `Content-Transfer-Encoding`, `To`, `From`, `Subject`, `Reply-To`, `CC`, `BCC`. The `x-sg-*` names are evidence of the SendGrid MTA underneath.

---

## 3. IPs: shared pool, dedicated IPs, warmup, pools, overflow

### 3.1 Shared IP pool
Source: /docs/email/concepts/reputation/shared-ip-addresses (mod **2026-12-10**, FLAG: new page).

- "Each Twilio account can send a maximum of **1,000,000 emails per month** in a shared IP pool." Changelog 2026-11-10 agrees: "shared pools (limit of 1M per month)".
- Advantages: cost-efficient, and no warmup needed because shared IPs are already warm.
- Tradeoffs:
  - **Indirect reputation control.** "Twilio dynamically routes accounts across multiple shared IP pools of varying quality based on your sending practices." Good senders are pooled with reputable senders.
  - **Potential delivery delays** from other tenants' spikes.
- The page argues against shared pools for transactional mail (shared reputation risk; "zero margin for delay"), then adds a caveat: "If your transactional volume is low or sporadic, a shared IP pool typically delivers **stronger inbox placement** because your high recipient engagement places your account in top-performing pools."
- Unclear: is the 1M/month cap a hard stop, and what happens at the cap? The warmup page says that if messages exceed shared-pool limits, Twilio does quick retries, then retries about every 15 minutes, until messages expire at 72h. Whether that applies to the monthly cap or only hourly limits isn't stated. GAP.
- SendGrid comparison: SG Trial/Essentials senders are grouped by reputation, and daily limits come from a Reputation Score. Twilio Email documents a single monthly cap instead.

### 3.2 Dedicated IPs
- "A static IP assigned exclusively to your Twilio account. Each Twilio account can have **up to five** dedicated IP addresses." Shared-IP page and Settings page: "add and group up to five IP addresses per account".
- Advantages: reputational control (insulated from others' blocklistings), low-latency delivery, traffic segmentation through pools.
- Requirements and costs:
  - Warmup over several weeks.
  - **Minimum volume**: MBPs evaluate rolling **30-day** windows. Sporadic senders can't keep an IP warm.
  - Repairing a damaged reputation can take **4+ weeks**.
  - **Additional monthly cost.** The price isn't documented on the Twilio Email pricing page or in the docs. GAP. (SendGrid AWS Marketplace lists $0.041/hr, about $30/mo, per extra IP. That's SendGrid only and shouldn't be assumed for Twilio Email.)
- **Purchase** (Console > Communications > Email > **Settings** > **IP Addresses** tab):
  1. **Purchase**.
  2. Pick from the **Add IP address** dropdown.
  3. **Purchase**.
  4. **Subscribe** (Dedicated IP Address page).
  5. **Order complete** > **View your dedicated IP address**.
- **Edit** (pencil):
  - **General** tab: Region, toggle warm up, toggle permission to send email.
  - **Subaccounts enabled** tab: **Add** > choose subaccount > **Assign**.
- **Remove**: **Cancel IP address** > confirm.
- The Settings page says "Twilio Email includes one Dedicated IP address called `default`". That sentence is likely a copy error for the `default` IP pool. CONFLICT: shared-IP docs and pricing imply no dedicated IP is included by default.
- SendGrid differences:
  - SG includes 1 dedicated IP with Pro/Premier.
  - SG lets you add 1 IP/month self-serve and more through support. Twilio Email has a hard cap of 5.
  - SG needs Billing/Admin permission to purchase. The Twilio Email permission model isn't documented (GAP).
  - SG has EU-region IPs for EU subusers. Twilio Email shows a "Region" field but documents no regions (GAP).
- Dedicated IP blocklist responsibility (blocklists page): on "**Pro and Premier plans**" (SG plan names, SG-REUSE; Twilio Email has no plans), you make the delisting request first and Twilio can assist.

### 3.3 Warmup
Source: /docs/email/concepts/reputation/warm-up-ip-addresses (mod 2026-08-07).

- Re-warm if the IP hasn't sent in more than **30 days**.
- Two methods: **manual**, using the Generic_IP_Warmup_Schedule.pdf, or **automated**.
- The changelog says new dedicated IPs "automatically enter a 41-day warm-up schedule". The Settings Edit page has a warmup toggle.
- Behavior:
  - The warming IP is capped per hour.
  - Excess goes to other available IPs, including other IPs in warmup that still have capacity.
  - If none are available, it overflows to **shared Twilio IP pools with volume limits**.
  - If it still exceeds those limits, Twilio does quick retries, then retries ~every **15 min**, until expiry at **72 h**.
  - One sentence contradicts this: "If you lack other available IP addresses, Twilio retries sending the messages for 72 hours" (no mention of the shared overflow). Read it together with the overflow setting in 3.5.
- Note on transactional senders: "don't focus on a strict IP warmup schedule. You can't control the rate at which transactional emails trigger."
- After day 41, "automated warmup removes these IP addresses" from warmup.
- Hourly limit by warmup age (days):

| Day | /hr | Day | /hr | Day | /hr |
|---|---|---|---|---|---|
| 0 | 20 | 14 | 2,222 | 28 | 246,953 |
| 1 | 28 | 15 | 3,111 | 29 | 345,735 |
| 2 | 39 | 16 | 4,356 | 30 | 484,029 |
| 3 | 55 | 17 | 6,098 | 31 | 677,640 |
| 4 | 77 | 18 | 8,583 | 32 | 948,696 |
| 5 | 108 | 19 | 11,953 | 33 | 1,328,175 |
| 6 | 151 | 20 | 16,734 | 34 | 1,859,444 |
| 7 | 211 | 21 | 23,427 | 35 | 2,603,222 |
| 8 | 295 | 22 | 32,798 | 36 | 3,644,511 |
| 9 | 413 | 23 | 45,917 | 37 | 5,102,316 |
| 10 | 579 | 24 | 64,284 | 38 | 7,143,242 |
| 11 | 810 | 25 | 89,998 | 39 | 10,000,539 |
| 12 | 1,000 | 26 | 125,997 | 40 | 14,000,754 |
| 13 | 1,587 | 27 | 176,395 | 41 | 19,601,056 |

  - The schedule is ~1.4x per day. Day 12 (1,000) is an odd step down from 810×1.4≈1,134, which suggests an edited table. Same table as SendGrid (SG-REUSE).
- **Difference from SendGrid**: SG's automated warmup requires "at least one other warm IP address" to absorb overflow. Twilio Email lets the **shared pool** absorb overflow, so a single-dedicated-IP account can use automated warmup. That's a meaningful product difference.
- "Why don't other ESPs require IP warmup?": the page says other ESPs only offer shared IPs.
- Deferral table tie-in: "IPs reached ISP-suggested hourly limits" (external) means "You exceeded the warmup limits on an added IP address". Remedy: reduce rate.

### 3.4 IP pools
- Console: Settings > IP Addresses > **IP pools**.
  - Create: **Create** > **IP pool name** > **Add IP address** > **Save**.
  - Delete: action menu > **Delete**.
  - Filters: IP Pool, IP Addresses, Region.
  - "Twilio Email includes one IP pool called `default`."
- API send field: top-level **`ipPoolName`** (string, 2–64 chars, Liquid-templatable).
  - "If not specified, all dedicated IPs associated with your account will be considered for sending."
  - "IP pools are only available to accounts with dedicated IPs."
  - Examples use `"ipPoolName": "transactionalPool"` and `"marketingPool"`.
- API evidence (FLAG, Dec 2026):
  - `GET/POST /v1/Email/IpPools`, `DELETE /v1/Email/IpPools/{poolId}`.
  - `DELETE /v1/Email/IpPools/{poolId}/IpAssignments/{assignmentId}`.
  - Limits: **100 pools per account** (72011), **100 IPs per pool** (72012). Pool names must be unique (72010).
  - **The default pool (`isDefault: true`) can't be renamed or deleted** (72013). Move IPs between pools with `IpAssignments`.
- 100 pools matches SendGrid ("Each user can create up to 100 different IP pools") (SG-REUSE). In practice it's moot with a 5-IP cap.

### 3.5 Overflow behavior (fallback)
- Settings > IP Addresses > **Overflow behavior** > **Routing settings**. Options when IPs hit capacity during warmup:
  - **Default pool, then shared IPs**: send through IPs in the `default` pool, then Twilio shared IPs.
  - **Shared IPs only**: send only through Twilio shared IPs.
- **Permissions**: **Allow subaccount override** lets subaccounts change their own routing. The changelog says fallback can be set "at both the account and subaccount level".
- GAP: whether overflow counts against the 1M/month shared cap. It almost certainly does, but this isn't stated. Also whether overflow applies outside warmup.

### 3.6 Subaccounts
- GA announcement: "Subaccounts for separating email traffic."
- IPs can be assigned to subaccounts (Edit IP > Subaccounts enabled).
- Domain "AccountAssignments" API: a domain can be assigned to accounts, with at most 5 per account.
- GAP: how suppressions, logs and settings scope across parent and subaccounts.

---

## 4. Suppressions

### 4.1 Types and Console management
Source: /docs/email/suppressions (mod 2026-07-17).

Conditions: an inbox provider **blocks** or **bounces** a message or marks an address **invalid**, or a recipient files a **spam report** or **unsubscribes**.

| List | Definition (as written) | Columns | Empty state |
|---|---|---|---|
| **Blocks** | "temporarily rejects email messages sent from your sending IP address" | Email, Date, Reason | No blocks yet |
| **Bounces** | "permanently rejects emails messages" | Email, Date, Reason | No bounces yet |
| **Global Unsubscribes** | voluntary removal from all email | Email, Date | No global unsubscribes yet |
| **Invalid Emails** | doesn't conform to IETF syntax (RFC 3696/5321/5322) | Email, Date, Reason | No invalid emails yet |
| **Spam Reports** | spam complaint | Email, Date | No spam reports yet |

- Each list supports:
  - **Search** (exact address + Enter).
  - **Add Filters > Date Range**: Last 3 / 7 / 30 Days / Custom Range.
  - **Delete all** (on Global Unsubscribes it's under the **︙** menu).
  - **Export all**.
- **Add global unsubscribes** panel: up to **500 addresses at a time**, separated by commas or new lines.
- The Console path isn't stated on the page. Presumably Communications > Email > Suppressions (GAP: confirm).
- GAP: no per-address delete is described, only Delete all. No Console "add" for bounces, blocks or spam reports.
- Glossary (invalid-email): "Twilio retains reports of invalid email addresses for **30 days**", and the error shows as `Bounced - Invalid Email`. GAP: retention for other suppression lists. (SendGrid keeps bounces and blocks until removed.)
- Glossary (bounces): "Once Twilio adds an email to the bounce list, it drops any future requests to this email address." Insights describes **Drop** as "not attempted because the recipient address is on a suppression list. ... Remove the address from the suppression list to send to that recipient again."

### 4.2 Block semantics (CONFLICT)
- **Insights** (mod 2026-11-05): Block = "temporarily rejected ... Twilio does not retry that specific message, but **you can attempt future mailings to the recipient address**."
- **Deferrals concept page**: if a message is deferred for the whole 72h retry period, "the `event` changes status to `blocked`."
- **Deferral glossary**: "If the resent message fails, Twilio places the email address on the **Block Suppression list**."
- **Suppressions page**: Blocks are a suppression list.
- Unresolved: does a block-list entry cause future **drops**? SendGrid behavior: blocks are recorded but **don't** suppress future sends. Bounces, unsubscribes, spam reports and invalids do. Insights' wording matches SendGrid. The glossary's "Block Suppression list" phrasing is ambiguous. Booklet guidance: treat blocks as "logged, not suppressing", and flag it as unconfirmed.

### 4.3 Unsubscribes and groups
Source: /docs/email/concepts/deliverability/unsubscribes (mod 2026-05-06).

- "With the Twilio **subscription tracking** functionality turned on, Twilio injects unsubscribe links into your messages" and adds clickers to the unsubscribe suppression list.
- Two lists: **Global Unsubscribes** (all mail) and **Group Unsubscribes** (certain mailings).
- If you don't use subscription tracking, "maintain your own subscription functionality and track unsubscribe requests."
- **GAP (major)**: there's no Twilio Email doc or Console path for turning on subscription tracking, and no `comms.twilio.com` API field for tracking settings, unsubscribe groups or `asm`. The send schema has from/to/content/headers/attachments/schedule/tags/ipPoolName/variables and nothing for tracking. This concept page reads as SendGrid text ported over (SG-REUSE).
- Evidence groups exist:
  - The Email Logs "Event" filter includes Group Unsubscribe and Group Resubscribe.
  - Insights filters include **Unsubscribe group** (Delivery Errors, Audience Health).
  - New API (FLAG, Dec 2026): `GET/POST https://api.twilio.com/v1/Email/Suppressions/Groups`, with `PATCH` for updates. Attributes: `name`, `description`, `isDefault`; members are referenced by `groupId`.
    - Limits: **200 groups/account** (72017, same as SendGrid's 200), **25 default groups** (72018).
    - Unique names (72016). Creates are idempotent.
    - "A request that names a missing group fails instead of suppressing the address globally" (72014).
    - "Deleting a group also removes its suppressions."
  - How a send gets attached to a group isn't documented on the send API (GAP).

### 4.4 List-Unsubscribe / one-click (RFC 8058)
- **GAP**: no Twilio Email doc mentions `List-Unsubscribe` or `List-Unsubscribe-Post`.
- Workaround supported by the schema: `content.headers` accepts custom headers, and `List-Unsubscribe` isn't on the non-overridable list. So you can set
  `"List-Unsubscribe": "<https://…>, <mailto:…>"` and `"List-Unsubscribe-Post": "List-Unsubscribe=One-Click"` yourself. You then have to process the POSTs and mailto requests and feed them into suppressions, for example through the global unsubscribe Console add or the new Suppressions API.
- SendGrid comparison: SG subscription tracking **automatically inserts** List-Unsubscribe (https) and `List-Unsubscribe-Post: List-Unsubscribe=One-Click`. Gmail and Yahoo require both for marketing mail. The SG doc also advises making GET non-destructive (a landing page) so that only a POST unsubscribes.
- Booklet recommendation: call this out as a manual responsibility on Twilio Email unless Support confirms auto-insertion.

### 4.5 Bypass: Address Allow List
Source: /docs/email/settings (mod 2026-12-10).

- Path: Settings > **Address Allow List**:
  1. Toggle **Enable address allow list** On.
  2. Enter addresses or domains (comma or newline separated; domains without `@`).
  3. **Save Changes**.
- Effect: "ignores all **bounce and unsubscribe** notifications sent to the domains or email addresses listed. ... Twilio Email always sends future emails to these recipients."
- Warning: don't add `live.com`, `gmail.com` or similar. Ignoring unsubscribes there can hurt your reputation and "violate local, national, or regional privacy laws."
- API evidence (72015): allowed-address entries have `type` = `ADDRESS` (full email) or `DOMAIN` (bare domain), plus a `value`.
- SG comparison:
  - SG uses per-message `mail_settings.bypass_list_management`, `bypass_bounce_management`, `bypass_spam_management` and `bypass_unsubscribe_management`.
  - The SG "Address Allow List" mail setting is account-level.
  - Twilio Email has **no per-message bypass** in the send schema, only the account-level allow list.
  - SG OAI changelog note: the allow-list data is **stored in the US** even for other regions. Probably inherited (unconfirmed).
- Spam reports aren't listed as bypassed by the allow list. Only bounces and unsubscribes are.

### 4.6 Forwarding notifications
Settings > **Event** tab.

- **Forward Bounce Messages**:
  1. Toggle on.
  2. Choose **Email address to forward to** or **Use the From address of the outgoing email**.
  3. **Save**.
- **Forward Spam Messages**: toggle on > email > **Save**.
- API evidence: setting `forwardBounce.email` must be a valid address (72021).
- **CONFLICT (minor)**: the Settings intro says "Twilio Email provides **two** email settings". The page then describes **three tabs**: Event, IP Addresses, Address Allow List.

---

## 5. Tracking, MPP, logs, insights, statuses, events

### 5.1 Open/click tracking
- **GAP**: no Twilio Email page on enabling or disabling open, click or subscription tracking, and no send-level toggle in `comms.twilio.com`.
- Evidence that tracking happens anyway:
  - The `OPENED` email status.
  - Operation `stats.opened` ("opened by unique recipients").
  - Insights Open Rate, Click Rate and "Top devices by opens".
  - Logs Open and Click events.
- Implication: open tracking appears to be on by default. Click tracking's default is unknown.
- Privacy note: the Twilio Email Policy prohibits "embedding tracking pixels or cookies before obtaining any consent the law requires". That creates tension if pixel tracking is always on and there's no opt-out control. Raise it with Product (GAP).
- SendGrid comparison: SG has Settings > Tracking (Open, Click, Subscription, Google Analytics), per-message `tracking_settings`, and a click-tracking limit of 1,000 links/email.

### 5.2 Apple Mail Privacy Protection
- Inbox-provider Apple page: MPP prefetches images, so the pixel fires, the message stays unread and opens are inflated. "Twilio flags these artificial opens with the **`sg_machine_open`** parameter on open events **using the webhook**."
  - SG-REUSE: that's the SendGrid Event Webhook field. No Twilio Email webhook is documented (see 5.6).
  - MPP is limited to Apple Mail on iOS 15+/macOS 12+ and can affect non-Apple domains read in Apple Mail.
- **Email Insights**: machine opens are **included by default**. Use the **Exclude machine opens** filter (Overview, Audience Health) to remove them.
- iCloud Private Relay (`privaterelay.appleid.com`) can need extra Apple-side configuration.

### 5.3 Email Logs (Console)
Source: /docs/email/logs (mod 2026-11-05).

- Path: **Monitor > Logs > Email**.
- Recipient search accepts a full or prefix address (`jane@`).
- **Add Filters** (11):

| Filter | Behavior |
|---|---|
| Date Range | Last 3 / 7 / 30 days / Custom |
| Timezone | tz database IDs |
| Subject | Starts with (case-sensitive) / Contains (all words, case-insensitive) |
| Status | Delivered, Processed, Deferred, Bounced, Dropped, Blocked |
| Response | Starts with (e.g. `550`) / Contains (periods don't split words; search full IP or domain) |
| From Email | prefix |
| Message ID | exact |
| Outbound IP | prefix or range |
| Category | multi-select |
| Event | Processed, Deferred, Delivered, Bounce, Dropped, Open, Click, Spam Report, Unsubscribe, Group Unsubscribe, Group Resubscribe |
| API Key ID | the key's ID, not the secret |

- Clearing: **Clear** inside a filter, **Remove Filter**, **X**, or **+ Add Filters > Clear all**.
- Insights "View Logs" deep-links into Logs with matching filters, but only within Logs retention.
- **Retention**: not stated on the Logs page.
  - Error **72020**: Logs search "starts more than 30 days ago, beyond the **30-day retention** period". There's also a maximum span per search (number not given).
  - The Date Range UI tops out at "Last 30 Days".
  - The SendGrid Email Logs API (`POST /v3/logs`) also has 30 days, with no extension.
- API evidence: Logs search uses a `query` parameter with fields and operators. A "Logs search reference" is mentioned but not published (72019, GAP).
- "Category" appears in Logs and Insights but **no `categories` field exists in the comms send schema**. Tags are the comms equivalent. GAP: whether `tags` map to Logs and Insights "Category".

### 5.4 Email Insights (Console)
Source: /docs/email/insights (mod 2026-11-05). GA 2026-11-05. Free. Path: **Monitor > Insights > Email**. Shared with SendGrid.

- **Overview**:
  - KPI cards: Processed, Delivered, Open Rate (opens/delivered), Click Rate (clicks/delivered).
  - Event funnel: dropped, processed, delivered, bounced, blocked, opened, clicked, not opened, not clicked.
  - Events over time.
  - Top devices by opens.
- **Delivery Errors**:
  - KPIs: Processed, Bounced, Blocked, Deferred.
  - Bounced over time and Blocked over time, by classification.
  - Delivery issues **by domain** and **by IP**: hard bounces, deferral rate, average delivery time, blocks.
- **Audience Health**:
  - KPIs: Open Rate, Click Rate, Spam Report Rate, Unsubscribe Rate.
  - Opens and clicks over time.
  - Opens by country.
  - Engagement rates by domain.
  - Engaged vs not-engaged recipients over time.
  - **Frequency distribution** (emails per recipient).
  - **Time since last open**.
- **Bounce/block classifications (7)**: Invalid Address, Technical, Content, Reputation, Frequency/Volume Too High, Mailbox Unavailable, Unclassified.
  - These are the same as the SendGrid `bounce_classification` (SG-REUSE).
  - The category a response falls into can change as MBPs change their responses.
- Diagnosis recipe: find a pattern (e.g. Reputation bounces at gmail.com) > **View Logs** > read SMTP codes in the bounce reason.
- Event definitions table:

| Event | Definition | Next |
|---|---|---|
| Bounce | permanent rejection (e.g. invalid address) | not retried on future mailings |
| Block | temporary rejection (rate limit, content) | not retried for that message; future mailings OK |
| Deferred | receiver asked to retry | retried within the retry window |
| Drop | not attempted; address on suppression list | remove from suppression to resume |

- Filters:

| Filter | Tabs |
|---|---|
| Date range, Recipient domain, Category, Template | All |
| Exclude machine opens | Overview, Audience Health |
| Single send | Overview, Delivery Errors |
| Marketing campaign, Unsubscribe group | Delivery Errors, Audience Health |
| IP pool | Delivery Errors |
| Device type, Email client, Country, State/Region | Audience Health |

  - Values are comma-separated and OR'd. Filters combine with AND.
  - "Frequency distribution" and "Time since last open" ignore filters.
  - "Single send" and "Marketing campaign" are SendGrid Marketing Campaigns concepts. Irrelevant for Twilio Email-only accounts (SG-REUSE).
- **Data**:
  - Events are grouped by **send date**, not event date, so recent days keep rising as opens and clicks arrive.
  - All times in **UTC**.
  - **13-month** aggregate retention, with history starting **2026-08-20** (FLAG: date ranges before that are empty).
  - Recipient-level history isn't exposed. That's Logs only.
- There's no Insights API for Twilio Email (GAP). The changelog says existing SG Stats pages and APIs are unchanged, but those are SendGrid.

### 5.5 API statuses (comms.twilio.com) and how they map
Sources: api/overview (2026-07-17), reference/mail-send-resource (2026-06-05), reference/email-operation-resource (2026-05-06).

- Email `status` values:
  - `SCHEDULED`
  - `QUEUED`
  - `SENT`: sent to the recipient's mail server
  - `DELIVERED`: receiver confirmed
  - `UNDELIVERED`: "sent by Twilio but wasn't delivered"
  - `OPENED`
  - `FAILED`: "processing failed inside Twilio"
  - `CANCELED`
  - `INBOUND`
- Operation `status`: `SCHEDULED`, `PROCESSING`, `COMPLETED`, `CANCELED`.
- Operation `stats`: `total`, `recipients`, `attempts`, `scheduled`, `queued`, `sent`, `delivered`, `opened` (unique recipients), `undelivered`, `failed`, `canceled`.
  - Errors: `GET /Emails/Operations/{operationId}/Errors`.
  - Per-recipient detail for multi-recipient emails: `GET /Emails/{emailId}/Receipts`. Referenced, but there's no reference page (GAP).
- List filters:
  - `GET /v1/Emails`: `operationId`, `startDate`, `endDate`, `status`, `tags` (`key:value;key2:value2;`, AND-match), `pageToken`, `pageSize` (1–1000, default 50).
  - `GET /v1/Emails/Operations`: `startDate`, `endDate`, `status`, `pageToken`, `pageSize`.
- **Retention: 7 days** after creation for Email and Operation resources. "Requests for older records may yield incomplete results."
- **Mapping to SendGrid event vocabulary** (inferred; **GAP**, no official mapping table):

| SendGrid / Logs / Insights event | Likely comms status | Confidence |
|---|---|---|
| processed | QUEUED → SENT | medium |
| delivered | DELIVERED | high |
| deferred | stays SENT/QUEUED during 72h retries | low |
| bounce (hard) | UNDELIVERED | medium |
| blocked (soft, incl. 72h-deferral expiry) | UNDELIVERED | medium |
| dropped (suppressed) | UNDELIVERED or FAILED? | **unknown** |
| open | OPENED | high |
| click / spam report / unsubscribe | no comms status | — (Logs/Insights only) |
| internal validation error | FAILED | medium |

  - Ask Product how drops of suppressed addresses surface in the API. It's an important operational question.
- Comms HTTP errors:
  - `202` accepted.
  - `400` (returns as many validation issues as possible).
  - `404`.
  - `429` (honor `Retry-After`).
  - `500` ("Don't retry the request").
  - `503` (honor `Retry-After`).
- Request limits: 10 MB total including attachments, 10,000 recipients, 10 tags (key ≤128, value ≤256; `[A-Za-z0-9._~-]`).

### 5.6 Event delivery (webhooks / Event Streams) — GAP
- The **Event Streams event-types catalog** (/docs/events/event-types-overview, mod 2026-11-04) has **no Email product** and no `com.twilio.email.*` types. The only email-related entries are A2P "Brand Registration 2FA Email / Contact Email". An "event type request" link exists.
- No Twilio Email status-callback or webhook config appears in the docs, the comms schema (no `statusCallback` field), or the Settings page. The Settings "Event" tab only forwards bounce and spam **emails**.
- Yet SendGrid-ported concept pages refer to the "**Event Webhook**":
  - Deferrals page: "Depending on the deferral type, the Event Webhook might generate some noise".
  - Apple page: `sg_machine_open` "using the webhook".
  - Blocklists page: "monitor your email activity or webhook data".
  - These are SG-REUSE and possibly misleading.
- The dev-kit skill says "configure Event Webhooks via Console", but it's unverified and the skill is stale elsewhere.
- Booklet guidance: today, per-message tracking means polling `GET /v1/Emails?operationId=` or `/Emails/{id}` within 7 days, plus Console Logs and Insights. Push events are an open question for Product.
- Event Streams facts for the general booklet: at-least-once delivery, up to 4h queueing, events may arrive out of order, 100 sinks / 100 subscriptions, free, 7-day app-log retention.

### 5.7 Deferrals and retry
Source: /docs/email/concepts/deliverability/deferrals (mod 2026-05-06).

- **External** deferrals come from inbox providers. **Internal** (preemptive) deferrals come from Twilio, to protect reputation and limits.

| Message | Type | Remedy |
|---|---|---|
| IPs reached ISP-suggested hourly limits | External | exceeded warmup limits; reduce rate |
| IPs were throttled by recipient server | External | no action |
| IPs reached ISP-suggested max connection limits | Internal | no action |
| IPs reached max port limit | Internal | add IPs |
| IP reached max connection limit | Internal | add IPs |

  - The table labels "hourly limits" as External, though it describes Twilio warmup throttling. Possibly mislabeled. Minor CONFLICT.
- **Retry: up to 72 hours with exponential backoff**, after which the message becomes `blocked`. The warmup page says retries come ~every 15 min after quick retries when the shared pool is saturated.
- Measure impact with **end-to-end time** = `delivered` − `processed` timestamps. Many deferrals with low EE time means low impact.
- API tip (overview): schedule at off-peak minutes (e.g. `10:53`, not `11:00`) to reduce deferrals.

### 5.8 Reputation score
- Glossary (email-reputation-score): "To find your **Email account reputation score**, log in to your Twilio Console account. When your Twilio Email dashboard appears, the email reputation score can be found **on the left**."
- It's an approximation from basic MBP metrics. Formula and thresholds aren't documented (GAP). SendGrid's Reputation % is a weighted bounce/spam-report metric, and SG SEQ isn't available for Twilio Email.

---

## 6. Mailbox-provider requirements (as Twilio Email docs state them)
Source: /docs/email/concepts/inbox-provider-insights/* (all mod 2026-05-06).

| Provider | Domains | SPF | DKIM | DMARC | Blocklist | FBL |
|---|---|---|---|---|---|---|
| Google | gmail.com, googlemail.com, Workspace | Req | Req | >5,000/day | proprietary | GPT + `Feedback-ID` header |
| Yahoo | yahoo.com (+aol, att.net, comcast.net, verizon.net infra; legacy ymail) | Req | Req | >5,000/day | Spamhaus | DKIM-based FBL; Twilio receives it; **2 DKIM signatures** applied |
| Microsoft Outlook | hotmail, outlook, live, msn | Req | Req | >5,000/day | proprietary (+ Return Path per overview) | JMRP (+SNDS) |
| Microsoft 365 | `*.mail.protection.outlook.com` MX | admin | admin | admin | proprietary | no DMARC forensic (ruf) reports |
| Apple iCloud | icloud.com, me.com, mac.com | Req | Req | >5,000/day | Proofpoint | none |
| Orange | orange.fr, wanadoo.fr | Req | Req | **>1,000/day** | own + Abusix, Spamhaus, Cloudmark | Signal Spam (Twilio **doesn't** subscribe) |

- Provider-specific notes:
  - **Orange**: spam rate **≥0.6%** risks throttling or blocks.
  - **Yahoo** defers more than other providers, especially when mail departs from established patterns.
  - **Microsoft** is especially sensitive to recipients unengaged for **6 months**. Set sunset policies.
- Bounce strings quoted:
  - Google: `550 5.7.40 ... From: header ... isn't aligned with either the authenticated SPF or DKIM organizational domain`.
  - Microsoft: `550; 5.7.15 Access denied, sending domain doesn't meet the required authentication level`.
    - **Likely typo**: Microsoft's documented code is `550 5.7.515`. Verify before printing.
- **CONFLICT (internal)**: the overview page's FBL list says "Microsoft doesn't offer a FBL", but the Microsoft page describes JMRP (a junk-reporting FBL) "integrated into SNDS", with feedback "within as little as 72 hours".
- **CONFLICT/omission vs actual 2024–2025 bulk-sender rules** (outside knowledge, not in Twilio Email docs):
  - Google and Yahoo require **one-click unsubscribe (RFC 8058)** for bulk marketing mail, honoring unsubscribes within **2 days**, and a spam rate under **0.3%** (target <0.1%) in Postmaster Tools.
  - Google requires **SPF *or* DKIM for all senders**, and SPF *and* DKIM *and* DMARC (with alignment) for bulk senders (5k+/day).
  - Twilio Email docs say "SPF and DKIM required at any volume" (stricter than Google's literal rule) and omit both the one-click and spam-rate requirements.
  - Microsoft has enforced a similar >5k/day authentication rule since May 2025.
  - The booklet should add these explicitly with an "outside Twilio Email docs" caveat. The SendGrid list-unsubscribe doc confirms the Gmail/Yahoo one-click requirement.
- Twilio Email Policy's 10-day opt-out SLA is looser than Google/Yahoo's 2 days for bulk senders. Advise 2 days. That's a CONFLICT between policy and MBP rules; it's not illegal, but it risks deliverability.

### 6.1 Blocklists
Sources: /docs/email/concepts/deliverability/blocklists (2026-07-17), /blocklist-provider-insights (2026-10-08).

- Shared IPs:
  - Twilio monitors and remediates "if delisting is possible".
  - Spamhaus on shared IPs: Twilio and Spamhaus are already working on it, so don't open a ticket.
  - Twilio can't move you to another pool because of a listing.
  - These sections are headed "**Trial and Essentials plans**", which are SendGrid plan names (SG-REUSE). Twilio Email has no plans.
- Dedicated IPs: you file the delisting yourself and Twilio can assist. Domain listings need the domain admin. Delistings without remediation get harder after the 2nd or 3rd time.
- Providers covered, with example bounce strings and inquiry links:
  - **Spamhaus** (SBL; Twilio proactively contacts listed customers).
  - **Proofpoint**: list hygiene. Allow 72h, then email postmaster@proofpoint.com. rDNS and custom link branding recommended.
  - **Cloudmark** (CSI; `*.cloudfilter.net` MX).
  - **SpamCop**: auto-releases after 24h, no delisting requests.
  - **Microsoft Outlook** (S3140; reply to the first email rather than reopening a ticket).
  - **Microsoft 365** (5.7.606-649).
  - **Abusix** (URL listings).
  - **Return Path / Validity RPBL**.
  - **Vade Secure**.
  - **MIPSpace**: targets all bulk mail. Transactional-only senders can request exclusion.
  - **UCE Protect**: Twilio takes no action because of paid "Express Delisting" (RFC 6471 §2.2.5).

---

## 7. Reputation best practices (Twilio Email concept pages)
Source: establish-maintain-reputation (2026-07-17), email concepts (2026-05-06).

- **Address collection**:
  - Opt-in only (affirmative consent), double opt-in, CAPTCHA on forms.
  - Purchased or third-party lists violate the Twilio AUP.
- **Authentication**: SPF, DKIM and DMARC. Google, Yahoo and Microsoft require a DMARC policy. Test with all sending domains.
- **Warm up** new IPs, manually or automatically.
- **Consistent volume**: for big campaigns, ramp over days or weeks, then ramp back down.
- **Sunset policies**: reduce frequency to unengaged recipients, then remove them. Risks of not doing so: reputation blocks, complaints, spam traps.
- **Honor unsubscribes and spam reports**: CAN-SPAM, CASL, GDPR. Unsubscribe clickers go to the global unsubscribe list. Spam reporters are added to suppressions.
- Glossary spam-reports: "Make the unsubscribe button more prominent than the report spam button." If a Twilio customer sends spam, report it and "Twilio bans their account immediately."
- **Account security** (secure-account, 2026-07-17):
  - Store API keys in a vault or `.env`, never in GitHub, and never run production in debug mode.
  - Rotate keys at least **quarterly**. Rotate immediately on any exposure and delete unused keys.
  - **IP Access Management (IPAM)**, 2FA, SSO (Okta/AD).
  - Patch CMS plugins (WordPress/Joomla/Drupal).
  - Account takeover (ATO) is the main abuse risk.
- Auth note:
  - The getting-started page and mail-send examples use `-u $TWILIO_API_KEY:$TWILIO_API_SECRET`.
  - Reference-page curl examples use `$TWILIO_ACCOUNT_SID:$TWILIO_AUTH_TOKEN`.
  - Both are HTTP Basic. Recommend API keys, which also show up as "API Key ID" in Logs filters.

---

## 8. Compliance

### 8.1 Twilio Email Policy (service-specific terms)
URL: twilio.com/en-us/legal/service-country-specific-terms/email. Last updated **2026-04-09**. It supplements the Twilio AUP and covers "Email Services". SendGrid isn't named in the text.

- **Consent**:
  - Transactional email is exempt.
  - All other email needs **affirmative consent** that is freely given per recipient **per sender**, informed and unambiguous. No blanket or third-party consent.
  - Recipients must be told the sender identity, how their address will be used, the topics, and how to withdraw.
  - Consent is limited to the agreed subject and **can't be transferred** to affiliates.
  - **Re-consent** is needed after an "extended period of non-engagement" (no number given).
- **Records**: keep proof of consent until it's withdrawn. Provide it on written request, including the date and method of collection.
- **Identification**: accurate sender, and non-deceptive subjects. Promotions must be identifiable as promotions.
- **Opt-out** (non-transactional mail):
  - Include a physical mailing address, a clear unsubscribe link and a privacy policy link.
  - Honor opt-outs within **10 days** or sooner if the law requires.
  - Don't mail again without new consent.
- **Prohibited content**:
  - Pornography and sexually explicit material.
  - Escort, mail-order-bride and marriage-broker services.
  - Unapproved health or cure claims.
  - Prescription-drug ads.
  - Phishing, chain letters, pyramid schemes and malware.
- **Prohibited practices**:
  - Purchased or rented lists, and unsolicited bulk mail.
  - Scraped addresses, or role aliases (info@) without consent.
  - Sending to **SMS gateways**.
  - Unauthorized third-party domains.
  - **Tracking pixels/cookies before legally required consent**.
  - Snowshoeing and waterfalling.
  - Falsified headers.
  - **Security testing / simulated phishing**.
  - Excessive free-trial accounts.
- **Enforcement**: case by case. Signals include MBP or law-enforcement complaints, an "unreasonable number" of spam complaints, and excessive or slow-to-resolve blocklistings. **No numeric thresholds.** (The dev-kit skill's bounce <1%/2% and complaint <0.08%/0.1% thresholds are skill heuristics, not Twilio Email policy.)
- **Age gating**: alcohol, firearms, gambling, tobacco, cannabis and adult content require age verification, with proof on request.
- **Account duties**: prevent unauthorized access, and detect and remove violating end users or customers (ISV obligation).
- Suspension procedure isn't described on this page; it falls under the AUP/ToS (GAP).

### 8.2 Account review / onboarding gates
- No documented Twilio Email account review, sending-limit ramp or vetting process. GAP. SendGrid has account review and reputation-based limits.
- Trial (pricing page): **30-day trial, 100 free emails/day**. Adding a payment method moves the account to $0.0013/email.
  - SendGrid's trial differs: 60 days, 100/day.

### 8.3 HIPAA
- "Architecting for HIPAA on Twilio" PDF: "**the Email channel is not HIPAA eligible at this time**." SendGrid can't be used in HIPAA-eligible flows, and Flex Email isn't eligible.
- The HIPAA Eligible Services list (updated 2026-06-30) doesn't include email.
- Booklet guidance: no PHI in Twilio Email content, subjects, tags or headers.

### 8.4 Data retention summary

| Data | Retention | Source |
|---|---|---|
| Email & Operation API resources | 7 days | API reference |
| Email Logs search | 30 days | error 72020 (+ SG Email Logs API) |
| Email Insights aggregates | 13 months (from 2026-08-20) | Insights |
| Invalid email reports | 30 days | glossary invalid-email |
| Other suppressions | not stated | GAP |
| Event Streams app logs (general) | 7 days | /docs/events |
| Consent proof (customer obligation) | until withdrawn | Email Policy |

### 8.5 GDPR / data residency / regions
- Docs cite GDPR, CAN-SPAM and CASL as unsubscribe and consent drivers.
- **No Twilio Email region or data-residency statement exists.** GAP.
  - The `comms.twilio.com` API has no regional host documented.
  - Dedicated IPs show a "Region" field and filter in Console, but the values aren't documented.
- SendGrid comparison:
  - SG has EU data residency (`api.eu.sendgrid.com`, EU-pinned subusers, EU IPs and domains on Pro+).
  - The SG Email Logs API keeps EU-subaccount logs in the EU.
  - SG allow-list data is US-stored.
  - None of this is stated for Twilio Email.

---

## 9. Twilio Email vs SendGrid: deliverability/ops comparison

| Area | Twilio Email | SendGrid | Note |
|---|---|---|---|
| Send API | `POST comms.twilio.com/v1/Emails` (async, 202 + operationId) | `POST api.sendgrid.com/v3/mail/send` (202, sync accept) | different shapes |
| Auth | Basic (API key SID/secret or Account SID/Auth Token) | Bearer `SG.` key | |
| Domain auth records | 3 CNAME (return path, `sel`, `sel2`) + DMARC TXT `p=none` | 3 CNAME (`em`, `s1`, `s2`) automated; or MX+3 TXT manual | TE always CNAME; DMARC TXT included |
| Automated DNS | Entri / Domain Connect, ~55 providers | Domain Connect (GoDaddy etc.) | |
| Domain limit | 5 assignments per account | 3,000 per user/subuser | CONFLICT |
| Link branding | via domain wizard SSL toggle; 1 branded link/account (API) | separate wizard; 3,000 | |
| Valimail | toggle in Console | manual `rua` add | |
| rDNS | undocumented | documented; needed for IP pools | GAP |
| Shared IP | 1M emails/month/account cap | reputation-based daily limits | |
| Dedicated IPs | up to 5; price undocumented | 1 included Pro+, add more | |
| Auto warmup | 41 days; shared-pool overflow | 41-day-style schedule; needs another warm IP | difference |
| Overflow config | Default pool → shared, or shared only; subaccount override | n/a in same form | |
| IP pools | `default` + up to 100; `ipPoolName` | up to 100; `ip_pool_name` | SG-REUSE |
| Suppressions | Blocks, Bounces, Global Unsub, Invalid, Spam; groups (API, new) | same + group unsubscribes UI/API | |
| Bypass | account Address Allow List only | per-message bypass_* + allow list | |
| Tracking settings | undocumented | Settings > Tracking + per-message | GAP |
| List-Unsubscribe | undocumented; set via `headers` | auto with subscription tracking | GAP |
| Events push | none documented (no Event Streams types) | Event Webhook (1–5 by plan) | GAP |
| Logs | Monitor > Logs > Email; 30 days | Email Activity 3/7 days; Email Logs API 30 days | |
| Insights | Monitor > Insights > Email; shared product | same product in SG Console | identical |
| SEQ score | none | yes | |
| Reputation score | Console dashboard (left side) | Reputation % | |
| Price | $0.0013/email flat; 30-day 100/day trial | plans from $19.95/mo; 60-day 100/day trial | |
| HIPAA | not eligible | not eligible | |
| EU residency | undocumented | available | GAP |

---

## 10. Consolidated CONFLICTS

1. **Scheduling window**: API overview, Mail Send and reference say up to **7 days** ahead. Error **72022** (mod 2026-12-11) says "at most **72 hours** ahead", mentions an "envelope's `sendAt`", and says to submit within 72h of send time. This is likely a new limit or new API shape (envelopes). FLAG: verify before publishing.
2. **Retention**: Email/Operation API **7 days** vs Logs search **30 days**. They're consistent only if they're different data stores. Explain both.
3. **Blocks**: Insights says "future mailings OK". Deferral glossary says the address goes on the "Block Suppression list". Suppressions page lists Blocks as a suppression. Deferral page says 72h expiry → `blocked`.
4. **Microsoft FBL**: overview page says "Microsoft doesn't offer a FBL" vs the Microsoft page's JMRP description.
5. **Domain-auth Console path**: "Settings > Sender Authentication" (reputation page, SG wording) vs "Communications > Email > Domains" (domains page).
6. **Settings page**: "two email settings" vs three tabs. "includes one Dedicated IP address called `default`" is likely meant to be the default IP pool.
7. **Warmup fallback**: "If you lack other available IP addresses, Twilio retries ... for 72 hours" vs "If none are available, messages overflow to shared Twilio IP pools" and the Overflow behavior setting.
8. **Plan names**: blocklist page uses SendGrid plan tiers (Trial/Essentials, Pro/Premier). Twilio Email has flat pricing with no plans.
9. **Webhook references**: concept pages cite the Event Webhook and `sg_machine_open`, but no Twilio Email webhook or Event Streams type exists.
10. **Domain/link limits**: 5 domains and 1 branded link per account (Twilio Email API errors) vs 3,000/3,000 (SendGrid).
11. **Provider rules**: Twilio Email docs say SPF+DKIM are required at all volumes and omit one-click unsubscribe and the 0.3% spam threshold, compared with the published Google/Yahoo rules. The Microsoft code "5.7.15" is likely "5.7.515".
12. **Opt-out SLA**: Twilio Email Policy says 10 days vs Gmail/Yahoo bulk-sender guidance of 2 days.
13. **Twilio dev-kit skill (`twilio-email-deliverability-advisor` v0.3.1)** claims "Dedicated IP is not available on the standard Twilio Email API", "No IP pool management UI", and "No platform-enforced warmup ... (unlike SendGrid's 41-day automated warmup)". All of these are contradicted by the 2026-08-06 and 2026-11-10 changelogs and the Settings and warmup docs. The skill is stale; don't cite it.
14. **Deferral table**: "IPs reached ISP-suggested hourly limits" is labeled External, but it describes Twilio warmup throttling.
15. **Policy vs tracking**: the policy bans tracking pixels before legally required consent, but Twilio Email documents no way to turn open tracking off.

## 11. Consolidated GAPS (ask Product/Support)

- Push events for Twilio Email (webhook or Event Streams `com.twilio.email.*`). Today there's nothing documented.
- Open, click and subscription tracking controls (Console or API) and their defaults. Auto List-Unsubscribe / RFC 8058 one-click.
- How suppression drops surface in API status (`UNDELIVERED` vs `FAILED`), and how to attach a send to an unsubscribe group.
- Reference pages for the new `api.twilio.com/v1/Email/*` management API: Domains, AutomatedDns, BrandedLinks, IpPools/IpAssignments, Suppressions/Groups, allowed addresses, Settings, Logs search (query grammar, max span). Also `/Emails/{id}/Receipts` and `/Operations/{id}/Errors` schemas.
- Dedicated IP price, permissions needed to purchase, the "Region" values, rDNS automation.
- Behavior at the shared-pool 1M/month cap, and whether overflow counts toward it.
- Retention for bounce, block and spam suppression lists, and subaccount scoping of suppressions, logs and settings.
- What the Valimail toggle actually changes in DNS.
- Data residency or an EU option for Twilio Email.
- Account review or sending-limit ramp for new Twilio Email accounts. Numeric enforcement thresholds.
- Mapping of "Category" (Logs/Insights) to comms `tags`.
- Reputation score formula.
- Console path for the Suppressions page.

---

## 12. Suggested booklet chapter skeleton (deliverability and ops)

1. Security → Reputation → Deliverability (the docs' own framing).
2. Authenticate your domain:
   - 4 records, automated vs manual (one-way choice).
   - Valimail, SSL.
   - DMARC `p=none`, then plan your own progression.
3. Choose IP strategy:
   - Shared (1M/mo; good for low or sporadic volume) vs dedicated (≤5; consistent volume over a 30-day window).
   - 41-day warmup table, overflow settings, pools and `ipPoolName`.
4. Keep lists clean:
   - The 5 suppression lists.
   - Allow list (use with care).
   - DIY List-Unsubscribe headers.
   - Sunset at ~6 months (Microsoft).
5. Watch your mail:
   - API status (7 days).
   - Logs (30 days, 11 filters).
   - Insights (3 dashboards, 7 classifications, machine opens, UTC, by send date).
   - Deferral EE time.
6. Provider rules cheat sheet: table from section 6, plus the Google/Yahoo one-click and 0.3% caveat.
7. Blocklists playbook: shared vs dedicated responsibilities, provider-by-provider.
8. Compliance:
   - Email Policy (consent, 10-day opt-out, prohibited practices).
   - Not HIPAA eligible.
   - Retention table.
   - No residency documentation.
9. Twilio Email vs SendGrid table (section 9) plus open questions (section 11).

---

## Sources (with dateModified where available)

Twilio Email docs (raw `.md`):
- https://www.twilio.com/docs/email — 2026-08-20
- https://www.twilio.com/docs/email/concepts — 2026-05-06
- https://www.twilio.com/docs/email/concepts/security/email-authentication — 2026-07-17
- https://www.twilio.com/docs/email/concepts/security/secure-account — 2026-07-17
- https://www.twilio.com/docs/email/concepts/reputation/establish-maintain-reputation — 2026-07-17
- https://www.twilio.com/docs/email/concepts/reputation/warm-up-ip-addresses — 2026-08-07
- https://www.twilio.com/docs/email/concepts/reputation/shared-ip-addresses — 2026-12-10
- https://www.twilio.com/docs/email/concepts/deliverability/deferrals — 2026-05-06
- https://www.twilio.com/docs/email/concepts/deliverability/unsubscribes — 2026-05-06
- https://www.twilio.com/docs/email/concepts/deliverability/blocklists — 2026-07-17
- https://www.twilio.com/docs/email/concepts/deliverability/blocklist-provider-insights — 2026-10-08
- https://www.twilio.com/docs/email/concepts/inbox-provider-insights — 2026-05-06
- https://www.twilio.com/docs/email/concepts/inbox-provider-insights/google — 2026-05-06
- https://www.twilio.com/docs/email/concepts/inbox-provider-insights/yahoo — 2026-05-06
- https://www.twilio.com/docs/email/concepts/inbox-provider-insights/microsoft — 2026-05-06
- https://www.twilio.com/docs/email/concepts/inbox-provider-insights/apple — 2026-05-06
- https://www.twilio.com/docs/email/concepts/inbox-provider-insights/orange — 2026-05-06
- https://www.twilio.com/docs/email/security/domains — 2026-09-25
- https://www.twilio.com/docs/email/suppressions — 2026-07-17
- https://www.twilio.com/docs/email/settings — 2026-12-10
- https://www.twilio.com/docs/email/logs — 2026-11-05
- https://www.twilio.com/docs/email/insights — 2026-11-05
- https://www.twilio.com/docs/email/api/getting-started — 2026-08-20
- https://www.twilio.com/docs/email/api/overview — 2026-07-17
- https://www.twilio.com/docs/email/api/mail-send — 2026-08-20
- https://www.twilio.com/docs/email/api/errors — 2026-05-06
- https://www.twilio.com/docs/email/api/reference/mail-send-resource — 2026-06-05
- https://www.twilio.com/docs/email/api/reference/email-operation-resource — 2026-05-06

Glossary (Twilio Email-scoped):
- https://www.twilio.com/docs/glossary/blocks — 2026-05-06
- https://www.twilio.com/docs/glossary/bounces — (n/d)
- https://www.twilio.com/docs/glossary/deferrals — 2026-05-06
- https://www.twilio.com/docs/glossary/invalid-email — 2026-05-06
- https://www.twilio.com/docs/glossary/spam-reports — 2026-05-06
- https://www.twilio.com/docs/glossary/unsubscribes — 2026-05-06
- https://www.twilio.com/docs/glossary/ip-warmup — 2026-05-06
- https://www.twilio.com/docs/glossary/email-reputation-score — 2026-05-06
- https://www.twilio.com/docs/glossary/domain-authentication — 2026-05-06
- https://www.twilio.com/docs/glossary/suspicious-sender — 2026-07-20
- https://www.twilio.com/docs/glossary/spf — 2026-10-22
- https://www.twilio.com/docs/glossary/dmarc — (n/d)

Error dictionary (Twilio Email management API evidence), all 2026-12-09 except as noted:
- https://www.twilio.com/docs/api/errors/72001 through /72005 (domains, automated DNS)
- https://www.twilio.com/docs/api/errors/72006 (2026-12-10), /72007, /72008, /72009 (branded links)
- https://www.twilio.com/docs/api/errors/72010 through /72013 (IP pools)
- https://www.twilio.com/docs/api/errors/72014 through /72018 (suppression groups, allowed addresses)
- https://www.twilio.com/docs/api/errors/72019, /72020 (logs search)
- https://www.twilio.com/docs/api/errors/72021 (settings)
- https://www.twilio.com/docs/api/errors/72022 — 2026-12-11 (scheduling 72h)

Event Streams:
- https://www.twilio.com/docs/events — (n/d)
- https://www.twilio.com/docs/events/event-types-overview — 2026-11-04

Changelog, pricing, legal:
- https://www.twilio.com/en-us/changelog (Twilio Email GA 2026-05-05; Native High-Volume Delivery beta 2026-10-15; Email Insights GA 2026-11-05; via search snippets)
- https://www.twilio.com/en-us/changelog/dedicated-ips — 2026-08-06
- https://www.twilio.com/en-us/changelog/multiple-ip-purchase-and-ip-overflow-logic — 2026-11-10
- https://www.twilio.com/en-us/products/email-api/twilio-pricing — "current as of October 2026"
- https://www.twilio.com/en-us/products/email-api/pricing — SendGrid plans (comparison)
- https://www.twilio.com/en-us/legal/service-country-specific-terms/email — last updated 2026-04-09
- https://www.twilio.com/content/dam/twilio-com/global/en/other/hipaa/pdf/Architecting-for-HIPAA.pdf — (via search; "Email channel is not HIPAA eligible")
- https://www.twilio.com/content/dam/twilio-com/global/en/other/hipaa/pdf/HIPAA-Eligible-Services.pdf — updated 2026-06-30 (via search)
- https://docs-resources.prod.twilio.com/documents/Generic_IP_Warmup_Schedule.pdf

SendGrid docs used for comparison:
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-domain-authentication
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/dkim-records
- https://www.twilio.com/docs/sendgrid/ui/sending-email/dmarc
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-link-branding
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/dedicated-ip-addresses
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/ip-pools
- https://www.twilio.com/docs/sendgrid/api-reference/ip-pools
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/tracking
- https://www.twilio.com/docs/sendgrid/ui/sending-email/list-unsubscribe
- https://www.twilio.com/docs/sendgrid/ui/sending-email/subscription-tracking
- https://www.twilio.com/docs/sendgrid/api-reference/suppressions-unsubscribe-groups
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/event
- https://www.twilio.com/docs/sendgrid/api-reference/email-logs — 2026-10-23
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-insights/data-freshness — 2026-11-05
- https://www.twilio.com/docs/sendgrid/onboarding/email-api/build-and-test-your-application

Secondary (not authoritative):
- twilio-developer-kit plugin v0.3.1 skill `twilio-email-deliverability-advisor` (stale; see Conflict 13)
- https://aws.amazon.com/marketplace/pp/prodview-dp5xcsvbvixai (SendGrid extra-IP $0.041/hr; SendGrid only)
