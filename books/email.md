---
id: email
storage: email
order: 4
icon: 📧
short: Twilio Email
hero: Twilio Email,<br>end to end
blurb: Email in the Twilio Console, from first send to deliverability troubleshooting: domain authentication, dedicated IPs and warmup, the Email API and Liquid, Operations, suppressions, Email Logs and Insights, Memory profiles, the Gmail, Yahoo and Microsoft sender rules, and where SendGrid and Segment still fit. Built from the twilio.com/docs/email tree and about 120 related docs and changelog entries.
search_hints: comms.twilio.com|operationId|5.7.515
---
# Twilio Email: the onboarding book

Built 2026-12-11 from Twilio's [Twilio Email docs](https://www.twilio.com/docs/email) (all 34 pages of the tree), the Communications API spec, the trial, Audiences, Bulk Messaging, Conversation Memory, Verify, Flex and Segment docs, the Twilio changelog, the Twilio Email Policy, and the Gmail, Yahoo and Microsoft sender pages. It has the same structure as the Messaging, Flex and WhatsApp booklets.

**How to use it**
- Work through one chapter at a time. Each chapter has knowledge nuggets, code, gotchas and a self-check. Each part ends with a quiz, and there's a final exam.
- **Four interactive tools** are the hands-on part:
  - a **domain authentication record builder and SPF/DMARC checker** (Chapter 3)
  - a **dedicated IP warmup planner** with shared-pool overflow (Chapter 7)
  - an **email program health check** against the Gmail, Yahoo and Microsoft rules (Chapter 15)
  - a **"what does Email Logs show for this?" response sorter** (Chapter 16)
- **Find it in the Console** cards show where each feature lives in the **new Twilio Console** (`1console.twilio.com`), according to the docs.
- ⚠️ **CONFLICT** marks places where Twilio's docs disagree. ⚠️ **NOT DOCUMENTED** marks questions the docs don't answer; take those to Twilio before promising anything. Appendix C lists both.
- **Scope.** This book is about **Twilio Email**, the email channel in the Twilio Console (`comms.twilio.com`). It covers **SendGrid** and **Segment** only where they overlap: shared infrastructure, shared dashboards, and Twilio products that still send email through SendGrid. Chapter 13 draws the line.
- **A very new product.** Twilio Email went GA in May 2026, and its docs still carry SendGrid wording in places. Where a Twilio Email page describes something only SendGrid has (an "Event Webhook", plan names), this book says so.

---

## Contents

**Part I: Foundations**
1. What Twilio Email is, and where it lives
2. How an email is delivered: statuses, events and suppressions
3. Authentication: SPF, DKIM and DMARC

**Part II: Set up in the Twilio Console**

4. The new Console, the trial and pricing
5. Accounts, subaccounts and API keys
6. Authenticate your domain
7. Shared and dedicated IPs, pools, overflow and warmup

**Part III: Build**

8. Sending with the Email API
9. Personalization with Liquid, tags and scheduling
10. Tracking sends: Operations, Email resources and polling
11. Suppressions, unsubscribes and the Address Allow List
12. Profiles and Audiences: sending to Conversation Memory
13. Email across Twilio: what uses Twilio Email, and what still uses SendGrid

**Part IV: Operate**

14. Email Logs and Email Insights
15. Mailbox provider rules: Gmail, Yahoo and Microsoft
16. Bounces, blocks and deferrals
17. Blocklists and reputation
18. Consent, content and the Twilio Email Policy
19. Deliverability playbook: diagnosing a drop

**Part V: Capstone**

20. Capstone: Twilio Email in 30 minutes

**Quizzes:** a 5-question review after each of Parts I–IV, plus a 12-question final exam after the capstone.

Appendix A: Numbers cheat sheet · Appendix B: Timeline · Appendix C: Conflicts and gaps in the docs · Appendix D: Source index

---

# Part I: Foundations

## Chapter 1: What Twilio Email is, and where it lives

**Why it matters:** customers hear "Twilio email" and think of SendGrid. Twilio Email is a separate product with its own Console, API, credentials, pricing and limits. Knowing which one a customer is on is the first question in every conversation.

### 1.1 The product in one paragraph
Twilio Email lets you "send transactional and marketing email with domain authentication, delivery tracking, and a scalable API." It went **GA on May 5, 2026**, alongside the new Twilio Console, and was announced at SIGNAL the next day. It lives **only in the new Twilio Console**, bills on the **same Twilio invoice** as SMS and Voice, and uses **Twilio account credentials**. The API host is `comms.twilio.com`, which it shares with the Bulk Messaging API.

- ⚠️ **CONFLICT:** the changelog dates GA May 5, 2026; the press release and SIGNAL blog say May 6.
- ⚠️ **CONFLICT:** the pricing FAQ describes Twilio Email as sending "**transactional** emails"; the docs home says "transactional and marketing." Positioning is transactional-first: there are no campaign, template or contact-list tools.

### 1.2 Built on SendGrid, but not SendGrid
Twilio's own words: Twilio Email is "built on SendGrid technology" and "built off the same powerful email infrastructure as Twilio SendGrid, but these are two separate tools for different purposes." It "does not replace Twilio SendGrid, which remains as a leading email platform for high-volume transactional and marketing emails."

The shared engine shows through:
- Domain authentication records point at `*.sendgrid.net` (Chapter 6).
- The headers you can't override include SendGrid's `x-sg-id` and `x-sg-eid`.
- **Email Logs** and **Email Insights** are the same product in both Consoles (Chapter 14).
- Bounce classifications, the warmup schedule and the suppression lists match SendGrid's.

| | **Twilio Email** | **Twilio SendGrid** |
|---|---|---|
| Console | New Twilio Console (`1console.twilio.com`) | SendGrid app (`app.sendgrid.com`) |
| API | `comms.twilio.com/v1/Emails` | `api.sendgrid.com/v3/mail/send` |
| Credentials | Twilio API key SID + secret (HTTP Basic) | SendGrid `SG.` API key (Bearer) |
| Pricing | $0.0013 per email, no plans | Plans from $19.95/month |
| Templating | Liquid, inline | Handlebars dynamic templates |
| Recipients per request | 10,000 | 1,000 |
| Delivery events | Poll the API, or Logs and Insights | Event Webhook (push) |
| Extras | Memory profile recipients, Audiences (beta) | SMTP, Inbound Parse, Marketing Campaigns, validation, EU residency |

:::nugget Ask which endpoint they call
"We use Twilio for email" can mean either product. A SendGrid `SG.` key fails on `comms.twilio.com`, and a Twilio API key fails on `api.sendgrid.com`. The two have different limits, templating and tracking. Settle it in the first five minutes by asking what URL their code posts to, or which Console they log into.
:::

### 1.3 How email works, in brief
1. Your app calls `POST https://comms.twilio.com/v1/Emails`. Twilio returns `202 Accepted` and an **operation** to track.
2. Twilio's mail servers look up each recipient domain's **MX record** and offer the message over SMTP.
3. The receiving server checks the connecting IP, **SPF**, **DKIM** and **DMARC** (Chapter 3).
4. It answers `250` (accepted), `4xx` ("try later", a **deferral**) or `5xx` ("no", a **bounce** or **block**).
5. The **mailbox provider** (Gmail, Yahoo, Microsoft, Apple) decides where accepted mail goes: inbox, a tab, spam, or deleted.
6. Opens, clicks, unsubscribes and spam reports come back as events you see in **Email Logs** and **Email Insights**.

:::nugget Delivered isn't the inbox
`DELIVERED` means the receiving server said `250`. The provider can still put the message in spam, and Twilio can't see that. Steady delivery with falling opens usually means spam-foldering. Watch engagement in Email Insights and Google Postmaster Tools, not just delivery.
:::

### 1.4 What decides inbox placement
The Twilio Email docs frame it as three layers that build on each other: **Security → Reputation → Deliverability**. "Good security improves reputation, which improves deliverability."
- **Security:** authentication (SPF, DKIM, DMARC), TLS, and protecting your account and keys.
- **Reputation:** how mailbox providers score your **domain** and **IPs** from how recipients react: opens, deletes, complaints, bounces.
- **Deliverability:** the result, inbox placement. Shaped by reputation, list hygiene, consistent volume and content.

### 1.5 What Twilio Email does and doesn't do (December 2026)
| Has | Doesn't have (not documented) |
|---|---|
| Send API with up to 10,000 recipients, Liquid, attachments, custom headers, tags, scheduling up to 7 days, IP pools | `cc`, `bcc` or `replyTo` (and those headers can't be set) |
| Operations and per-email statuses, kept 7 days | A webhook or Event Streams events for email |
| Memory profile recipients; Audiences (private beta) | Stored templates |
| Automated or manual domain authentication | SMTP relay, inbound email, address validation |
| Suppression lists, Address Allow List, bounce and spam forwarding | Open, click or subscription tracking settings |
| Up to 5 dedicated IPs, pools, 41-day automated warmup | A cancel endpoint for scheduled sends |
| Email Logs (30 days) and Email Insights | EU data residency; HIPAA eligibility |

:::console Where Twilio Email lives
- **Console:** the new Twilio Console, `1console.twilio.com`. The **Product Switcher** at the bottom of the left rail jumps to SendGrid, Segment and the legacy Console.
- **Communications → Email → Domains:** domain authentication.
- **Communications → Email → Settings:** Event (bounce and spam forwarding), IP Addresses (dedicated IPs, pools, overflow), Address Allow List.
- **Email → Suppressions:** the suppression lists. ⚠️ The docs don't give the exact rail path.
- **Monitor → Logs → Email** and **Monitor → Insights → Email:** monitoring.
- **What to look at:** whether the customer is in the new Console at all (Email isn't in the legacy Console), and the email reputation score shown on the left of the Twilio Email dashboard.
:::

:::quiz
Q: A customer's code posts to `api.sendgrid.com` with an `SG.` key. Are they on Twilio Email?
A: No, that's SendGrid. Twilio Email posts to `comms.twilio.com/v1/Emails` with Twilio credentials. The products share infrastructure but have separate Consoles, keys, pricing and features.
Q: Name three things SendGrid has that Twilio Email doesn't document.
A: Any three of: an Event Webhook, SMTP relay, Inbound Parse, stored dynamic templates, Marketing Campaigns, address validation, tracking settings, cc/bcc/reply-to, EU data residency.
Q: What are the docs' three layers of deliverability?
A: Security, then reputation, then deliverability. Good security (authentication) improves reputation, which improves inbox placement.
:::

## Chapter 2: How an email is delivered: statuses, events and suppressions

**Why it matters:** Twilio Email describes the same email in **two vocabularies**: API statuses on `comms.twilio.com`, and SendGrid-style events in Email Logs and Insights. There's no official mapping between them. Knowing both, and the suppression lists behind them, is how you read any dashboard or ticket.

### 2.1 The API's view: operations and emails
Every `POST /v1/Emails` creates an **Operation** (`comms_operation_…`) and **Email** resources (`comms_email_…`) for its recipients.

| Operation status | Meaning |
|---|---|
| `SCHEDULED` | Waiting for its `sendAt` time |
| `PROCESSING` | Emails are being created and sent |
| `COMPLETED` | Processing finished (not "everything delivered") |
| `CANCELED` | Canceled |

| Email status | Meaning |
|---|---|
| `SCHEDULED` | Scheduled for future delivery |
| `QUEUED` | Queued for sending |
| `SENT` | Sent to the recipient's mail server |
| `DELIVERED` | The receiving server confirmed delivery |
| `UNDELIVERED` | Sent, but not delivered |
| `OPENED` | The recipient opened it |
| `FAILED` | Failed during processing inside Twilio |
| `CANCELED` | Canceled through an API request |
| `INBOUND` | Received by Twilio from an external source |

- API records are kept **7 days**.
- ⚠️ **NOT DOCUMENTED:** an inbound email feature (despite `INBOUND`) and a cancel endpoint (despite `CANCELED`).

### 2.2 The Console's view: events
Email Logs and Insights use SendGrid's event model:

```text
  POST /v1/Emails ──► 202 + operationId
          │
          ▼
     Processed ───────────────► Dropped     (address on a suppression list: never attempted)
          │
          ▼
   receiving server answers
     ├─ 250 ──────────────────► Delivered ──► Open · Click · Unsubscribe · Spam Report
     ├─ 4xx ──────────────────► Deferred  ──► retried up to 72 h ──► Delivered, or Blocked
     └─ 5xx ──────────────────► Bounced   (bad address: suppressed)
                                Blocked   (reputation, content, policy)
```

| Event | Meaning (from Email Insights) | What happens next |
|---|---|---|
| **Processed** | Accepted for delivery | – |
| **Dropped** | Not attempted: the address is on a suppression list | Remove it from the list to send again |
| **Delivered** | The receiving server accepted it | – |
| **Deferred** | The receiver asked Twilio to try later | Retried within the 72-hour window |
| **Bounced** | Permanent rejection, for example an invalid address | Not retried on future mailings |
| **Blocked** | Rejected for a rate limit, content or reputation | That message isn't retried; future mailings can be attempted |

- ⚠️ **NOT DOCUMENTED:** how the two vocabularies map. A reasonable reading: Delivered ≈ `DELIVERED`, Open ≈ `OPENED`, Bounced and Blocked ≈ `UNDELIVERED`, an internal validation failure ≈ `FAILED`. How a **Dropped** send appears in the API isn't stated. Don't promise a mapping.

### 2.3 Suppressions: Twilio Email's memory
| List | Added when | Effect |
|---|---|---|
| **Bounces** | A permanent rejection | Future sends are dropped |
| **Invalid Emails** | The address fails syntax rules (RFC 3696, 5321, 5322) | Future sends are dropped. Reports kept 30 days |
| **Spam Reports** | A recipient complains through a provider feedback loop | Future sends are dropped |
| **Global Unsubscribes** | The recipient unsubscribed from all mail | Future sends are dropped |
| **Blocks** | A temporary rejection | ⚠️ See below |

- ⚠️ **CONFLICT:** whether blocks stop future sends. Email Insights says that after a block "you can attempt future mailings to the recipient address." The deferral glossary says a message that fails its retries puts the address on the "Block Suppression list." SendGrid, on the same engine, records blocks without suppressing. This book treats blocks as **logged, not suppressing**, and flags it.

:::nugget Bounces fix themselves; blocks don't
A bounce means the address is bad, so Twilio stops mailing it. A block means the provider refused *you*: your authentication, reputation, content or volume. The address is fine, so the next message tries again and fails again. A steady stream of blocks at one provider means something on your side needs fixing.
:::

### 2.4 How long data lives
| Data | Retention |
|---|---|
| API Email and Operation resources | **7 days** |
| Email Logs | **30 days** (the date range tops out at "Last 30 Days") |
| Email Insights aggregates | Designed for 13 months; history starts **August 20, 2026** |
| Invalid email reports | 30 days |
| Other suppression lists | Not documented |

- "7 days" (API) and "30 days" (Logs) are both right: they're different stores. Anything older than 30 days exists only if you saved it.

:::quiz
Q: A ticket says "the API shows UNDELIVERED." What could have happened?
A: The message was sent but not delivered: most likely a bounce or a block. Look the recipient up in Email Logs to see which, and read the SMTP response.
Q: An address hard-bounced Monday. You send to it Wednesday. What happens?
A: It's dropped without a delivery attempt, because it's on the Bounces list.
Q: Why can't you investigate an email from 10 days ago through the API?
A: Email and Operation resources are kept only 7 days. Use Email Logs, which keeps 30 days.
:::

## Chapter 3: Authentication: SPF, DKIM and DMARC

**Why it matters:** Twilio Email won't send from a domain you haven't authenticated, and since 2024 Gmail, Yahoo and Microsoft refuse unauthenticated bulk mail. This is the foundation everything else rests on.

### 3.1 The three protocols
| | What it proves | Where it lives | Checks |
|---|---|---|---|
| **SPF** | The connecting IP may send for the Return-Path domain | TXT on the Return-Path domain: `v=spf1 … ~all` | Envelope From (Return-Path) |
| **DKIM** | The message wasn't altered, and a domain (`d=`) signed it | TXT at `selector._domainkey.domain` | A signature header |
| **DMARC** | SPF or DKIM passed **and aligned** with the visible From; what to do if not | TXT at `_dmarc.domain` | Header From |

### 3.2 How Twilio Email does it
Domain authentication (Chapter 6) creates **four records**:

| Type | Host | Points to | Purpose |
|---|---|---|---|
| CNAME | `<return-path>.example.com` | `<id>.sendgrid.net` | Return path: SPF and bounces |
| CNAME | `<selector>._domainkey.example.com` | `<selector>.domainkey.<id>.sendgrid.net` | DKIM |
| CNAME | `<selector>2._domainkey.example.com` | `<selector>2.domainkey.<id>.sendgrid.net` | DKIM, second selector |
| TXT | `_dmarc.example.com` | `v=DMARC1; p=none;` | A starter DMARC policy |

- The CNAMEs **delegate** SPF and DKIM to Twilio's (SendGrid's) infrastructure, so Twilio maintains the SPF include and DKIM keys behind them. Unlike SendGrid, there's no option to manage SPF and DKIM TXT records yourself.
- The DMARC record is yours. It starts at `p=none` (monitor only) with no reporting address.
- No MX record: Twilio Email doesn't receive mail.
- For Yahoo, Twilio applies **two DKIM signatures** per message so Yahoo's DKIM-based feedback loop reports complaints back.

### 3.3 SPF details
- One SPF record per name. Two `v=spf1` records is a permanent error.
- **10 DNS-lookup limit** (RFC 7208). `include`, `a`, `mx`, `ptr`, `exists` and `redirect` each cost one, and includes nest.
- Qualifiers: `+` pass, `~` soft fail, `-` fail, `?` neutral. Never end with `+all`.

:::nugget You don't touch your root SPF for Twilio Email
SPF is checked against the **Return-Path**, not the From address. Twilio Email's Return-Path is your return-path subdomain (for example `em1234.example.com`), and the CNAME covers it. Adding `include:sendgrid.net` to `example.com`'s own SPF record does nothing for Twilio Email and spends lookups. Customers at the 10-lookup limit can often remove it, unless they also send through SendGrid without domain authentication.
:::

### 3.4 DMARC details
`v=DMARC1; p=none; rua=mailto:dmarc@example.com`. Only `v` and `p` are required.

| Tag | Values | Notes |
|---|---|---|
| `p` | `none`, `quarantine`, `reject` | none = deliver and report; quarantine = spam folder; reject = refuse |
| `sp` | same | Policy for subdomains |
| `rua` | `mailto:` | Daily aggregate reports. Add one: the starter record has none |
| `ruf` | `mailto:` | Forensic reports. Microsoft and many others don't send them |
| `pct` | 0–100 | Share of failing mail the policy applies to |
| `adkim`, `aspf` | `r` (default), `s` | Relaxed or strict alignment |

**Alignment:** DMARC passes if SPF **or** DKIM passes **and** its domain matches the From domain.
- **Relaxed** (default): `em1234.example.com` aligns with `example.com`.
- **Strict** (`aspf=s`): SPF can't align, because the Return-Path is a subdomain, so DKIM carries DMARC alone.

**Rollout:** Twilio Email starts you at `p=none`. Its docs give no guidance on moving further, so the standard path applies: add `rua`, read the reports, fix every legitimate sender (CRM, help desk, billing system), then `quarantine`, then `reject`.

- **Valimail:** the domain wizard has an **Enable Valimail monitoring** toggle. ⚠️ **NOT DOCUMENTED:** what it changes in your DNS or what it costs. (On SendGrid, Valimail monitoring means adding a Valimail `rua` address.)
- **Free-mail From addresses fail.** You can't authenticate `gmail.com` or `yahoo.com`, and their DMARC policies reject mail claiming to be from them. Always send from a domain you own.

### 3.5 BIMI and ARC, briefly
- **BIMI** shows your logo in supporting inboxes. It needs DMARC at `quarantine` or `reject` with `pct=100`, an SVG Tiny PS logo, a `default._bimi` TXT record and a VMC or CMC certificate. It's configured in your DNS, not in Twilio Email.
- **ARC** preserves authentication through forwarders. Sending through Twilio isn't forwarding, so you don't need it.

Build the records the Twilio Console would give you, then check an SPF and DMARC record. Load the broken example to see the common mistakes:

:::widget email-auth
:::

:::quiz
Q: Why doesn't Twilio Email need you to edit your root SPF record?
A: SPF is checked against the Return-Path domain. Twilio Email's Return-Path is your return-path subdomain, delegated by CNAME, so Twilio's SPF covers it.
Q: Twilio Email created `v=DMARC1; p=none;`. Is the customer done with DMARC?
A: They meet the bulk-sender rule, but `p=none` only monitors and the record has no `rua` address, so they're not seeing reports. Add `rua`, review the reports, and move toward quarantine and reject.
Q: A customer sets `aspf=s`. Does their Twilio Email mail still pass DMARC?
A: Yes, through DKIM, as long as the From domain is the authenticated domain. SPF can't align strictly because the Return-Path is a subdomain.
:::

## Quiz: Part I review

Five questions on Chapters 1–3.

:::exam
MC: Which is true of Twilio Email and SendGrid?
- [ ] Twilio Email is SendGrid's new name
- [x] They share infrastructure but are separate products with different APIs, credentials and Consoles
- [ ] Twilio Email replaces SendGrid in 2027
- [ ] They use the same API keys
EXPLAIN: Twilio says Twilio Email is "built on SendGrid technology" and "does not replace Twilio SendGrid."
REF: 1

MC: Where does Twilio Email live?
- [ ] The legacy Twilio Console
- [x] The new Twilio Console (1console.twilio.com)
- [ ] app.sendgrid.com
- [ ] Segment
EXPLAIN: Twilio Email is available only in the new Console, GA since May 5, 2026.
REF: 1

FILL: Twilio Email API records (Emails and Operations) are kept for ___ days.
ANSWER: 7 | seven
EXPLAIN: Email Logs keeps 30 days; Insights aggregates are designed for 13 months.
REF: 2

MULTI: Which records does Twilio Email's domain authentication create? Select all that apply.
- [x] A return-path CNAME
- [x] Two DKIM CNAMEs
- [x] A DMARC TXT record at p=none
- [ ] An MX record
EXPLAIN: Three CNAMEs and one TXT. There's no MX record because Twilio Email doesn't receive mail.
REF: 3

MC: An address keeps showing Blocked at Outlook.com. What's the most likely cause?
- [ ] The address doesn't exist
- [x] Something on the sender's side: authentication, reputation, content or volume
- [ ] The recipient unsubscribed
- [ ] The address is on the Bounces list
EXPLAIN: Blocks are refusals of the sender, not the address. A bad address would bounce.
REF: 2
:::

---

# Part II: Set up in the Twilio Console

## Chapter 4: The new Console, the trial and pricing

**Why it matters:** Twilio Email exists only in the new Console, and the trial is deliberately narrow. A customer who can't find Email, or can only send canned messages to themselves, is usually in the wrong Console or still on the trial.

### 4.1 The new Twilio Console
- **GA May 5, 2026**, at `1console.twilio.com`. Existing accounts opt in through a wizard or banner; Twilio says it will roll the new Console out automatically "over the coming months."
- Layout: a **left navigation rail** where each product keeps its settings, insights and logs together. **Workbench** at the bottom holds the Account SID, Auth Tokens, Debugger and Alarms. A **Console Assistant** is in public beta.
- The **Product Switcher** (bottom of the rail) jumps to **Twilio SendGrid**, **Twilio Segment** and the **Legacy Twilio Console**. One Twilio login covers all of them.
- Twilio Email isn't in the legacy Console. Verify's email setup still is (Chapter 13).

### 4.2 Pricing
- **$0.0013 per email sent.** "No plans to choose from. No feature tiers. Zero hidden costs." No monthly fee and no overages. Committed-use discounts through Sales.
- Billed on the **single Twilio invoice** with SMS and Voice. Subaccount usage bills to the parent.
- **Dedicated IPs** are an extra monthly subscription (Chapter 7). ⚠️ **NOT DOCUMENTED:** the price.
- ⚠️ **NOT DOCUMENTED:** whether a multi-recipient send is billed per recipient. Assume it is.
- The pricing page says "current as of October 2026." Re-check before quoting.

### 4.3 The trial
- **30 days**, no credit card. The pricing FAQ says "100 free emails per day"; the trial docs give **3,000 free emails** for the trial, plus **another 3,000** granted automatically when you upgrade.
- ⚠️ **CONFLICT:** 100 a day vs a pool of 3,000. Roughly the same total; the docs don't say whether there's also a daily cap.
- **Trial restrictions:**
  - You can only send **to the email address you signed up with**.
  - Mail goes **from a Twilio trial address**, not your domain.
  - You pick one of the predefined plain-text messages (order confirmation, delivery notification, appointment reminder, security alert). Custom content isn't allowed.
  - Trial logs can take **up to 5 minutes** to appear.
- Free units are granted and used at the **parent account**; subaccounts draw from it. An organization can have at most 2 parent accounts with trial entitlements.
- Don't confuse it with SendGrid's trial, which is 60 days at 100 a day.

:::nugget The trial proves the plumbing, not your program
On the trial you can't authenticate a domain, send your own content or mail anyone but yourself. It shows you the Console, Logs and the API response shape, and nothing about deliverability. Upgrade (add a payment method) before any real test, and start domain authentication on day one, because DNS changes need the customer's DNS owner.
:::

:::console Trial, upgrade and billing
- **Try it:** Console home → **Try it out** → **Communications** tab → **Send an email**. The page shows the API request and response. **Logs** shows the send; **Free units tracker** shows what's left.
- **Upgrade:** click the **Trial** banner (top left) or **Upgrade your account**, then **Upgrade**. Or search "Upgrade" in the Console search bar.
- **Usage:** **Billing & Usage → Account usage**.
- **What to look at:** whether the account is still a trial (recipient restriction); remaining free units; whether dedicated IP subscriptions appear on the bill.
:::

:::quiz
Q: A trial user's test emails to a colleague never arrive. Why?
A: On the trial you can only send to the email address you signed up with, using a Twilio trial From address and predefined content. Upgrade to send to anyone else.
Q: What does a customer pay to send 2 million emails a month on shared IPs?
A: About $2,600 (2,000,000 × $0.0013), with no plan fee. Note the shared pool's cap of 1M emails a month per account (Chapter 7): at 2M they'll need dedicated IPs, which cost extra.
:::

## Chapter 5: Accounts, subaccounts and API keys

**Why it matters:** Twilio Email uses your normal Twilio account structure. That's its selling point, but several email-specific behaviors (which key types work, what subaccounts share) aren't documented yet.

### 5.1 Credentials
The API uses **HTTP Basic** authentication with either:
- an **API key SID and secret** (`-u $TWILIO_API_KEY:$TWILIO_API_SECRET`), which the guides use, or
- the **Account SID and Auth Token**, which the API reference samples use.

- ⚠️ **CONFLICT:** the guides and the reference disagree. The API spec accepts both. Use an **API key** in production; Twilio treats the Auth Token as a root credential.
- **Key types:** Main (full access), **Standard** (everything except managing accounts and keys), Restricted (fine-grained).
- ⚠️ **NOT DOCUMENTED:** Email permissions for **Restricted** keys. The Restricted key permission catalog (updated December 2026) lists Messaging, Voice, Verify and others, but not Email or the Communications API. Use a **Standard** key for Twilio Email until that changes.
- SendGrid `SG.` keys don't work on `comms.twilio.com`.
- Email Logs can filter by **API Key ID**, so a key per service tells you which system sent a message.

:::nugget One Standard key per sending service
Until Restricted keys cover Email, a Standard key can do almost anything in the account. Limit the blast radius instead: create a separate key for each service that sends email, store it in a secrets manager, rotate it at least quarterly (the Twilio Email security guidance), and delete keys you don't use. The API Key ID filter in Email Logs then shows exactly which service sent what.
:::

### 5.2 Subaccounts
- Twilio Email's GA includes "subaccount management for segmenting email traffic." Use subaccounts the usual Twilio way: one per environment, brand, or (for ISVs) customer.
- Create them at **Settings → Account settings → Subaccount management → Create new subaccount**. Default limit: 1,000 per parent.
- **Email-specific subaccount controls:**
  - Assign a dedicated IP to subaccounts (IP edit page → **Subaccounts enabled**).
  - Let subaccounts override the overflow setting (**Allow subaccount override**).
  - Domains can be assigned to accounts (the new management API's "account assignments"). At most **5 authenticated domains per account**.
- To send as a subaccount, use **the subaccount's own credentials** (a key created in that subaccount). The `comms.twilio.com` path has no account segment, and parent keys can't reach subaccount resources.
- ⚠️ **NOT DOCUMENTED:** whether suppressions, settings and Logs are shared with or isolated from the parent. Test before relying on either.

### 5.3 Organizations and users
- **Settings → Organization settings → Accounts** manages accounts in an organization, with Owner, Admin and Standard roles, SSO and SCIM.
- **Settings → Account settings → User management** invites users to one account.
- ⚠️ **NOT DOCUMENTED:** email-specific roles, such as who may buy IPs or edit domains.

### 5.4 Protecting the account
From the Twilio Email security guidance:
- Store keys in a vault or `.env` file, never in a repository, and never run production in debug mode.
- Rotate keys at least once a quarter, and immediately after any exposure.
- Turn on **2FA** and **SSO**; use **IP Access Management** to restrict Console logins.
- Patch CMS plugins (WordPress, Joomla, Drupal). **Account takeover** is the main email abuse risk: a stolen key sends spam under your domain and reputation.

:::console Keys, subaccounts and users
- **API keys:** **Builder tools → API Key & creds → API Keys & auth tokens**. Create a **Standard** key; copy the secret now, it's shown once.
- **Account SID and Auth Token:** **Workbench → Overview**.
- **Subaccounts:** **Settings → Account settings → Subaccount management**.
- **Users:** **Settings → Account settings → User management**; organizations under **Settings → Organization settings**.
- **What to look at:** how many keys exist and which services use them; whether production uses the Auth Token; which subaccount each email stream sends from.
:::

:::quiz
Q: A security team wants a send-only key for Twilio Email. What can you offer today?
A: Restricted keys don't document Email permissions yet, so use a Standard key dedicated to that service, stored in a secrets manager and rotated quarterly. The API Key ID filter in Email Logs shows what it sent.
Q: An ISV sends for each customer from a subaccount. Which credentials does each send use?
A: That subaccount's own API key. Parent credentials can't reach subaccount resources, and the API path has no account segment.
:::

## Chapter 6: Authenticate your domain

**Why it matters:** Twilio Email requires a "Verified Sender: an approved domain identity in the Twilio Console that matches the domain of the `from` address." No authenticated domain, no sending. It's also the step that most often stalls onboarding, because the DNS owner isn't in the room.

### 6.1 Create the domain
1. **Communications → Email → Domains → Create authenticated domain.** (From the Console home: **Email → Try out Email → Set up domain authentication**.)
2. Type the **domain** you'll send from.
3. Optional **Advanced Settings**:
   - **Use custom return path:** choose the return-path subdomain label.
   - **Use custom DKIM selector:** choose the selector (the two DKIM records use `<selector>` and `<selector>2`).
   - **Enable Valimail monitoring.**
   - **Auto provision SSL Certificate** (for branded tracking links).
4. **Next** opens **Install DNS Records**: choose **Automated setup** or **Manual setup**.

:::nugget The setup choice is one-way
"Once you select an option, you can't go back and try to select the other option. Twilio Email removes the option from the Console." If you pick Automated and the customer's DNS provider turns out to need a manual change, the Console falls back to manual for you; but you can't start Manual and switch to Automated. Before clicking, confirm who controls DNS and which provider hosts it.
:::

### 6.2 Automated setup (Entri / Domain Connect)
1. Click **Automated Setup**. The **Analyzing your domain** modal detects your DNS provider.
2. Click **Authorize with \<Provider>**, log in at the provider, then **Give Entri authorization to connect \<your-domain>**.
3. Success: "**\<your-domain> is now configured!**" → **Done**. Failure: "**Flow closed**" → **Try again**.
4. Wrong provider detected? **Change provider**, or **Go to our manual setup**.

- About **55 providers** are supported, including Amazon Route 53, Cloudflare, DigitalOcean, GoDaddy, IONOS, Namecheap, Squarespace, Vercel and Wix. **Google Cloud DNS and Azure DNS aren't on the list.**
- Entri is the vendor; Domain Connect is the protocol.

### 6.3 Manual setup
The **Configure your domain manually** modal shows the four records from Chapter 3 with **Copy** buttons and a counter, **I have copied 0/4 records**.
1. **Log in into your domain provider.**
2. Create each CNAME: copy the host, paste it; copy the value, paste it. Repeat for all three.
3. Create the DMARC TXT the same way. The counter reaches 4/4.
4. **I have added 4/4 records above to my domain's provider → Complete.**

- GoDaddy, Route 53 and Namecheap append your domain to the host you type. Paste `em1234.example.com` and you get `em1234.example.com.example.com`. Enter only `em1234`.
- If the domain already has a DMARC record, **don't add a second one**. Keep the existing policy (it may already be stricter) and make sure it doesn't break alignment.

### 6.4 Status, verify and limits
- The **Domain Authentication** table shows **Verified**, **Pending** (click **Verify** to recheck) or **Failed**.
- The eye icon opens the domain's page: **Verify Status**, **Enable Valimail**, **Delete**.
- **5 authenticated domains per account** (from the new management API's error docs, December 2026). SendGrid allows 3,000, so customers moving a large SendGrid estate will hit this quickly.
- **Branded links:** one per account. With Auto SSL a branded link needs 4 DNS records; without it, 2 records and HTTP only. One Auto SSL branded link per root domain. ⚠️ The Console docs don't show these records; they come from new API error pages.
- ⚠️ **NOT DOCUMENTED:** DNS propagation time, and reverse DNS for dedicated IPs.
- Domains brought over "from an earlier email setup" (most likely SendGrid) can't be validated through the new API; recreate them.

:::console Domains
- **Where:** **Communications → Email → Domains**.
- **Create authenticated domain** → domain → **Advanced Settings** → **Next** → **Automated setup** or **Manual setup**.
- **Domain Authentication** table: status per domain; eye icon for Verify Status, Valimail and Delete.
- **What to look at:** every From domain shows **Verified**; how many of the 5 domain slots are used; whether the customer's existing DMARC record conflicts with the starter one.
:::

:::quiz
Q: The customer's DNS is on Azure DNS. Which setup method do you choose?
A: Manual. Azure DNS isn't on the automated (Entri / Domain Connect) provider list. Choose deliberately, because the choice can't be reversed.
Q: A domain has been Pending for two days on GoDaddy. What do you check first?
A: Whether the full hostname was pasted and GoDaddy appended the domain again (`em1234.example.com.example.com`). Enter only the host part.
Q: A SendGrid customer with 40 authenticated domains wants to move to Twilio Email. What limit matters?
A: Twilio Email allows 5 authenticated domains per account. They'd need to consolidate domains, spread them across subaccounts, or stay on SendGrid.
:::

## Chapter 7: Shared and dedicated IPs, pools, overflow and warmup

**Why it matters:** IPs carry reputation. Twilio Email starts everyone on shared IPs, caps them at 1 million emails a month, and lets you buy up to five dedicated IPs, each of which needs warming.

### 7.1 Shared IPs
- The default. Twilio "dynamically routes accounts across multiple shared IP pools of varying quality based on your sending practices": good senders share with good senders.
- **No warmup needed.**
- **Cap: 1,000,000 emails a month per account** in the shared pool.
- Trade-offs: other tenants' spikes can delay you, and you only indirectly control your IP reputation.
- The docs are two-sided on transactional mail: shared pools are "poorly suited" to mail with "zero margin for delay," but "if your transactional volume is low or sporadic, a shared IP pool typically delivers stronger inbox placement."
- ⚠️ **NOT DOCUMENTED:** what happens when the 1M cap is reached.

### 7.2 Dedicated IPs
- "A static IP assigned exclusively to your Twilio account." **Up to 5 per account**, as an extra monthly subscription.
- Benefits: reputation isolation, lower latency, and traffic separation with pools.
- Costs: warmup, **consistent volume** (providers judge rolling 30-day windows), and repairs that "can take 4+ weeks."
- **Purchase:** **Settings → IP Addresses → Purchase** → pick from **Add IP address** → **Purchase** → **Subscribe** → **Order complete**.
- **Edit** (pencil): the **General** tab sets the region, warmup and permission to send; **Subaccounts enabled** assigns the IP to subaccounts. **Cancel IP address** removes it.
- ⚠️ **CONFLICT:** the Settings page says Twilio Email "includes one Dedicated IP address called `default`." Elsewhere `default` is the name of the default IP **pool**, and pricing implies no IP is included. Read it as the pool.
- ⚠️ **NOT DOCUMENTED:** the IP price, the available regions and reverse DNS. The blocklist guidance assumes reverse DNS exists on dedicated IPs; ask Twilio how it's set.

:::nugget Low volume belongs on shared IPs
A dedicated IP is only as good as the steady, engaged volume behind it. A customer sending 20,000 emails a month on a dedicated IP can't keep it warm, and Twilio's own docs say low or sporadic senders usually do *better* in a good shared pool. Recommend dedicated IPs when volume is steady and large enough to warm them, or when the 1M-a-month shared cap forces it.
:::

### 7.3 IP pools
- Group dedicated IPs by stream, for example a `transactional` pool and a `marketing` pool, then send with `"ipPoolName": "transactional"`.
- There's always a **`default`** pool, which can't be renamed or deleted. Up to 100 pools per account and 100 IPs per pool (moot with 5 IPs).
- With no `ipPoolName`, "all dedicated IPs associated with your account will be considered for sending," so an unpooled marketing send can go out on transactional IPs.
- `ipPoolName` accepts Liquid, so you can route per recipient.

### 7.4 Overflow behavior
**Settings → IP Addresses → Overflow behavior** decides where mail goes when a warming IP hits its hourly cap:

| Routing setting | Overflow goes to |
|---|---|
| **Default pool, then shared IPs** | IPs in the `default` pool first, then Twilio's shared IPs |
| **Shared IPs only** | Twilio's shared IPs |

- **Allow subaccount override** lets subaccounts choose their own.
- If shared capacity is exhausted too, Twilio does quick retries, then retries about every 15 minutes, until messages expire at **72 hours**.
- **A real difference from SendGrid:** since June 2025, SendGrid's automated warmup no longer overflows to shared IPs, so it needs another warm IP. Twilio Email can overflow to the shared pool, so **a single new dedicated IP can auto-warm on its own**.
- ⚠️ **NOT DOCUMENTED:** whether overflow counts toward the 1M-a-month shared cap. Assume it does.

### 7.5 Warmup
- **New dedicated IPs automatically enter a 41-day warmup** that caps the IP per hour: 20/hour on day 0, about ×1.4 a day, 19.6M/hour on day 41. Then the IP leaves warmup. You can turn warmup off on the IP's **General** tab and warm manually.
- **Manual:** the docs link the Generic IP Warmup Schedule PDF: 50 on day 1 up to 1M on day 21, per IP.
- **Re-warm** any IP that hasn't sent in more than **30 days**.
- Send to your most engaged recipients first. If blocks or deferrals rise, hold the previous day's volume. Don't stop.
- Transactional mail can't follow a strict schedule, because you can't control when it triggers. Move it over gradually.

| Warmup day | Hourly cap | Warmup day | Hourly cap |
|---|---|---|---|
| 0 | 20 | 21 | 23,427 |
| 5 | 108 | 25 | 89,998 |
| 10 | 579 | 30 | 484,029 |
| 13 | 1,587 | 35 | 2,603,222 |
| 15 | 3,111 | 39 | 10,000,539 |
| 20 | 16,734 | 41 | 19,601,056 |

Plan a warmup. Start at 50K a day on one new IP with an 8-hour sending window, then raise the target to 200K and watch the first-30-days overflow pass the shared pool's 1M cap. Try adding IPs or widening the window:

:::widget email-warmup
:::

:::console IP addresses, pools and overflow
- **Where:** **Communications → Email → Settings → IP Addresses**.
- **Dedicated IP addresses:** the list, with pool and region; filters for IP, region, pool and date. **Purchase** adds one (up to 5).
- **IP pools:** **Create** → name → add IPs → **Save**. The `default` pool always exists.
- **Overflow behavior:** **Routing settings** and **Allow subaccount override**.
- **What to look at:** each IP's warmup state and which pool it's in; whether every send names a pool; total monthly volume against the 1M shared cap; IPs idle for 30+ days.
:::

:::quiz
Q: A customer buys one dedicated IP and leaves automated warmup on. Will mail queue up and expire like it would on SendGrid?
A: Not by default. Twilio Email overflows mail above the warming IP's hourly cap to the default pool and then to shared IPs (or straight to shared IPs). SendGrid stopped shared-pool overflow in June 2025, but Twilio Email still does it.
Q: Why might the transactional pool's reputation drop after a marketing send?
A: The marketing send didn't set `ipPoolName`, so it could use any of the account's dedicated IPs, including the transactional ones.
Q: A customer sends 1.5M emails a month on shared IPs. What do you raise?
A: The shared pool is capped at 1M emails a month per account. They need dedicated IPs (up to 5), warmed up, for the rest.
:::

## Quiz: Part II review

Five questions on Chapters 4–7.

:::exam
MC: What does Twilio Email cost?
- [ ] Plans from $19.95 a month
- [x] $0.0013 per email, with no plans or monthly fee
- [ ] $0.005 per email plus a platform fee
- [ ] Free up to 100,000 emails a month
EXPLAIN: Flat pay-as-you-go on the Twilio invoice. Dedicated IPs are an extra subscription.
REF: 4

MC: Which API key type should a sending service use today?
- [ ] A Restricted key scoped to Email
- [x] A dedicated Standard key, because Restricted keys don't list Email permissions yet
- [ ] The Auth Token
- [ ] A SendGrid SG. key
EXPLAIN: Email isn't in the Restricted key permission catalog. Use one Standard key per service and rotate it.
REF: 5

MULTI: Which are true of domain authentication in Twilio Email? Select all that apply.
- [x] You choose Automated (Entri) or Manual setup, and can't switch afterwards
- [x] It creates three CNAMEs and a DMARC TXT record
- [ ] An account can authenticate up to 3,000 domains
- [x] Google Cloud DNS isn't on the automated provider list
EXPLAIN: Twilio Email allows 5 authenticated domains per account.
REF: 6

FILL: Twilio Email's shared IP pool is capped at ___ emails a month per account.
ANSWER: 1M | 1,000,000 | 1 million | one million | 1000000
EXPLAIN: Above that, use dedicated IPs (up to 5 per account).
REF: 7

MC: What happens to mail above a warming dedicated IP's hourly cap, with the default overflow setting?
- [ ] It's dropped
- [ ] It waits for the next hour on the same IP
- [x] It goes to IPs in the default pool, then to Twilio's shared IPs
- [ ] It's sent through SendGrid
EXPLAIN: "Default pool, then shared IPs." If those are exhausted too, Twilio retries for up to 72 hours.
REF: 7
:::

---

# Part III: Build

## Chapter 8: Sending with the Email API

**Why it matters:** one endpoint, `POST /v1/Emails`, does all the sending. It's simpler than SendGrid's Mail Send, and it leaves some familiar fields out. Knowing what isn't there saves a lot of debugging.

### 8.1 The request
```bash title="Send one email (curl)"
curl -X POST https://comms.twilio.com/v1/Emails \
  -u "$TWILIO_API_KEY:$TWILIO_API_SECRET" \
  -H "Content-Type: application/json" \
  -d '{
    "from": {"address": "orders@example.com", "name": "Example Orders"},
    "to": [{"address": "ada@example.com", "name": "Ada", "variables": {"firstName": "Ada", "orderId": "A-1001"}}],
    "content": {
      "subject": "Order {{ orderId }} has shipped",
      "html": "<p>Hi {{ firstName | default: \"there\" }}, your order <strong>{{ orderId }}</strong> has shipped.</p>",
      "text": "Hi {{ firstName | default: \"there\" }}, your order {{ orderId }} has shipped."
    },
    "tags": {"stream": "transactional", "type": "shipping"},
    "ipPoolName": "transactional"
  }'
# 202 Accepted: {"operationId": "comms_operation_…", "operationLocation": "https://comms.twilio.com/v1/Emails/Operations/comms_operation_…"}
```

| Field | Required | Notes |
|---|---|---|
| `from.address` | Yes | Must be on an authenticated domain. No Unicode |
| `from.name` | Yes (in the schema) | The docs' examples always include it |
| `to[]` | Yes | 1–10,000 items. Each is `{address, name, variables}`, or a Memory profile `{profileId, memoryStoreId, variables}` (Chapter 12) |
| `content.subject`, `content.html` | Yes | Both accept Liquid. **HTML is required**, so there's no text-only email |
| `content.text` | No | Generated from the HTML if you leave it out |
| `content.attachments[]` | No | `filename`, `contentType`, `content` (base64), optional `cid` for inline images |
| `content.headers` | No | Custom headers, Liquid allowed. Some can't be set (below) |
| `tags` | No | Up to 10 key-value pairs (key ≤128, value ≤256 characters, `[A-Za-z0-9._~-]`). Filter by them later |
| `schedule.sendAt` | No | One RFC 3339 time, up to 7 days ahead (Chapter 9) |
| `ipPoolName` | No | 2–64 characters. Dedicated IP accounts only |

**What isn't there:**
- **No `cc`, `bcc` or `replyTo`,** and you can't add them through `headers`: `Reply-To`, `CC` and `BCC` are on the list of headers you can't override, with `To`, `From`, `Subject`, `Content-Type`, `Content-Transfer-Encoding`, `received`, `dkim-signature`, `x-sg-id` and `x-sg-eid`.
- No template ID, categories, custom args, tracking settings, unsubscribe-group field, sandbox mode, idempotency key or status callback URL.

:::nugget "Where's reply-to?"
It's the first thing SendGrid users ask. Twilio Email has no reply-to field and blocks the `Reply-To` header, so replies go to the From address. If replies matter, send from an address that's monitored (for example `support@`), or keep that stream on SendGrid. Confirm with Twilio before telling a customer it's coming.
:::

### 8.2 Limits
| Limit | Value |
|---|---|
| Recipients per request | 1–10,000 |
| Request size | 10 MB including attachments |
| Tags | 10 pairs |
| Schedule | Up to 7 days ahead |
| Rate limits | Not published. You get `429` with `Retry-After` |

- ⚠️ **CONFLICT:** the overview says 10 MB; the attachment field's description says the full request "must not exceed 5 MB." Plan for 5 MB until you've tested.

### 8.3 Responses and errors
| Code | Meaning | Retry? |
|---|---|---|
| **202** | Accepted. Body has `operationId` and `operationLocation`; there's also a `Location` header | – |
| 400 | Invalid request. Validation is strict and "returns as many issues as possible" | No: fix it |
| 404 | Resource not found (on fetches) | No |
| **429** | Too many requests | Yes, after `Retry-After` |
| **500** | Server error | **No.** The docs say "Don't retry the request" |
| 503 | Temporarily unavailable | Yes, after `Retry-After` |

- Error body: `{"errors": [{"code", "message", "infoUrl", "context"}]}`. `context` is the JSON path to the bad field.
- ⚠️ **NOT DOCUMENTED:** 401/403 responses and Email-specific Twilio error codes.

:::nugget Don't retry a 500
Most retry libraries retry 5xx automatically. For Twilio Email, a `500` means "don't retry": the send may have been accepted, and there's no idempotency key, so a blind retry can email everyone twice. Retry only `429` and `503`, after the `Retry-After` delay. For a `500`, check the Operations list before resending.
:::

### 8.4 Code
The API reference shows samples for a `twilio-comms` SDK in eight languages. ⚠️ **NOT DOCUMENTED:** where to get it; on December 11, 2026 `twilio-comms` wasn't on npm or PyPI, and the classic `twilio` helper libraries don't cover Email. Plain HTTP works everywhere:

```js title="Node (built-in fetch)"
const auth = Buffer.from(`${process.env.TWILIO_API_KEY}:${process.env.TWILIO_API_SECRET}`).toString("base64");

const res = await fetch("https://comms.twilio.com/v1/Emails", {
  method: "POST",
  headers: { Authorization: `Basic ${auth}`, "Content-Type": "application/json" },
  body: JSON.stringify({
    from: { address: "orders@example.com", name: "Example Orders" },
    to: [{ address: "ada@example.com", variables: { firstName: "Ada" } }],
    content: { subject: "Hi {{ firstName }}", html: "<p>Hi {{ firstName | default: 'there' }}</p>" },
    tags: { stream: "transactional" },
  }),
});
if (res.status === 202) {
  const { operationId } = await res.json();
  console.log("track", operationId);          // store it: it's how you find these emails later
} else if (res.status === 429 || res.status === 503) {
  // retry after res.headers.get("retry-after") seconds
} else {
  console.error(res.status, await res.json()); // 400: read errors[].context; 500: don't retry blindly
}
```

```python title="Python (requests)"
import os, requests

r = requests.post(
    "https://comms.twilio.com/v1/Emails",
    auth=(os.environ["TWILIO_API_KEY"], os.environ["TWILIO_API_SECRET"]),
    json={
        "from": {"address": "orders@example.com", "name": "Example Orders"},
        "to": [{"address": "ada@example.com", "variables": {"firstName": "Ada"}}],
        "content": {"subject": "Hi {{ firstName }}", "html": "<p>Hi {{ firstName | default: 'there' }}</p>"},
    },
)
print(r.status_code, r.json())   # 202 {'operationId': 'comms_operation_…', ...}
```

- The Twilio CLI's `twilio email:send` sends through **SendGrid**, not Twilio Email.

:::console Sending
- The API has no Console send screen beyond the trial's **Try it out → Send an email**.
- **Keys:** **Builder tools → API Key & creds → API Keys & auth tokens**.
- **Pools:** **Communications → Email → Settings → IP Addresses → IP pools** (the name you pass as `ipPoolName`).
- **What to look at:** whether `from` uses a Verified domain; whether the code retries 500s; whether each stream sets tags and a pool.
:::

:::quiz
Q: A developer's code adds `"Reply-To": "help@example.com"` in `content.headers`. What happens?
A: It's not allowed: `Reply-To`, `CC` and `BCC` are headers Twilio Email won't let you override, and there's no `replyTo` field. Replies go to the From address.
Q: The API returns 500. Should the code retry?
A: No. The docs say not to retry a 500. Check the Operations list for the send first; retry only 429 and 503, after `Retry-After`.
Q: Can you send a text-only email?
A: No. `content.html` is required. `text` is optional and is generated from the HTML if you omit it.
:::

## Chapter 9: Personalization with Liquid, tags and scheduling

**Why it matters:** Twilio Email has no stored templates. Personalization happens inline, in the request, with Liquid. Tags are the only metadata you can search on later.

### 9.1 Liquid
- **LiquidJS** works in `subject`, `html` and `text`, and also in `headers`, `tags` and `ipPoolName`.
- For every `{{ variable }}`, "include a matching key in the `variables` object for every recipient in the `to` array." Values are strings.
- Use `default` so missing values still render: `{{ firstName | default: 'there' }}`.
- Control flow works: `{% if tier == 'gold' %}…{% else %}…{% endif %}`, `{% unless %}`.
- **Not Handlebars.** SendGrid's `{{#if}}` and `{{#each}}` don't work here.
- ⚠️ **NOT DOCUMENTED:** the list of supported LiquidJS tags and filters, HTML-escaping behavior, and what happens if a direct recipient lacks a variable. Always use `default`.

```json title="Three recipients, one request"
{
  "from": {"address": "news@example.com", "name": "Example"},
  "to": [
    {"address": "ada@example.com",   "variables": {"firstName": "Ada",   "tier": "gold"}},
    {"address": "grace@example.com", "variables": {"firstName": "Grace", "tier": "silver"}},
    {"address": "alan@example.com",  "variables": {"firstName": "",      "tier": "silver"}}
  ],
  "content": {
    "subject": "{{ firstName | default: 'Hello' }}, your December update",
    "html": "<p>Hi {{ firstName | default: 'there' }},</p>{% if tier == 'gold' %}<p>Your gold perks renew on the 1st.</p>{% endif %}"
  },
  "tags": {"campaign": "december-update", "tier": "{{ tier }}"}
}
```

- Each recipient gets a separate email; recipients don't see each other.
- Shell tip: inside a single-quoted curl body, the docs write `'\''there'\''` to embed single quotes. Using double quotes in Liquid (`default: "there"`, escaped as `\"`) is easier.

### 9.2 Tags
- Up to **10** key-value pairs per send, and tag values can be Liquid, so they can differ per recipient.
- Filter on them later: `GET /v1/Emails?tags=campaign:december-update;tier:gold;` (all pairs must match).
- Use them for stream, campaign, template version, environment: anything you'll want to slice by.
- ⚠️ **NOT DOCUMENTED:** whether tags show up as **Category** in Email Logs and Insights. Logs and Insights have Category filters, but the API has no categories field.

### 9.3 Scheduling
- `"schedule": {"sendAt": ["2026-12-14T10:53:00Z"]}`: one RFC 3339 time (only the first array item is used), **up to 7 days ahead**.
- Schedule at off-peak minutes (10:53, not 11:00) to reduce deferrals, because everyone else schedules on the hour.
- The Operation and its emails show `SCHEDULED` until then.
- ⚠️ **CONFLICT:** a new error page (December 11, 2026) says scheduled sends can be at most **72 hours** ahead. The API docs say 7 days. Test before relying on more than 72 hours.
- ⚠️ **NOT DOCUMENTED:** how to cancel a scheduled send. A `CANCELED` status exists, but no cancel endpoint does. Don't schedule anything you might need to stop.

:::nugget Without templates, version your content in code
There's no template library, so the email's design lives wherever your code builds the request. Keep the HTML in version control, give each version a tag (`"template": "shipping-v3"`), and test with real sends to seed inboxes. Then a complaint spike can be traced to a template version through the tag filter.
:::

:::quiz
Q: A subject renders as ", your December update" for some people. What's the fix?
A: Use a default: `{{ firstName | default: 'Hello' }}`. Empty or missing values otherwise render as nothing.
Q: Marketing scheduled tomorrow's send by mistake. Can you cancel it?
A: Not through a documented endpoint. `CANCELED` is a status, but there's no cancel API. Escalate to Twilio Support, and avoid scheduling sends that might need stopping.
:::

## Chapter 10: Tracking sends: Operations, Email resources and polling

**Why it matters:** Twilio Email has **no webhook**. No Event Webhook, no status callback, no Event Streams events. If a customer's system needs to know what happened to an email, it has to ask.

### 10.1 Operations
```bash title="Check an operation"
curl -u "$TWILIO_API_KEY:$TWILIO_API_SECRET" \
  https://comms.twilio.com/v1/Emails/Operations/comms_operation_01h9krwprkeee8fzqspvwy6nq8
```
```json
{"id": "comms_operation_01h9krwprkeee8fzqspvwy6nq8", "status": "COMPLETED",
 "stats": {"total": 3, "recipients": 3, "attempts": 3, "scheduled": 0, "queued": 0, "sent": 1,
           "delivered": 2, "opened": 1, "undelivered": 0, "failed": 0, "canceled": 0},
 "createdAt": "…", "updatedAt": "…"}
```
- `status` moves `SCHEDULED → PROCESSING → COMPLETED` (or `CANCELED`). **COMPLETED means processing finished,** not that everything was delivered: read `stats`.
- `opened` counts unique recipients.
- List them with `GET /v1/Emails/Operations?startDate=&endDate=&status=&pageSize=`.

### 10.2 Emails
- `GET /v1/Emails?operationId=…` lists the emails an operation created, with each one's `status`. Also filter by `startDate`, `endDate`, `status` and `tags`. Up to 1,000 per page; follow `pagination.next` as `pageToken`.
- `GET /v1/Emails/{emailId}` returns one email, including its rendered `content` (subject, text, HTML, and attachment links that expire).
- A preview-only `POST /preview/Emails/Search` (in the API spec, not the docs) searches by address, profile, status and tags.
- ⚠️ **NOT DOCUMENTED:** `GET /Emails/{emailId}/Receipts` (per-recipient detail) and `GET /Emails/Operations/{operationId}/Errors`. The Operation schema mentions both; neither has a reference page.

### 10.3 Designing for no webhook
```js title="Poll until done, then record each email's status"
async function track(operationId, auth) {
  const base = "https://comms.twilio.com/v1/Emails";
  const get = url => fetch(url, { headers: { Authorization: `Basic ${auth}` } }).then(r => r.json());
  let op;
  do {
    await new Promise(r => setTimeout(r, 15000));               // back off; no rate limits are published
    op = await get(`${base}/Operations/${operationId}`);
  } while (op.status === "PROCESSING" || op.status === "SCHEDULED");
  let page = `${base}?operationId=${operationId}&pageSize=1000`, rows = [];
  while (page) {
    const r = await get(page);
    rows.push(...r.emails.map(e => ({ id: e.id, to: e.to[0]?.address, status: e.status })));
    page = r.pagination?.next ? `${base}?operationId=${operationId}&pageSize=1000&pageToken=${r.pagination.next}` : null;
  }
  return rows;   // store these: the API forgets them after 7 days
}
```

- Statuses keep changing after `COMPLETED` (`SENT` → `DELIVERED` → `OPENED`), so poll again later for anything that matters, within **7 days**.
- For people rather than systems, **Email Logs** (30 days) and **Email Insights** are the tools (Chapter 14).
- **Forward Bounce Messages** and **Forward Spam Messages** (Settings → Event) email you copies of bounce notices and spam reports. That's the closest thing to a push signal.
- Event Streams' Communications API events (`com.twilio.comms-api.*`) are documented for Bulk Messaging messages only. ⚠️ **NOT DOCUMENTED:** whether any fire for email.

:::nugget Tell customers about the webhook gap early
A SendGrid customer's whole data pipeline (warehouse, CRM, Segment) often hangs off the Event Webhook. Twilio Email has nothing equivalent today: polling for 7 days, Logs for 30, and Insights aggregates. If a customer needs per-message events streamed into their systems, say so in discovery. It may decide which product they use.
:::

:::quiz
Q: An Operation says COMPLETED. Were all the emails delivered?
A: Not necessarily. COMPLETED means processing finished. Read `stats` (delivered, undelivered, failed) or list the operation's emails.
Q: How does a customer get Twilio Email delivery events into their warehouse?
A: There's no webhook or Event Streams support. Poll `GET /v1/Emails?operationId=` (within 7 days) and load the results, or use Logs and Insights in the Console.
:::

## Chapter 11: Suppressions, unsubscribes and the Address Allow List

**Why it matters:** honoring opt-outs is the law and a mailbox-provider requirement. Twilio Email keeps the suppression lists for you, but it leaves one-click unsubscribe headers to you.

### 11.1 The suppression lists
| List | What it holds | Columns |
|---|---|---|
| **Blocks** | Temporary rejections of your mail | Email, Date, Reason |
| **Bounces** | Permanent rejections | Email, Date, Reason |
| **Global Unsubscribes** | People who opted out of all your email | Email, Date |
| **Invalid Emails** | Addresses that fail syntax rules | Email, Date, Reason |
| **Spam Reports** | People who reported your email as spam | Email, Date |

- Each list has a **Search** box, a **Date Range** filter (last 3, 7 or 30 days, or custom), **Export all** and **Delete all**. Removing an address lets you send to it again.
- **Add global unsubscribes** takes up to **500 addresses at a time**, comma- or line-separated. Use it to load opt-outs you collected yourself.
- ⚠️ **NOT DOCUMENTED:** deleting a single address (only Delete all is described) and a suppression API on `comms.twilio.com`. December 2026 error pages reveal a management API at `api.twilio.com/v1/Email/Suppressions/...` (including up to 200 unsubscribe groups), but it has no reference docs yet.

### 11.2 Unsubscribes and one-click headers
- The unsubscribes concept page says that with "subscription tracking" on, Twilio injects unsubscribe links. ⚠️ **NOT DOCUMENTED:** any Console setting or API field that turns subscription tracking on. That page reads as SendGrid text.
- So for marketing mail, **build unsubscribe yourself**: a visible link in the body, plus the RFC 8058 headers, which Gmail and Yahoo require from bulk senders. `List-Unsubscribe` isn't on the blocked-header list, so you can set it:

```json title="One-click unsubscribe headers in content.headers"
"content": {
  "subject": "Your December update",
  "html": "<p>…</p><p><a href=\"https://example.com/unsub?u={{ unsubToken }}\">Unsubscribe</a></p>",
  "headers": {
    "List-Unsubscribe": "<https://example.com/unsub/one-click?u={{ unsubToken }}>, <mailto:unsubscribe@example.com?subject={{ unsubToken }}>",
    "List-Unsubscribe-Post": "List-Unsubscribe=One-Click"
  }
}
```

- Your endpoint must accept a **POST** to the one-click URL and unsubscribe without further steps. Make a **GET** show a confirmation page, so link scanners don't unsubscribe people.
- Then add the address to **Global Unsubscribes** (or your own list) within **2 days**, the Gmail and Yahoo rule. The Twilio Email Policy allows 10 days; meet the stricter one.
- Process the `mailto:` requests too.

:::nugget Unsubscribe is your code on Twilio Email
On SendGrid, subscription tracking adds the headers and maintains the list automatically. On Twilio Email you set the headers, host the endpoint, and load the addresses into Global Unsubscribes or filter them out before sending. Get this designed before the first marketing send. Missing one-click unsubscribe is a bulk-sender violation at Gmail and Yahoo.
:::

### 11.3 The Address Allow List
- **Settings → Address Allow List**: addresses or domains (no `@`) that Twilio "always sends" to, ignoring **bounce and unsubscribe** notifications.
- It's **account-wide**. There's no per-message bypass, unlike SendGrid's `bypass_*` settings.
- Use it for a handful of internal test addresses. The docs warn against adding `gmail.com` or `live.com`: ignoring unsubscribes there can hurt reputation "and violate local, national, or regional privacy laws."

### 11.4 Forwarding
- **Settings → Event → Forward Bounce Messages:** email bounce notices to an address you choose, or to the From address of the original email.
- **Forward Spam Messages:** email spam reports to an address.

:::console Suppressions and settings
- **Suppressions:** the Email section's suppression pages (Blocks, Bounces, Global Unsubscribes, Invalid Emails, Spam Reports). ⚠️ The exact rail path isn't in the docs.
- **Global Unsubscribes → Add global unsubscribes:** up to 500 at a time.
- **Settings → Address Allow List** and **Settings → Event**.
- **What to look at:** a received marketing message's headers (both `List-Unsubscribe` headers present?); whether the Allow List contains anything beyond internal test addresses; growth in Spam Reports.
:::

:::quiz
Q: Does Twilio Email add List-Unsubscribe headers for you?
A: Not according to the docs: there's no tracking setting. Add `List-Unsubscribe` and `List-Unsubscribe-Post: List-Unsubscribe=One-Click` yourself in `content.headers`, and process the unsubscribes.
Q: A password reset must reach a user who's on Global Unsubscribes. What are the options?
A: There's no per-message bypass. The only bypass is the account-wide Address Allow List, which is meant for a few internal addresses, not end users. Unsubscribes apply to all mail, so think hard about putting marketing and transactional mail on separate accounts or subaccounts.
:::

## Chapter 12: Profiles and Audiences: sending to Conversation Memory

**Why it matters:** this is what Twilio Email can do that SendGrid can't: send to a **customer profile** instead of an address, using the same profiles your voice, SMS and AI agents use. It's also where Segment connects.

### 12.1 Profile recipients
A `to` entry can be a Conversation Memory profile:

```json
"to": [{
  "profileId": "mem_profile_01jabcdefghjkmnpqrstvwxyz0",
  "memoryStoreId": "mem_store_01jabcdefghjkmnpqrstvwxyz0",
  "variables": {"firstName": "${Twilio.Profile.firstName}"}
}]
```
- Twilio resolves the email address from the profile and fills `variables` from its traits.
- ⚠️ **CONFLICT:** the Email reference (June 2026) writes traits as `${Twilio.Profile.firstName}`; the Audiences and Bulk Messaging docs (December 2026) write `${profile.trait.Contact.firstName}` and `${profile.address.email}`. The newer form is more likely current. Test both.
- ⚠️ **NOT DOCUMENTED:** what happens if the profile has no email address, or several.

### 12.2 Audiences (private beta)
- Announced October 14, 2026 as **Twilio Cohorts**; the docs now call it **Twilio Audiences** (`/docs/cohorts` redirects). Private beta, by request form, no SLA, not HIPAA eligible.
- An **Audience** is a saved query (a CEL expression such as `profile.trait.Account.status == "active"`) over a Memory store. An **Audience Snapshot** freezes the membership.
- Send to one with `to: [{"audienceId": "aud_audience_…", "variables": {…}}]` on **`comms.twilio.com/preview/Emails`**. The audience must be the **only** entry in `to`; the 10,000 limit counts array entries, not audience members.
- Each `${…}` expression is up to 500 characters; up to 25 per recipient.
- ⚠️ **CONFLICT:** one page says a profile missing the trait **fails** for that recipient and `default` doesn't help (add `has(profile.trait.X)` to the audience criteria); another says `default` covers it. Assume it fails.
- Not the same thing as **Segment Engage Audiences**.

### 12.3 Where Segment fits
There's **no Segment destination or source for Twilio Email.** The documented link runs through Memory:

```text
 Segment profile ──► Unify: Conversation Memory Sync ──► Memory profile ──► Twilio Email
  (email trait)      or the Conversation Memory           (mem_profile_…)     to: [{profileId, memoryStoreId}]
                     (Actions) destination                                    or an Audience over the same store
```

- **Conversation Memory Sync** (in Segment Unify) maps Segment traits and identifiers to Memory trait groups. It's one-way (Segment → Memory), one connection per space, up to 5 mappings.
- The **Conversation Memory (Actions)** destination upserts profiles from any Segment source.
- **Nothing comes back.** Twilio Email events can't reach Segment through any documented path: no destination, no Event Streams, no Data Destinations (which cover Messaging and Voice only).
- ⚠️ **NOT DOCUMENTED:** consent. Segment consent fields don't sync into Twilio Email's Global Unsubscribes. Filter on consent when you choose recipients.

:::nugget Engage Premier customers aren't automatically Twilio Email customers
Segment's native Engage email ended December 15, 2025, and Twilio pointed those customers to SendGrid Marketing Campaigns or partner ESPs, not Twilio Email. Twilio Email plus Memory can replace the *transactional* part, built by developers. It has no campaign builder, subscription groups or engagement analytics. Don't pitch it as Engage email's successor.
:::

:::quiz
Q: A customer wants to email "all active subscribers" from their Segment data through Twilio Email. What's the documented path?
A: Sync profiles from Segment to Conversation Memory (Conversation Memory Sync or the Conversation Memory Actions destination), then send to Memory profiles, or to an Audience over that store if they're in the private beta.
Q: Can Twilio Email's opens and bounces flow back into Segment?
A: Not through any documented path: there's no Twilio Email destination or source, and Event Streams and Data Destinations don't carry email events.
:::

## Chapter 13: Email across Twilio: what uses Twilio Email, and what still uses SendGrid

**Why it matters:** several Twilio products send email, and most of them still do it through **SendGrid**. A customer who adopts Twilio Email may still need a SendGrid account for Verify or Flex.

### 13.1 Product by product
| Product | Email transport | Notes |
|---|---|---|
| **Twilio Email** | Twilio Email (SendGrid infrastructure underneath) | This book |
| **Verify** (email OTP) | **SendGrid** | Needs a SendGrid Restricted key and dynamic template, configured in the **legacy** Console (**Settings → Email Integration**). Twilio Email isn't an option |
| **Flex** (email channel) | **SendGrid** | Enabling email in Flex auto-provisions a SendGrid account |
| **Twilio CLI** `email:send` | **SendGrid** | Uses `SENDGRID_API_KEY` |
| **Studio** | Neither directly | No email widget. Use an HTTP Request or Run Function widget to call the Email API. The Resolve Profile widget can find a Memory profile by email |
| **Functions** | Neither directly | No Email helper. Call the API over HTTP |
| **Bulk Messaging** (`/v1/Messages`) | – | Same host and patterns, but **no email channel** |
| **Conversation Orchestrator, Intelligence, Agent Connect** | – | No email channel. Intelligence lists Email as "Not yet available" |
| **Event Streams, Data Destinations** | – | No email events |
| **Segment** | – | No Twilio Email destination; Memory sync only (Chapter 12) |

### 13.2 What Twilio Email and SendGrid share
- **Infrastructure:** the DNS records, `x-sg-*` headers, bounce classifications, warmup table and suppression model.
- **Email Logs and Email Insights** ship to both Consoles at once. The Insights filters for Template, Single send, Marketing campaign and Unsubscribe group are SendGrid features; on a Twilio Email-only account they're empty.
- **Login:** one Twilio login and the Product Switcher cover both. Linking is for logins only.
- ⚠️ **NOT DOCUMENTED:** any data sharing between a SendGrid account and Twilio Email (suppressions, domains, IPs), and any migration guide or official feature-parity table. Moving means re-authenticating domains, re-warming IPs and rewriting code (`personalizations` and Handlebars become `to[]` and Liquid; Bearer `SG.` keys become Basic Twilio keys).

### 13.3 Choosing between them
| The customer needs… | Lean toward |
|---|---|
| Email beside SMS and WhatsApp, one invoice, Twilio keys | **Twilio Email** |
| To send to Memory profiles or Audiences | **Twilio Email** |
| Simple per-email pricing, transactional volume | **Twilio Email** |
| Per-message events pushed to their systems | **SendGrid** (Event Webhook) |
| Reply-to, cc or bcc | **SendGrid** |
| Stored templates, Marketing Campaigns, a campaign UI | **SendGrid** |
| SMTP relay, inbound email, address validation | **SendGrid** |
| EU data residency | **SendGrid** |
| More than 5 sending domains or 5 dedicated IPs | **SendGrid** |
| Verify email OTP or Flex email | **SendGrid** (required by those products) |

:::nugget Many customers will run both
"Twilio Email or SendGrid" is often "both": Twilio Email for app notifications next to their SMS, and SendGrid for Verify, Flex or marketing. That's fine, but each product has its own domains, IPs, suppression lists and reputation. Authenticate the domain in both, keep streams on separate subdomains, and remember an unsubscribe in one doesn't reach the other.
:::

:::quiz
Q: A customer on Twilio Email wants email OTPs from Verify. What do they need?
A: A SendGrid account. Verify's email channel requires a SendGrid Restricted key and dynamic template, set up in the legacy Console. Twilio Email can't be Verify's transport.
Q: Name two needs that point a customer to SendGrid rather than Twilio Email.
A: Any two of: pushed per-message events, reply-to/cc/bcc, stored templates or Marketing Campaigns, SMTP, inbound email, validation, EU residency, more than 5 domains or IPs, Verify or Flex email.
:::

## Quiz: Part III review

Five questions on Chapters 8–13.

:::exam
FILL: One Email API request can include up to ___ recipients.
ANSWER: 10000 | 10,000 | ten thousand
EXPLAIN: Each recipient gets a separate email. SendGrid's limit is 1,000.
REF: 8

MC: How should code handle a 500 from the Email API?
- [ ] Retry immediately
- [ ] Retry with exponential backoff
- [x] Don't retry blindly; check the Operations list first
- [ ] Switch to SendGrid
EXPLAIN: The docs say not to retry a 500, and there's no idempotency key, so a retry can duplicate the send.
REF: 8

MC: What does Twilio Email use for personalization?
- [ ] Handlebars dynamic templates
- [x] Liquid in the request, with per-recipient variables
- [ ] Stored Content templates
- [ ] SendGrid substitutions
EXPLAIN: LiquidJS works in subject, html and text (and headers, tags and ipPoolName).
REF: 9

MULTI: How can a customer track what happened to their emails? Select all that apply.
- [x] Poll the Operation and list its Emails, within 7 days
- [x] Email Logs in the Console, for 30 days
- [ ] An Event Webhook
- [ ] Event Streams email events
EXPLAIN: Twilio Email documents no webhook or Event Streams events.
REF: 10

MC: Which Twilio product can send email through Twilio Email today?
- [ ] Verify
- [ ] Flex
- [x] Your own code, Studio's HTTP Request widget, or Functions calling the Email API
- [ ] The Twilio CLI's email:send
EXPLAIN: Verify, Flex and the CLI all send email through SendGrid.
REF: 13
:::

---

# Part IV: Operate

## Chapter 14: Email Logs and Email Insights

**Why it matters:** with no webhook, these two Console tools are how people see what happened. **Insights** shows the pattern; **Logs** shows the individual messages and the receiving server's exact words.

### 14.1 Email Logs
**Monitor → Logs → Email.** Message-level history for **30 days**.

- **Search** by recipient: a full address or a prefix such as `jane@`, then Enter.
- **Add Filters** (11):

| Filter | How it matches |
|---|---|
| Date Range | Last 3 / 7 / 30 days, or a custom range |
| Timezone | tz database names |
| Subject | **Starts with** (case-sensitive) or **Contains** (every word, any order, case-insensitive) |
| Status | Delivered, Processed, Deferred, Bounced, Dropped, Blocked |
| Response | Starts with (for example `550`) or Contains. Periods don't split words: search a full IP or domain |
| From Email | Address or prefix |
| Message ID | Exact |
| Outbound IP | IP or prefix |
| Category | One or more |
| Event | Processed, Deferred, Delivered, Bounce, Dropped, Open, Click, Spam Report, Unsubscribe, Group Unsubscribe, Group Resubscribe |
| API Key ID | The key's ID, not its secret |

- Clear one filter with **Clear** or **X**; remove them all with **+ Add Filters → Clear all**.
- New filters (sender, sending IP, event, API key) and any-order text search shipped **November 12, 2026**, in both the Twilio and SendGrid Consoles.

### 14.2 Email Insights
**Monitor → Insights → Email.** GA **November 5, 2026**, free, near real-time.

| Tab | Shows |
|---|---|
| **Overview** | Processed, Delivered, Open Rate, Click Rate; the event funnel (dropped, processed, delivered, bounced, blocked, opened, clicked); events over time; top devices |
| **Delivery Errors** | Processed, Bounced, Blocked, Deferred; bounces and blocks over time by **classification**; delivery issues **by domain** and **by IP** (hard bounces, deferral rate, average delivery time, blocks) |
| **Audience Health** | Open, click, spam report and unsubscribe rates; opens by country; engagement by domain; engaged recipients over time; **frequency distribution**; **time since last open** |

- **View Logs** opens Email Logs with the same date range and filters, as long as the messages are within the 30-day Logs window.
- Filters: date range, recipient domain, category, template (all tabs); **Exclude machine opens** (Overview, Audience Health); IP pool (Delivery Errors); device, client, country (Audience Health). Filters combine with AND; comma-separated values with OR. Frequency distribution and time since last open ignore filters.
- Events are grouped by **send date**, so recent days keep rising as opens arrive. Everything is in **UTC**. History starts **August 20, 2026**.
- No Insights API. ⚠️ **NOT DOCUMENTED:** a stats API for Twilio Email.

:::nugget Turn on "Exclude machine opens"
Apple Mail Privacy Protection fetches every image, including the open pixel, whether or not the person reads the email. Insights **includes** those machine opens by default, which can double an open rate. Use **Exclude machine opens** whenever you judge engagement, and weight clicks, which machines don't make.
:::

### 14.3 The diagnose loop
1. **Insights → Delivery Errors:** find the pattern, for example Reputation blocks rising at `gmail.com` since Tuesday.
2. **Delivery issues by domain / by IP:** is it one provider, one IP, one pool?
3. **View Logs:** open the affected messages.
4. **Read the Response:** the SMTP code and text say why (Chapter 16).

### 14.4 The reputation score
"When your Twilio Email dashboard appears, the email reputation score can be found on the left." It's an approximation from basic mailbox-provider metrics. ⚠️ **NOT DOCUMENTED:** the formula. SendGrid's SEQ engagement score isn't part of Twilio Email.

:::console Logs and Insights
- **Logs:** **Monitor → Logs → Email**. Search a recipient, then add Status, Response and Event filters.
- **Insights:** **Monitor → Insights → Email**: Overview, Delivery Errors, Audience Health.
- **What to look at:** delivery and block rates **per recipient domain**, not the overall average; classification trends; engagement with machine opens excluded; deferral rate and average delivery time by IP.
:::

:::quiz
Q: Open rates jumped after a customer's audience shifted to iPhones. Did engagement improve?
A: Probably not. Apple Mail Privacy Protection creates machine opens, which Insights includes by default. Filter with Exclude machine opens and look at clicks.
Q: Insights shows Reputation blocks rising at Gmail. What's the next step?
A: Check Delivery issues by domain and by IP to see where it's concentrated, then click View Logs and read the SMTP responses from Gmail.
:::

## Chapter 15: Mailbox provider rules: Gmail, Yahoo and Microsoft

**Why it matters:** these rules are enforced at the SMTP door. Twilio Email's own provider pages cover the authentication part and leave out two big pieces, one-click unsubscribe and the 0.3% spam ceiling, so you need the full picture.

### 15.1 Who's a bulk sender?
- **Gmail:** about **5,000 or more messages in 24 hours** to personal Gmail accounts, counted per **primary domain**: all mail from `example.com` and its subdomains, through every platform (Twilio Email, SendGrid, the CRM).
- **Bulk status is permanent.**
- **Yahoo** and **Microsoft** (Outlook.com, Hotmail, Live and MSN consumer mailboxes) use the same ~5,000/day line. **Orange** (France) requires DMARC above **1,000** a day.

### 15.2 The requirements
| Requirement | All senders (Gmail) | Bulk senders (Gmail, Yahoo, Microsoft) |
|---|---|---|
| SPF / DKIM | SPF **or** DKIM | SPF **and** DKIM |
| DMARC | – | Published (`p=none` is enough), aligned with the From domain |
| Reverse DNS | Valid forward and reverse DNS | Same |
| TLS | Required | Required |
| Spam rate | Below 0.3% | Below **0.3%**; aim for under **0.1%** |
| One-click unsubscribe | – | Marketing mail: RFC 8058 headers plus a visible link |
| Honor unsubscribes | – | Within **2 days** |

- Twilio Email's provider pages say SPF and DKIM are required at any volume and DMARC above 5,000 a day. That's stricter than Google's literal rule and fine to follow. ⚠️ They **omit** one-click unsubscribe and the 0.3% ceiling, both of which the providers enforce.
- Twilio Email covers authentication and alignment through domain authentication. **One-click headers and unsubscribe processing are yours** (Chapter 11).

### 15.3 Enforcement timeline
| Date | What happened |
|---|---|
| Feb 1, 2024 | Gmail and Yahoo begin enforcing: non-compliant mail is **deferred** |
| Apr 2024 | A growing share is **rejected** |
| Jun 1, 2024 | One-click unsubscribe deadline. Senders over 0.3% lose Gmail mitigation |
| May 5, 2025 | **Microsoft** rejects non-compliant bulk mail with `550 5.7.515` |
| Nov 2025 | Gmail ramps up to **temporary and permanent rejections** |

- ⚠️ **CONFLICT:** Twilio Email's Microsoft page prints the code as `550; 5.7.15`. Microsoft's is **`550 5.7.515`**.
- Gmail restores mitigation eligibility after **7 consecutive days below 0.3%**.

### 15.4 Provider notes from the Twilio Email docs
| Provider | Feedback loop | Blocklist | Note |
|---|---|---|---|
| **Gmail** | Postmaster Tools plus a `Feedback-ID` header; no per-recipient complaints | Proprietary | Twilio's page cites `550 5.7.40` for a misaligned From; that code isn't in Google's list. Google uses 4.7.32 and 5.7.26 |
| **Yahoo** (also AOL, AT&T, Comcast, Verizon mail) | DKIM-based; Twilio receives it and applies **two DKIM signatures** | Spamhaus | Defers more than others when patterns change |
| **Microsoft Outlook.com** | JMRP inside SNDS | Proprietary | Especially sensitive to recipients unengaged for **6 months** |
| **Microsoft 365** | – | Proprietary | Business tenants set their own policy |
| **Apple iCloud** | None | Proofpoint | Private Relay addresses can need extra setup |
| **Orange** | Signal Spam (Twilio **doesn't** subscribe) | Own, plus Abusix, Spamhaus, Cloudmark | DMARC above 1,000/day; spam rate ≥0.6% risks throttling |

- ⚠️ **CONFLICT:** the provider overview says "Microsoft doesn't offer a FBL"; the Microsoft page describes JMRP, which is one.

:::nugget Gmail complaints don't show up in Insights
Gmail sends no per-recipient complaints, so Insights' spam report rate barely includes Gmail users. A program can show 0.02% in Insights and 0.4% in Google Postmaster Tools. For any sender with real Gmail volume, Postmaster Tools is required: verify the domain there on day one.
:::

Check a program against these rules. The starting numbers belong to a sender who's crossed 5,000 a day to Gmail without one-click unsubscribe headers:

:::widget email-health
:::

:::quiz
Q: A brand sends 3,000 a day to Gmail through Twilio Email and 3,000 through SendGrid, both from `@example.com`. Are they a bulk sender?
A: Yes. Gmail counts all mail from the primary domain across platforms, so 6,000 a day makes them bulk, permanently.
Q: Which bulk-sender requirements does Twilio Email not handle for you?
A: One-click unsubscribe headers and processing, honoring unsubscribes within 2 days, keeping the spam rate under 0.3%, and moving DMARC beyond the starter record.
:::

## Chapter 16: Bounces, blocks and deferrals

**Why it matters:** every deliverability incident starts as a change in these numbers. Reading the SMTP response, not just the status, is the core diagnostic skill.

### 16.1 The three failure modes
| | Deferred | Bounced | Blocked |
|---|---|---|---|
| SMTP code | `4xx` (temporary) | `5xx`, bad address (`550 5.1.1`) | `5xx` for anything else, or a deferral that ran out |
| Twilio retries? | Yes, up to **72 hours** with backoff | No | No |
| Future sends | – | **Dropped** (Bounces list) | Attempted (⚠️ see Chapter 2) |
| Usually means | Throttling, a full mailbox, a busy server | The address doesn't exist | Reputation, content, authentication, a blocklist |

- **Dropped** isn't a delivery failure: Twilio never tried, because the address is suppressed.
- After 72 hours of deferrals, the message becomes **Blocked**.

### 16.2 The seven classifications
Insights (Delivery Errors) labels every bounce and block:

| Classification | Means | Do |
|---|---|---|
| **Invalid Address** | Bad syntax or no such mailbox | Fix acquisition: confirmed opt-in, CAPTCHA, no bought lists, sunset old addresses |
| **Technical** | DNS, authentication or connection problems | Check domain verification, DMARC and alignment. A short spike at one provider needs no action |
| **Content** | The provider thinks the content is spam or unsafe | Remove public link shorteners, keep text with images, check linked domains |
| **Reputation** | Your domain or IP reputation | Narrow to engaged recipients, slow down, check blocklists |
| **Frequency/Volume Too High** | Too much, too fast, for one provider | Spread the send across hours; slow down at that provider |
| **Mailbox Unavailable** | Mailbox full, disabled or suspended | Stop mailing addresses that fail repeatedly |
| **Unclassified** | Ambiguous responses | Read the raw response |

- The category a response falls into can change as providers change their messages.

### 16.3 Deferrals
| Deferral message | Type | Do |
|---|---|---|
| IPs reached ISP-suggested hourly limits | External | You exceeded the warmup limits on a new IP: reduce the rate |
| IPs were throttled by recipient server | External | Nothing; Twilio retries |
| IPs reached ISP-suggested max connection limits | Internal | Nothing |
| IPs reached max port limit | Internal | Add IPs |
| IP reached max connection limit | Internal | Add IPs |

- **External** deferrals come from the provider; **internal** ones are Twilio pacing itself to protect your reputation.
- Judge impact by **end-to-end time** (delivered minus processed). Many deferrals with low delivery time is fine. Insights shows **average delivery time** by domain and IP.
- Schedule at off-peak minutes (10:53, not 11:00).
- Since November 2025, persistent `4.7.x` deferrals at Gmail can turn into `5.7.x` rejections.

### 16.4 Gmail's codes
| Temporary | Permanent | Meaning |
|---|---|---|
| 4.7.23 | 5.7.25 | No PTR, or it doesn't forward-confirm |
| 4.7.27 | 5.7.27 | SPF failure |
| 4.7.29 | 5.7.29 | No TLS |
| 4.7.30 | 5.7.30 | DKIM failure |
| 4.7.31 | – | No DMARC record |
| 4.7.32 | – | From isn't aligned with SPF or DKIM |
| – | 5.7.26 | Unauthenticated, or DMARC failed |
| 4.7.28 | – | Rate limited: unusual volume or complaints |

:::nugget Read the whole response
The three-digit code says temporary or permanent. The enhanced code (`5.7.26`, `4.7.28`) and the text say why. "550" alone could be a dead mailbox, a DMARC failure or a blocklisting, which need completely different fixes. Before recommending anything, pull five raw responses from the failing provider in Email Logs (filter Status = Blocked, Response contains the domain).
:::

Sort these responses by what Email Logs would show:

:::widget email-response
:::

:::console Bounces and blocks
- **Insights → Delivery Errors:** classifications over time; delivery issues by domain and IP.
- **Logs:** filter **Status** (Bounced, Blocked, Deferred) and **Response** (for example starts with `550`).
- **Suppressions → Bounces / Blocks:** each entry has the reason; **Export all** to group them.
- **Settings → Event → Forward Bounce Messages** to get bounce notices by email.
- **What to look at:** which classification grew, at which provider, from when; the top five raw responses.
:::

:::quiz
Q: Blocks at Outlook.com jumped overnight; Gmail and Yahoo are normal. What do you do first?
A: Pull raw responses from Microsoft domains in Email Logs. `550 5.7.515` means authentication or DMARC for bulk senders; a blocklist or reputation message means look at what changed (list, volume, content) and check SNDS and JMRP.
Q: A deferral says "IPs reached ISP-suggested hourly limits." What's going on?
A: It's the warmup limit on a new dedicated IP. Reduce the sending rate, or let overflow handle it; Twilio retries the deferred mail.
:::

## Chapter 17: Blocklists and reputation

**Why it matters:** a blocklisting can stop delivery to millions of mailboxes at once. Who fixes it depends on whether you're on shared or dedicated IPs.

### 17.1 Who handles a listing
| | Shared IPs | Dedicated IPs |
|---|---|---|
| Monitoring and delisting | Twilio monitors and remediates "if delisting is possible" | **You** file the delisting request; Twilio can assist |
| Spamhaus | Twilio and Spamhaus are already working on it: don't open a ticket | You request it |
| Moving pools because of a listing | Twilio can't move you | – |
| Domain listings | The domain's admin requests delisting | Same |

- Delisting without fixing the cause gets harder after the second or third time.
- The blocklist page labels these sections "Trial and Essentials" and "Pro and Premier", which are SendGrid plan names. Read them as shared and dedicated.

### 17.2 The common lists
| List | Notes |
|---|---|
| **Spamhaus** | The most widely used. Twilio contacts listed customers proactively |
| **Proofpoint** | Often list hygiene. Allow 72 hours, then email postmaster@proofpoint.com. Reverse DNS and custom link branding help |
| **Cloudmark** | Used by many ISPs (MX at `*.cloudfilter.net`) |
| **SpamCop** | Releases automatically after 24 hours; no delisting requests |
| **Microsoft Outlook** | Reply to Microsoft's first email instead of opening a new ticket |
| **Microsoft 365** | Codes 5.7.606–649 |
| **Abusix** | Often URL listings |
| **Return Path / Validity** | Reputation-based list |
| **Vade Secure** | European providers |
| **MIPSpace** | Targets bulk mail; transactional-only senders can request exclusion |
| **UCE Protect** | Twilio takes no action because it charges for "express delisting" |

### 17.3 Building and keeping reputation
From the Twilio Email reputation guidance:
- **Collect addresses with consent:** opt-in only, double opt-in where you can, CAPTCHA on forms. Purchased or third-party lists violate the Twilio AUP.
- **Authenticate everything** that sends as your domain.
- **Warm up** new IPs, and keep **volume consistent**: ramp big campaigns up over days and back down.
- **Sunset** unengaged recipients: send less, then stop. Microsoft is especially sensitive past 6 months.
- **Honor unsubscribes and spam reports.** Make unsubscribing easier than reporting spam.
- **Watch for abuse:** account takeover, snowshoeing (spreading mail across domains or IPs to dilute metrics), DKIM replay and subscription bombing (bots signing victims up to many lists). CAPTCHA and confirmed opt-in stop the last one.

:::nugget Reputation is earned per domain, not per product
Mailbox providers judge your domain and IPs by how recipients react, whichever product sent the mail. If the same domain sends through Twilio Email and SendGrid, a bad SendGrid campaign hurts the Twilio Email receipts too. Separate streams by subdomain, and treat the domain's reputation as one thing to protect.
:::

:::quiz
Q: A customer on shared IPs sees Spamhaus listings in bounce responses. Should they open a ticket?
A: No. For shared IPs, Twilio and Spamhaus are already working on it. On a dedicated IP, they'd file the delisting themselves after fixing the cause.
Q: What's subscription bombing, and how do you prevent it?
A: Bots sign a victim's address up to many lists at once, flooding them. It hurts every sender involved. CAPTCHA and confirmed (double) opt-in on signup forms prevent it.
:::

## Chapter 18: Consent, content and the Twilio Email Policy

**Why it matters:** the Twilio Email Policy is stricter than the law, and breaking it ends accounts. Customers should hear it in onboarding, not in an enforcement email.

### 18.1 The Twilio Email Policy (updated April 9, 2026)
**Consent:**
- **Transactional email is exempt.** Everything else needs **affirmative consent**: freely given, per recipient and **per sender**, informed and unambiguous.
- Tell people who you are, how you'll use their address, what you'll send and how to withdraw.
- Consent covers only what was described and **can't be transferred**, even to affiliates.
- **Re-consent** after an "extended period of non-engagement" (no number given).
- **Keep proof** of consent (date and method) until it's withdrawn, and provide it on request.

**Every non-transactional email must include:** a physical mailing address, a clear unsubscribe link and a privacy policy link. Honor opt-outs **within 10 days** (sooner where law requires), and don't mail again without new consent.

**Prohibited practices:**
- Purchased or rented lists; unsolicited bulk email; scraped addresses; role aliases (info@) without consent.
- Sending to **SMS gateways**; using third-party domains without permission.
- **Tracking pixels or cookies before legally required consent.**
- Snowshoeing, waterfalling, falsified headers.
- **Security testing or simulated phishing.**
- Excessive free-trial accounts.

**Prohibited content:** sexually explicit material, escort and mail-order-bride services, unapproved health claims, prescription drug ads, phishing, chain letters, pyramid schemes, malware. **Age-gated** content (alcohol, firearms, gambling, tobacco, cannabis) needs age verification.

**Enforcement** is case by case: complaints from providers or law enforcement, "an unreasonable number" of spam complaints, excessive blocklistings. **No numeric thresholds** are published. Don't quote one.

- ⚠️ **CONFLICT:** the policy bans tracking pixels before legally required consent, but Twilio Email documents no way to turn open tracking off. Raise it with Twilio for customers in consent-first jurisdictions.

### 18.2 The laws, briefly
| | CAN-SPAM (US) | CASL (Canada) | GDPR (EU) |
|---|---|---|---|
| Model | Opt-out | Opt-in, before the first message | Consent or another lawful basis, documented |
| Must include | Honest headers and subject, a physical address, an opt-out | Sender ID, contact details, an unsubscribe | Easy withdrawal; data-subject rights |
| Opt-outs | Within 10 business days | Within 10 business days | Without undue delay |

- The mailbox providers' 2-day rule (Chapter 15) is the strictest you'll meet; design for it.

### 18.3 HIPAA, residency and retention
- **Twilio Email is not HIPAA eligible.** Keep PHI out of content, subjects, tags and headers.
- ⚠️ **NOT DOCUMENTED:** EU data residency or regions for Twilio Email. It isn't on the IE1 (Ireland) region list; treat it as US-only. SendGrid has EU residency.
- Retention: API 7 days, Logs 30 days, Insights aggregates 13 months.

### 18.4 List hygiene and content
- **Spam traps** never engage, and one hit can block you:
  - **pristine** (never a real person: bought lists, bots)
  - **recycled** (abandoned addresses repurposed: no sunsetting)
  - **typo** (`gmial.com`: careless collection)
- **Sunset:** send less to people who haven't engaged in a month or more, re-engage at around 6 months, then stop. High-frequency senders should sunset sooner.
- **Content:** no image-only emails; keep real text alongside images. No public link shorteners. Avoid deceptive "Re:" or "Fwd:" subjects. Every linked domain's reputation counts.

:::nugget Who you send to beats what you send
When placement drops, customers want to rewrite subject lines. Mailbox providers judge mostly on how recipients react, and people who never asked for the mail, or stopped reading months ago, react badly whatever it says. Fix acquisition and sunsetting first; then test content.
:::

:::quiz
Q: A customer wants to send a simulated phishing test to employees through Twilio Email. Allowed?
A: No. The Twilio Email Policy prohibits security testing and simulated phishing.
Q: Can a healthcare customer send appointment reminders with diagnosis details through Twilio Email?
A: No. Twilio Email isn't HIPAA eligible, so PHI can't go in the content, subject, tags or headers.
:::

## Chapter 19: Deliverability playbook: diagnosing a drop

**Why it matters:** this is the job. A customer says "our emails are going to spam," and you need to get from that sentence to a cause and a plan, with evidence, using the tools Twilio Email gives you.

### 19.1 Scope it first
1. **What changed, and when?** Pin a start date in Insights. Then ask what else changed: a new list, campaign type, IP or domain, a volume spike, a DNS change, or a new platform sending as the same domain.
2. **Which provider?** **Delivery issues by domain.** One provider points to reputation or policy there; all of them points to authentication or the list.
3. **Which stream?** Filter by tag-derived category, IP pool or subaccount.
4. **Which symptom?** Bounces, blocks, deferrals, falling opens with steady delivery (spam folder), or drops (your own suppressions).

### 19.2 Then work down the stack
| Layer | Check | Where |
|---|---|---|
| **Authentication** | Domain Verified; SPF, DKIM and DMARC pass and align in a received message ("Show original" in Gmail); DMARC didn't just tighten | Communications → Email → Domains; message headers; DMARC reports |
| **Infrastructure** | IP warmup state; idle IPs; pool used per send; overflow setting; shared volume against the 1M cap | Settings → IP Addresses; Logs (Outbound IP) |
| **Provider rules** | One-click headers on marketing; unsubscribes within 2 days; Gmail spam rate under 0.3% | A received message; your unsubscribe endpoint; Postmaster Tools |
| **Reputation and engagement** | Opens with machine opens excluded, by domain; reputation score; blocklists | Insights → Audience Health; dashboard; blocklist lookups |
| **List and acquisition** | Bounce trend; new sources; sunset policy; consent records | Insights → Delivery Errors; the customer's signup flow |
| **Content** | Link domains, shorteners, image/text balance | A sample message |

### 19.3 Common patterns
| Pattern | Likely cause | First fix |
|---|---|---|
| Blocks at Outlook.com with `550 5.7.515` | Failing SPF, DKIM or DMARC for a bulk sender | Check domain verification; publish DMARC |
| Gmail `4.7.28` deferrals after a big send | Volume spike or complaints | Slow down at Gmail; send only to recent engagers; check Postmaster |
| Delivery steady, opens collapsing at one provider | Spam-foldering | Narrow to engaged recipients for a few weeks, then ramp back |
| Hard bounces jump in one day | An old or bought list was imported | Stop that segment; review the source |
| Mail delayed after buying a dedicated IP | Warmup caps; overflow set to shared IPs only and shared capacity busy | Check overflow behavior; reduce the daily target during warmup |
| Unexpected Dropped status | The address is suppressed (bounce, unsubscribe, spam report) | Check the suppression lists; don't remove addresses without a reason |
| Marketing mail missing one-click | No `List-Unsubscribe` headers | Add both headers in `content.headers` (Chapter 11) |

### 19.4 Write it down
1. **Evidence:** the metric, the provider, the date range, five raw responses from Logs.
2. **Cause:** one sentence, naming the layer from 19.2.
3. **Plan:** the fix, who owns it (DNS team, marketing, engineering), and the ramp (for example "engaged-90-days only for two weeks, then +25% a day").
4. **What to watch:** the Insights metric that proves it worked, and when you'll check.

:::nugget Recovery is slow on purpose
Providers lose trust fast and give it back slowly. A sender who cleans their list on Monday won't see Gmail recover by Wednesday. Plan in weeks: send only to the most engaged, hold volume while blocks fall, then grow by about a quarter a day. Gmail's 0.3% rule makes the clock explicit: 7 straight clean days before you're even eligible for mitigation.
:::

:::checklist Deliverability readout
- [ ] Start date and the change around it identified in Insights
- [ ] Split by recipient domain, stream and symptom
- [ ] Five raw SMTP responses collected from Email Logs
- [ ] Authentication and alignment confirmed in a received message's headers
- [ ] IP warmup state, pool use and overflow setting checked
- [ ] Postmaster Tools spam rate and opens (machine opens excluded) reviewed
- [ ] Cause written in one sentence, with an owner and a ramp plan
:::

:::quiz
Q: Problems start at every provider the day a customer moved DNS hosts. First hypothesis?
A: The domain authentication records (or DMARC) didn't move, so SPF, DKIM or alignment now fails everywhere. Check the domain's status in Communications → Email → Domains and a received message's headers.
Q: What are the four parts of a deliverability readout?
A: Evidence (metric, provider, dates, raw responses), cause (one sentence and its layer), plan (fix, owner, ramp), and what to watch to confirm it worked.
:::

## Quiz: Part IV review

Five questions on Chapters 14–19.

:::exam
MC: Where do you see the receiving server's exact response for a message?
- [ ] The Operation resource
- [x] Email Logs, in the Response field
- [ ] Email Insights' Overview tab
- [ ] Event Streams
EXPLAIN: Monitor → Logs → Email. Insights shows patterns; Logs shows messages.
REF: 14

FILL: Gmail and Yahoo's spam rate ceiling is ___%.
ANSWER: 0.3 | 0.30 | .3
EXPLAIN: Aim for under 0.1%. Twilio Email's provider pages leave this out.
REF: 15

MC: Insights shows an open rate of 60% for an iPhone-heavy audience. What's the first thing to do?
- [ ] Celebrate
- [x] Apply Exclude machine opens
- [ ] Turn off open tracking
- [ ] Switch IP pools
EXPLAIN: Apple Mail Privacy Protection machine opens are included by default.
REF: 14

MULTI: Which are true of blocks? Select all that apply.
- [x] They're refusals for reasons other than a bad address
- [x] A deferral that runs out after 72 hours becomes a block
- [ ] They always mean the address doesn't exist
- [x] A DMARC rejection is a block
EXPLAIN: Bounces are bad addresses; blocks are refusals of the sender.
REF: 16

MC: Which is prohibited by the Twilio Email Policy?
- [ ] Sending receipts without marketing consent
- [x] Sending simulated phishing tests
- [ ] Using tags
- [ ] Sending from a subdomain
EXPLAIN: Security testing and simulated phishing are prohibited practices.
REF: 18
:::

---

# Part V: Capstone

## Chapter 20: Capstone: Twilio Email in 30 minutes

**What you'll do:** send real email through Twilio Email and see every concept in this book: a Standard key, an authenticated domain, a Liquid send with tags, an operation you poll, Email Logs, authentication results in the headers, DIY one-click headers, and a suppressed address that's dropped even though the API says 202.

**You need:** an **upgraded** Twilio account in the new Console (the trial only sends canned content to yourself), a domain where you can add DNS records, `curl` and `jq`, and a Gmail inbox. You'll use a plus-address (`you+capstone@gmail.com`) for the suppression test so nothing real gets suppressed.

### Step 1: A key and your details (3 min)
1. **Builder tools → API Key & creds → API Keys & auth tokens.** Create a **Standard** key named `email-capstone`. Copy the secret now.

```bash title="Save your details"
export TWILIO_API_KEY="SKxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export TWILIO_API_SECRET="your-secret"
export FROM="capstone@example.com"          # on the domain you'll authenticate
export ME="you@gmail.com"
export ME_PLUS="you+capstone@gmail.com"
```

### Step 2: Authenticate the domain (8 min, plus DNS time)
1. **Communications → Email → Domains → Create authenticated domain.** Enter your domain and click **Next**.
2. Pick **Automated setup** if your DNS provider is on the list; otherwise **Manual setup**. (Remember: you can't switch.)
3. For manual, add the three CNAMEs and the DMARC TXT (host part only at GoDaddy, Route 53 or Namecheap). If the domain already has a DMARC record, keep it and skip that one.
4. Click **Verify** until the status is **Verified**.

:::checklist Checkpoint: domain
- [ ] The domain shows Verified
- [ ] You can name the four records and what each one does
:::

### Step 3: Send with Liquid and tags (4 min)

```bash title="Send to two recipients"
curl -s -X POST https://comms.twilio.com/v1/Emails \
  -u "$TWILIO_API_KEY:$TWILIO_API_SECRET" -H "Content-Type: application/json" \
  -d "{\"from\":{\"address\":\"$FROM\",\"name\":\"Booklet Capstone\"},
       \"to\":[{\"address\":\"$ME\",\"variables\":{\"firstName\":\"Ada\"}},
               {\"address\":\"$ME_PLUS\",\"variables\":{\"firstName\":\"\"}}],
       \"content\":{\"subject\":\"Capstone: hi {{ firstName | default: \\\"there\\\" }}\",
                    \"html\":\"<p>Hi {{ firstName | default: \\\"there\\\" }}. <a href=\\\"https://www.twilio.com/docs/email\\\">A link</a>.</p>\"},
       \"tags\":{\"run\":\"capstone-1\"}}" | tee /tmp/op.json | jq
export OP=$(jq -r .operationId /tmp/op.json)
```

- You should get **202** and an `operationId`. Both messages arrive in your Gmail inbox (plus-addresses deliver to you). One subject says "hi Ada", the other "hi there".

### Step 4: Track it through the API (4 min)

```bash title="Poll the operation, then list its emails"
curl -s -u "$TWILIO_API_KEY:$TWILIO_API_SECRET" \
  "https://comms.twilio.com/v1/Emails/Operations/$OP" | jq '{status, stats}'

curl -s -u "$TWILIO_API_KEY:$TWILIO_API_SECRET" \
  "https://comms.twilio.com/v1/Emails?operationId=$OP" | jq '.emails[] | {id, to: .to[0].address, status}'

curl -s -u "$TWILIO_API_KEY:$TWILIO_API_SECRET" \
  "https://comms.twilio.com/v1/Emails?tags=run:capstone-1;" | jq '.emails | length'
```

- Watch the operation go to `COMPLETED` and the emails move from `SENT` to `DELIVERED`, and to `OPENED` after you open one.

:::checklist Checkpoint: tracking
- [ ] The operation reached COMPLETED and its stats add up
- [ ] You found both emails by operationId and by tag
- [ ] You can explain why your code would need to store these within 7 days
:::

### Step 5: Logs and headers (5 min)
1. **Monitor → Logs → Email.** Search your address. Open the message and find **Processed**, **Delivered**, and **Open** after you open it. Note the **Outbound IP** and **API Key ID**.
2. In Gmail, open the message → **⋮ → Show original**. Find **SPF**, **DKIM** and **DMARC**: all should say PASS. **mailed-by** is your return-path subdomain; **signed-by** is your domain.

:::checklist Checkpoint: logs and authentication
- [ ] You found the message in Email Logs with its events
- [ ] SPF, DKIM and DMARC pass, and you know which domain each used
:::

### Step 6: One-click headers (3 min)
Send one more with the RFC 8058 headers (pointing at a URL you control, or a placeholder for this test):

```bash title="Add List-Unsubscribe headers"
curl -s -o /dev/null -w "%{http_code}\n" -X POST https://comms.twilio.com/v1/Emails \
  -u "$TWILIO_API_KEY:$TWILIO_API_SECRET" -H "Content-Type: application/json" \
  -d "{\"from\":{\"address\":\"$FROM\",\"name\":\"Booklet Capstone\"},\"to\":[{\"address\":\"$ME\"}],
       \"content\":{\"subject\":\"Capstone: one-click\",\"html\":\"<p>Unsubscribe headers test.</p>\",
         \"headers\":{\"List-Unsubscribe\":\"<https://example.com/unsub/one-click?u=test>, <mailto:unsubscribe@example.com>\",
                      \"List-Unsubscribe-Post\":\"List-Unsubscribe=One-Click\"}},
       \"tags\":{\"run\":\"capstone-2\"}}"
```
- In **Show original**, confirm both headers arrived. That's the piece Twilio Email leaves to you.

### Step 7: Suppress, then get dropped (3 min)
1. Open the **Global Unsubscribes** suppression list → **Add global unsubscribes** → enter `you+capstone@gmail.com` → **Add**.
2. Run Step 3's command again.
3. The API still returns **202**. In **Email Logs**, search `you+capstone@` and look for **Dropped**. Then check what the API reports for that email with Step 4's list command. ⚠️ The docs don't say which status a dropped email gets, so write down what you see.
4. Leave the plus-address suppressed (it's harmless), and **delete the capstone key** when you're done.

:::checklist Checkpoint: suppression
- [ ] The suppressed address showed Dropped in Email Logs
- [ ] You recorded which API status the dropped email had
- [ ] You deleted the capstone API key
:::

:::nugget What the capstone shows
Every send returned 202, including the one Twilio never attempted. The response only says Twilio accepted the request. With no webhook, what happened next lives in the Operation (7 days), Email Logs (30 days) and Insights. A production integration stores the `operationId`, polls, and keeps what it learns.
:::

## Final exam

Twelve questions across the whole book. Aim for 10 or more correct before you lead a customer session.

:::exam
MC: A customer says "we use Twilio for email." What's the first thing to establish?
- [ ] Their open rate
- [x] Whether they're on Twilio Email (comms.twilio.com) or SendGrid (api.sendgrid.com)
- [ ] Their DMARC policy
- [ ] How many IPs they have
EXPLAIN: The two products have different APIs, credentials, limits and features.
REF: 1

MC: An Email shows UNDELIVERED. What most likely happened?
- [ ] It's still queued
- [x] It was sent but bounced or was blocked
- [ ] The recipient unsubscribed
- [ ] Twilio failed to process it
EXPLAIN: FAILED is an internal processing failure. Check Email Logs for the bounce or block response.
REF: 2

MULTI: Which are part of Twilio Email domain authentication? Select all that apply.
- [x] A one-way choice between automated (Entri) and manual setup
- [x] Three CNAMEs pointing at sendgrid.net
- [x] A starter DMARC record at p=none
- [ ] A choice to manage SPF and DKIM as TXT records yourself
EXPLAIN: Twilio Email always delegates SPF and DKIM by CNAME.
REF: 6

FILL: An account can have at most ___ dedicated IPs in Twilio Email.
ANSWER: 5 | five
EXPLAIN: Plus the shared pool, capped at 1M emails a month per account.
REF: 7

MC: How is Twilio Email's automated warmup different from SendGrid's?
- [ ] It lasts 21 days
- [x] Overflow can go to Twilio's shared IPs, so a single new IP can warm on its own
- [ ] It requires two warm IPs
- [ ] It has no hourly caps
EXPLAIN: SendGrid stopped shared-pool overflow in June 2025.
REF: 7

MC: A developer needs replies to go to support@example.com while sending from orders@example.com. What do you tell them?
- [ ] Set replyTo in the request
- [ ] Add a Reply-To header in content.headers
- [x] Twilio Email has no reply-to field and blocks the header; send from a monitored address or use SendGrid for this stream
- [ ] Use a Liquid variable
EXPLAIN: Reply-To, CC and BCC are on the list of headers you can't override.
REF: 8

MC: How does a customer get per-message delivery events into their systems?
- [ ] Configure the Event Webhook
- [ ] Subscribe to com.twilio.email events in Event Streams
- [x] Poll Operations and Emails within 7 days and store the results
- [ ] Use the Segment Twilio Email source
EXPLAIN: No webhook, Event Streams events or Segment source exist for Twilio Email.
REF: 10

MULTI: What must a marketing sender do themselves on Twilio Email? Select all that apply.
- [x] Set List-Unsubscribe and List-Unsubscribe-Post headers
- [x] Process one-click and mailto unsubscribes
- [x] Get unsubscribed addresses onto Global Unsubscribes (or filter them out) within 2 days
- [ ] Turn on Subscription Tracking in Settings
EXPLAIN: Twilio Email documents no subscription tracking setting.
REF: 11

MC: What's the documented way to send Twilio Email to Segment profiles?
- [ ] The Segment Twilio Email destination
- [x] Sync profiles to Conversation Memory, then send to profileId recipients
- [ ] Engage Premier email
- [ ] Data Destinations
EXPLAIN: Segment → Memory (Conversation Memory Sync or the Actions destination) → Email API.
REF: 12

MC: Which product can't use Twilio Email as its email transport?
- [ ] Your own application
- [ ] A Studio flow with an HTTP Request widget
- [x] Verify's email channel
- [ ] A Twilio Function
EXPLAIN: Verify requires a SendGrid integration. So do Flex email and the CLI.
REF: 13

MC: Outlook.com rejects mail with 550 5.7.515. What's the fix?
- [ ] Warm the IP more slowly
- [x] Make SPF, DKIM and an aligned DMARC record pass for the sending domain
- [ ] Shrink the images
- [ ] Add a List-Unsubscribe header
EXPLAIN: Microsoft's bulk-sender authentication rejection, enforced since May 5, 2025.
REF: 15

MC: Is Twilio Email HIPAA eligible?
- [ ] Yes, with a BAA
- [ ] Yes, in a HIPAA Project
- [x] No; keep PHI out of email content, subjects, tags and headers
- [ ] Only on dedicated IPs
EXPLAIN: The Email channel isn't HIPAA eligible.
REF: 18
:::

## Appendix A: Numbers cheat sheet

| Item | Value |
|---|---|
| GA | May 5, 2026 (new Console only) |
| Price | $0.0013 per email; no plans or monthly fee; dedicated IPs extra |
| Trial | 30 days; 100/day (pricing) or 3,000 emails (trial docs); +3,000 on upgrade; send only to yourself |
| Recipients per request | 1–10,000 |
| Request size | 10 MB (5 MB in the schema) |
| Tags | 10 pairs; key ≤128, value ≤256 characters |
| Scheduling | Up to 7 days ahead (72 hours in a new error page) |
| `ipPoolName` | 2–64 characters |
| List page size | Up to 1,000 |
| API retention | 7 days |
| Email Logs | 30 days; 11 filters |
| Email Insights | History from Aug 20, 2026; 13-month design; UTC; grouped by send date |
| Domains | 5 authenticated domains per account; 4 records (3 CNAME + 1 TXT) |
| Automated DNS | About 55 providers (not Google Cloud DNS or Azure DNS) |
| Branded links | 1 per account; 4 records with Auto SSL, 2 without |
| Shared IPs | 1M emails a month per account |
| Dedicated IPs | Up to 5 per account |
| IP pools | `default` plus up to 100; 100 IPs per pool |
| Warmup | 41 days automated, 20/hour → 19.6M/hour; manual PDF 50 → 1M/day in 21 days; re-warm after 30 days idle |
| Deferral retries | Up to 72 hours |
| Global unsubscribes bulk add | 500 at a time |
| Unsubscribe groups (new API) | 200 per account |
| Invalid email reports | Kept 30 days |
| Bulk sender (Gmail, Yahoo, Microsoft) | ~5,000/day per primary domain; permanent. Orange: DMARC above 1,000/day |
| Spam rate | Target under 0.1%; ceiling 0.3%; 7 clean days to regain Gmail mitigation |
| Unsubscribes | Providers: 2 days. Twilio Email Policy: 10 days. CAN-SPAM, CASL: 10 business days |
| Key rotation | At least quarterly |

## Appendix B: Timeline

| Date | Change |
|---|---|
| Feb 1, 2024 | Gmail and Yahoo bulk-sender enforcement begins |
| Jun 1, 2024 | One-click unsubscribe deadline; 0.3% mitigation rule |
| May 5, 2025 | Microsoft Outlook.com rejects non-compliant bulk mail (5.7.515) |
| Jun 23, 2025 | SendGrid's automated warmup stops overflowing to shared IPs (Twilio Email still does) |
| Nov 2025 | Gmail escalates to permanent rejections |
| Dec 1, 2025 | Bulk Messaging on the Communications API (private beta) |
| Dec 15, 2025 | Segment Engage Premier end of life |
| Jan 2026 | Next-generation platform private beta |
| Apr 9, 2026 | Twilio Email Policy updated |
| May 5, 2026 | **Twilio Email GA**; new Twilio Console GA |
| May 6, 2026 | SIGNAL announcement |
| Aug 6, 2026 | Dedicated IPs, IP pools and 41-day automated warmup |
| Aug 20, 2026 | Email Insights history starts |
| Oct 14, 2026 | Twilio Cohorts private beta (now Twilio Audiences) |
| Nov 5, 2026 | Email Insights GA |
| Nov 10, 2026 | Up to 5 dedicated IPs; overflow and fallback settings; 1M/month shared limit |
| Nov 12, 2026 | Email Logs filters and text search |
| Dec 9–11, 2026 | Error pages for a new Email management API (`api.twilio.com/v1/Email/…`) appear |
| Dec 10, 2026 | Settings and shared-IP pages updated |

## Appendix C: Conflicts and gaps in the docs

Check these before quoting them to a customer.

**Conflicts**

| Topic | What the docs say |
|---|---|
| GA date | May 5, 2026 (changelog) vs May 6 (press release) |
| Positioning | "Transactional" (pricing FAQ) vs "transactional and marketing" (docs home) |
| Credentials | API key SID + secret (guides) vs Account SID + Auth Token (reference) |
| Request size | 10 MB (overview) vs 5 MB (schema) |
| Scheduling window | 7 days (API docs) vs 72 hours (error 72022, Dec 2026) |
| Trial | 100 emails a day (pricing) vs 3,000 emails (trial docs) |
| Blocks | "Future mailings OK" (Insights) vs "Block Suppression list" (glossary) |
| Warmup fallback | "Retries for 72 hours" vs overflow to shared pools (same page, and Settings) |
| "Dedicated IP called default" | Settings page; elsewhere `default` is the IP pool |
| Settings page | "Two settings" vs three tabs |
| Profile trait syntax | `${Twilio.Profile.firstName}` vs `${profile.trait.Contact.firstName}` |
| Audience missing trait | Send fails for that recipient vs `default` covers it |
| Cohorts vs Audiences | CohortID (changelog) vs audienceId (docs) |
| Domain setup path | Communications → Email → Domains vs "Settings → Sender Authentication" (a SendGrid path on the reputation page) |
| Plan names | "Trial and Essentials / Pro and Premier" on the blocklist page; Twilio Email has no plans |
| Webhook references | Concept pages mention the "Event Webhook" and `sg_machine_open`; Twilio Email has no webhook |
| Microsoft code | 550 5.7.15 (Twilio) vs 550 5.7.515 (Microsoft) |
| Microsoft feedback loop | "No FBL" (overview) vs JMRP (Microsoft page) |
| Gmail code 5.7.40 | On Twilio's page; not in Google's list |
| Provider rules | One-click unsubscribe and the 0.3% ceiling omitted from Twilio's provider pages |
| Opt-out window | 10 days (Twilio Email Policy) vs 2 days (Gmail, Yahoo) |
| Tracking consent | Policy bans pre-consent tracking pixels; no documented way to turn open tracking off |
| Statuses | API statuses vs Logs events, with no mapping |

**Not documented anywhere we found:** an email webhook or Event Streams events; tracking settings and automatic List-Unsubscribe; a cancel endpoint; inbound email; cc, bcc or reply-to; stored templates; Restricted key permissions for Email; how dropped sends appear in the API; the dedicated IP price, regions and reverse DNS; what happens at the 1M shared cap; subaccount scope for domains, suppressions and settings; the Suppressions page's rail path; a public `twilio-comms` SDK; reference pages for the new management API; EU residency; HIPAA eligibility (stated as not eligible); a SendGrid migration guide or parity table; Segment integration beyond Memory.

## Appendix D: Source index

**Twilio Email docs:** /docs/email; /api/getting-started, /api/overview, /api/mail-send, /api/errors, /api/reference/mail-send-resource, /api/reference/email-operation-resource; /security/domains; /logs; /insights; /suppressions; /settings; /concepts (security/email-authentication, security/secure-account, security/tls, security/abuse-awareness, reputation/establish-maintain-reputation, reputation/shared-ip-addresses, reputation/warm-up-ip-addresses, reputation/spam-reports-and-fbls, deliverability/deferrals, deliverability/blocklists, deliverability/blocklist-provider-insights, deliverability/unsubscribes, inbox-provider-insights and its google, yahoo, microsoft, apple, orange and comcast pages, industry-changelog); /docs/api/errors/72001–72022

**Platform:** /docs/usage/new-twilio-console, /usage/how-do-i, /usage/trials, /usage/trials/try-out-email, /usage/workbench; /docs/iam/api-keys and restricted-api-keys; /docs/iam/organizations; /docs/iam/api/subaccounts; /docs/audiences (getting-started, bulk-messaging-and-email); /docs/bulk-messaging (getting-started, audiences, personalization, events, api/message-resource); /docs/conversations, /conversations/memory (identity-resolution, segment-customer-memory-integration), /conversations/orchestrator/concepts/channels, /conversations/intelligence/cross-channel-support, /conversations/agent-connect/channels; /docs/events/event-types-overview; /docs/data-destinations; /docs/studio/widget-library (resolve-profile, create-or-update-profile); /docs/global-infrastructure

**Overlaps:** /docs/verify/email and errors 60217, 60428; /docs/flex/admin-guide/setup/email; /docs/twilio-cli/examples/send-email-sendgrid; /docs/sendgrid/ui/account-and-settings/twilio-login-overview; /docs/sendgrid/ui/analytics-and-reporting/email-insights; /docs/sendgrid/concepts/reputation/warm-up-ip-addresses; /docs/segment/connections/destinations/catalog (actions-twilio-messaging, actions-memora, actions-sendgrid); the Communications API spec at github.com/twilio/comms-oai

**Policy and pricing:** twilio.com/en-us/legal/service-country-specific-terms/email (Twilio Email Policy, Apr 9, 2026); twilio.com/en-us/products/email-api/twilio-pricing; Architecting for HIPAA on Twilio

**Changelog:** twilio-email-ga and new-twilio-console-is-now-generally-available (May 5, 2026); dedicated-ips (Aug 6); twilio-cohorts-for-native-list-building-and-bulk-messaging (Oct 14); email-insights-is-now-generally-available (Nov 5); multiple-ip-purchase-and-ip-overflow-logic (Nov 10); email-logs-new-filters-and-text-search (Nov 12); changes-to-automated-ip-warmup (SendGrid, May 2025); the May 6, 2026 platform press release

**Mailbox providers and regulators:** support.google.com/a/answer/81126 and /mail/answer/14229414; senders.yahooinc.com/best-practices; Microsoft's Outlook high-volume sender post (Apr 2, 2025, updated Apr 29); FTC CAN-SPAM guide; CRTC CASL guidance
