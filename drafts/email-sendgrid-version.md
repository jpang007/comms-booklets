---
id: email
storage: email
order: 4
icon: 📧
short: Email & SendGrid
hero: Email &amp; SendGrid,<br>end to end
blurb: How an email gets from your app to the inbox: authentication, account architecture, IP warmup, Mail Send, the Event Webhook, suppressions, the Gmail, Yahoo and Microsoft sender rules, monitoring and deliverability troubleshooting. Built from Twilio's four-milestone SendGrid onboarding guide and about 250 docs, support articles and changelog entries.
search_hints: 5.7.515|sg_machine_open|asm
---
# Email & SendGrid: the onboarding book

Built 2026-12-11 from Twilio's [Email API Onboarding guide](https://www.twilio.com/docs/sendgrid/onboarding/email-api) and its four milestones (Email Foundations; Evaluate and Plan Your Strategy; Build and Test Your Application; Monitor and Optimize), plus the SendGrid docs at twilio.com/docs/sendgrid, the Twilio Email docs, SendGrid support articles, the Twilio changelog, and the Gmail, Yahoo and Microsoft sender pages. It has the same structure as the Messaging, Flex and WhatsApp booklets.

**How to use it**
- Work through one chapter at a time. Each chapter has knowledge nuggets, code, gotchas and a self-check. Each part ends with a quiz, and there's a final exam.
- **Four interactive tools** are the hands-on part:
  - a **sender authentication record builder and SPF/DMARC checker** (Chapter 3)
  - an **IP warmup planner** (Chapter 7)
  - an **email program health check** against the Gmail, Yahoo and Microsoft rules (Chapter 15)
  - a **"what does SendGrid do with this?" response sorter** (Chapter 17)
- **Find it in the Console** cards show where each feature lives in the SendGrid app (app.sendgrid.com), according to the docs.
- ⚠️ **CONFLICT** marks places where Twilio's docs disagree. Appendix C lists all of them.
- **Two different email products.** This book is about **Twilio SendGrid** (`api.sendgrid.com`, `SG.` API keys). **Twilio Email** (`comms.twilio.com`, Twilio API keys) is a separate product that went GA in May 2026. Chapter 14 covers how they differ.
- **Deliverability is the thread.** Most chapters end in the same place: mailbox providers decide where your mail goes, and they decide on authentication, reputation and engagement. Part IV is written for someone who'll be diagnosing other people's programs.

---

## Contents

**Part I: Foundations**
1. How email works, and where SendGrid fits
2. The message lifecycle: requests, events and suppressions
3. Authentication: SPF, DKIM and DMARC

**Part II: Plan and set up**

4. Plans, signup and account security
5. Account architecture: Subusers, Teammates, API keys and regions
6. Domain authentication, link branding and reverse DNS
7. Shared vs dedicated IPs, IP pools and warmup

**Part III: Build**

8. Sending with the v3 Mail Send API (and SMTP)
9. Dynamic templates and Handlebars
10. The Event Webhook
11. Suppressions, unsubscribe groups and one-click unsubscribe
12. Testing, scheduling, Inbound Parse and Validation
13. Marketing Campaigns
14. Email across Twilio: Twilio Email, Verify, Flex, Studio and Segment

**Part IV: Operate**

15. Mailbox provider rules: Gmail, Yahoo and Microsoft
16. Monitoring: Activity, Email Logs, Insights, SEQ and provider tools
17. Bounces, blocks and deferrals
18. Consent, content, list hygiene and account review
19. Deliverability playbook: diagnosing a drop

**Part V: Capstone**

20. Capstone: an authenticated, tracked send in 30 minutes

**Quizzes:** a 5-question review after each of Parts I–IV, plus a 12-question final exam after the capstone.

Appendix A: Numbers cheat sheet · Appendix B: Timeline 2023–2026 · Appendix C: Conflicts in the docs · Appendix D: Source index

---

# Part I: Foundations

## Chapter 1: How email works, and where SendGrid fits

**Why it matters:** SendGrid's 202 response means "we accepted your request." It doesn't mean "it's in the inbox." Between those two points sit DNS, authentication, the receiving server and the mailbox provider's filters. Almost every customer question in email comes down to which of those steps went wrong.

### 1.1 The path of one email
1. Your application calls SendGrid's **Web API** (or hands mail to its **SMTP relay**).
2. SendGrid accepts it (`202 Accepted`), applies your settings (tracking, suppressions, templates) and queues it.
3. SendGrid's **mail transfer agent (MTA)** looks up the recipient domain's **MX record** in DNS to find its receiving server, connects and offers the message over SMTP.
4. The receiving server checks who you are: the connecting IP, its reverse DNS, **SPF**, **DKIM** and **DMARC** (Chapter 3).
5. It answers with a code. `250` means accepted. `4xx` means "try later" (a **deferral**). `5xx` means "no" (a **bounce** or **block**).
6. If accepted, the **mailbox provider** (Gmail, Yahoo, Microsoft, Apple, a corporate filter) decides where the message goes: **inbox, a tab, spam, or silently deleted**.
7. The recipient opens, clicks, unsubscribes or marks it as spam. Each of those comes back to you as an **event** (Chapter 10).

:::nugget Delivered isn't the inbox
SendGrid's `delivered` event means the receiving server said `250`. The provider can still put the message in spam, and SendGrid can't see that. "Delivered 99%" with falling opens usually means spam-foldering. Watch engagement and Google Postmaster Tools, not just delivery rate.
:::

### 1.2 Vocabulary the docs use loosely
The SendGrid docs say **ISP**, **mailbox provider** and **inbox provider** interchangeably. In this book:

| Term | Means |
|---|---|
| **ESP** (email service provider) | The sender's platform: SendGrid, Twilio Email, others |
| **Mailbox provider (MBP)** | Who hosts the recipient's mailbox: Gmail, Yahoo, Microsoft, Apple iCloud |
| **MTA** | Software that relays mail between servers over SMTP |
| **MX record** | DNS record naming the server that receives mail for a domain |
| **Header From** | The visible sender (`From: orders@example.com`). What DMARC protects |
| **Envelope From / Return-Path** | The hidden bounce address, used in the SMTP conversation. What SPF checks |
| **Big 4 / "MAGY"** | Microsoft, AOL, Gmail, Yahoo, the providers SendGrid's Deliverability Insights singles out |

### 1.3 What decides inbox placement
The Foundations milestone names three factors:
- **DNS:** the "phone book." Receivers look up records about your domain and IPs.
- **Authentication:** SPF, DKIM and DMARC prove you're allowed to send as your domain and that the message wasn't altered.
- **Reputation:** receivers score both your **IP addresses** and your **domain**, based on how their users react to your mail (opens, deletes, spam reports) and on past placement.

Good reputation comes from solid infrastructure, a methodical **IP warmup**, **list hygiene** ("sending to people who want your email") and good content. Of the three, reputation is the one you can't configure. You earn it.

### 1.4 Three ways to send with SendGrid
| Option | Who it's for | The guide's view |
|---|---|---|
| **Web API v3** | Developers building apps | Recommended: "fastest, most flexible, and most secure." Features like sandbox mode, scheduling, validation and IP warmup APIs |
| **SMTP relay** | Legacy apps, CRMs, mail clients | Supported but "not a recommended option for new customers": more round trips, more failure points |
| **Marketing Campaigns** | Marketers, small teams | A UI for contacts, segments, Single Sends and automations (Chapter 13) |

The onboarding guide assumes a **direct brand**: a company emailing its own customers. For ISVs (platforms that send for their customers) it points to a separate blog architecture. Chapter 5 covers both.

### 1.5 Two mailstreams
| | Transactional | Marketing |
|---|---|---|
| Examples | Password reset, receipt, shipping notice | Newsletter, promotion, event invite |
| Trigger | Something the recipient did | Your campaign calendar |
| Sent by | Automated API calls, always | Marketing Campaigns or the API |
| Consent | Affirmative consent not required (Chapter 18) | Affirmative consent required |
| One-click unsubscribe | Not required | Required for bulk senders (Chapter 15) |

The guide's core architecture advice is to **separate these streams**: different Subusers, subdomains and, at volume, different IPs. A marketing campaign that draws complaints shouldn't delay password resets.

### 1.6 Where email shows up across Twilio
| Product | What it does with email | Chapter |
|---|---|---|
| **SendGrid Email API** | The core: Mail Send, templates, webhooks, suppressions | 8–12 |
| **SendGrid Marketing Campaigns** | Contacts, segments, campaigns, automations | 13 |
| **Twilio Email** (`comms.twilio.com`) | A separate, Twilio-native email API (GA May 5, 2026) | 14 |
| **Verify** | Email OTP, sent through *your* SendGrid account | 14 |
| **Flex** | Email as a contact-center channel; auto-provisions a SendGrid account | 14 |
| **Studio** | No email widget. Use Run Function or HTTP Request | 14 |
| **Segment** | SendGrid destinations and sources; Engage Premier's native email ended Dec 15, 2025 | 14 |

:::console The SendGrid app at a glance
- **Where:** app.sendgrid.com. If you use Twilio unified login, open it from the Twilio Console or log in with your Twilio credentials.
- **Left navigation (per the docs):** **Email API** (Dynamic Templates, Integration Guide), **Marketing**, **Activity** (Email Activity Feed), **Stats** (Overview, Deliverability Insights, Email Insights), **Suppressions**, **Settings**.
- **Settings is where onboarding happens:** Account Details, Sender Authentication, API Keys, Subuser Management, Teammates, IP Addresses, Mail Settings (including Event Webhooks), Tracking, Inbound Parse, Two-Factor Authentication.
- **Reputation** shows as a percentage in the dashboard. On shared plans, Twilio sets daily sending limits from it.
:::

:::quiz
Q: A customer says "SendGrid shows 99% delivered, but our open rate halved last week." What's the most likely explanation?
A: The mail is being accepted (`250`, so `delivered`) but filed in spam. Delivered only means the receiving server accepted it. Check engagement by mailbox provider and Google Postmaster Tools' spam rate.
Q: Which address does SPF check, and which does DMARC protect?
A: SPF checks the Envelope From (Return-Path) domain against the connecting IP. DMARC protects the visible Header From, requiring SPF or DKIM to pass *and* align with it.
Q: Why does the guide recommend the Web API over SMTP for new customers?
A: It's faster (fewer round trips), more secure (scoped API keys), and has features SMTP lacks: sandbox mode, scheduling and cancellation, dynamic templates, the validation and IP warmup APIs.
:::

## Chapter 2: The message lifecycle: requests, events and suppressions

**Why it matters:** every SendGrid number on a dashboard is a count of one of these events. If you know the lifecycle, you can read any stats page, Activity search or webhook payload.

### 2.1 From request to event
```text
  POST /v3/mail/send ──► 202 Accepted (X-Message-Id)
          │
          ▼
     processed ──────────────► dropped        (suppressed, invalid, template error: never attempted)
          │
          ▼
   receiving server answers
     ├─ 250 ─────────────────► delivered ──► open · click · unsubscribe · group_unsubscribe · spamreport
     ├─ 4xx ─────────────────► deferred  ──► retried up to 72 h ──► delivered, or finally blocked
     └─ 5xx ─────────────────► bounce    (type "bounce" = bad address, suppressed)
                               bounce    (type "blocked" = everything else, NOT suppressed)
```

| Event | Meaning |
|---|---|
| `processed` | SendGrid accepted the message and will try to deliver it |
| `dropped` | SendGrid won't try: the address is suppressed, invalid, or the template failed |
| `delivered` | The receiving server accepted it (`250`) |
| `deferred` | Temporary rejection (`4xx`). SendGrid retries |
| `bounce`, `type: bounce` | Permanent rejection because the address is bad: a **hard bounce** |
| `bounce`, `type: blocked` | Rejected for any other reason (reputation, content, policy): a **block** |
| `open`, `click` | Engagement. Needs open and click tracking on |
| `spamreport` | The recipient marked it as spam, reported through a provider feedback loop |
| `unsubscribe`, `group_unsubscribe`, `group_resubscribe` | Opt-outs and opt-ins |

### 2.2 Suppressions: SendGrid's memory
When something permanent happens, SendGrid puts the address on a **suppression list** and drops future sends to it:

| List | Added when | Future sends suppressed? |
|---|---|---|
| **Bounces** | Hard bounce | Yes |
| **Invalid Emails** | Malformed address, or the server says it doesn't exist | Yes |
| **Spam Reports** | Feedback-loop complaint | Yes |
| **Global Unsubscribes** | "Unsubscribe from all" | Yes, all mail |
| **Group Unsubscribes** | Unsubscribe from one group | Yes, for that group only |
| **Blocks** | Block (reputation, content, policy) | **No.** Kept as a record only |

:::nugget Blocks aren't suppressed, so they repeat
A block means the provider refused your mail for a reason other than a bad address. SendGrid logs it on the Blocks list but keeps sending to that address, because the next message might get through. That's why a DMARC failure or a blocklisting shows up as a steady stream of blocks until someone fixes the cause. Bounces fix themselves; blocks don't.
:::

- Each send attempt to a suppressed address **still uses a credit**.
- Since **March 12, 2025**, addresses with an invalid top-level domain are **dropped** ("Invalid Address") rather than bounced.

### 2.3 IDs you'll correlate
- **`X-Message-Id`**: the response header on a `202`. Store it.
- **`sg_message_id`**: on every webhook event. Its prefix (before the first `.`) equals the `X-Message-Id`. One request with many recipients shares an `X-Message-Id`; each recipient gets its own suffix.
- **`sg_event_id`**: unique per event. Use it to deduplicate webhook deliveries.
- None of these is the RFC `Message-ID` header that mail clients show.

### 2.4 How long data lives
| Data | Retention |
|---|---|
| **Email Activity** (UI search) | 3 days on Trial and Essentials, 7 days on Pro and Premier, 30 days with the add-on |
| **Email Logs** (newer, Nov 2025) | 30 days for every customer, no extension |
| **Email Insights** aggregates | Building to 13 months; history starts Aug 20, 2026 |
| **Category stats** | 13 months |
| **Event Webhook** | Whatever you store. It's the only complete record |
| **SEQ scores** | 90 days |

- ⚠️ **CONFLICT:** the onboarding guide says Activity is kept "30 days by default", but the Activity Feed page says 30 days needs the add-on. The pricing page (3 / 7 / 30 with add-on) is the most specific.

:::nugget If you'll ever need it, stream it
Activity and Logs are for spot checks. Anything you'll need for a trend, an audit, a dispute or a customer data warehouse has to come from the **Event Webhook** (Chapter 10), because it's the only source with every event and no retention limit. The Monitor milestone "strongly recommends" it for exactly that reason.
:::

:::quiz
Q: An address hard-bounced on Monday. On Wednesday you send to it again. What happens, and is it free?
A: It's dropped (reason "Bounced Address") without a delivery attempt. It still uses a credit.
Q: Gmail rejects a message with a DMARC failure. Will SendGrid stop sending to that recipient?
A: No. A DMARC rejection is a block (`bounce` with `type: blocked`), and blocks aren't suppressed. Mail keeps failing until authentication is fixed.
Q: How do you join a `202` response to the webhook events it produced?
A: Store the `X-Message-Id` response header. Each event's `sg_message_id` starts with it.
:::

## Chapter 3: Authentication: SPF, DKIM and DMARC

**Why it matters:** since February 2024, Gmail and Yahoo require authentication from everyone and full SPF + DKIM + DMARC from bulk senders. Microsoft has rejected non-compliant bulk mail since May 5, 2025. Unauthenticated mail isn't just less trusted any more; it's refused.

### 3.1 The three protocols
| | What it proves | Where it lives | Checks |
|---|---|---|---|
| **SPF** | The connecting IP is allowed to send for the Return-Path domain | TXT on the Return-Path domain: `v=spf1 … ~all` | Envelope From |
| **DKIM** | The message wasn't altered, and a domain (`d=`) took responsibility for it | TXT at `selector._domainkey.domain` (a public key) | A signature header |
| **DMARC** | SPF or DKIM passed **and aligned** with the visible From; what to do if not | TXT at `_dmarc.domain` | Header From |

### 3.2 SPF details
- One SPF record per name. Two `v=spf1` records is a permanent error, and SPF fails.
- **10 DNS-lookup limit** (RFC 7208). `include`, `a`, `mx`, `ptr`, `exists` and `redirect` each cost a lookup, and includes nest. Over 10 is a `permerror`. Microsoft's FAQ says SPF fails beyond 10.
- Qualifiers: `+` pass, `~` soft fail, `-` fail, `?` neutral. Never end with `+all`.
- SendGrid's docs give a 512-byte limit for the record.
- ⚠️ **CONFLICT:** SendGrid's SPF page says the typical record is `v=spf1 include:sendgrid.net -all` and also says every record "ends with `~all`". The generated records use `~all`. Either is acceptable.

:::nugget You usually don't touch your root SPF for SendGrid
SPF is checked against the **Return-Path**, not the From address. With domain authentication, SendGrid's Return-Path is a subdomain such as `em1234.example.com`, and SendGrid serves SPF for it behind the CNAME. So adding `include:sendgrid.net` to `example.com`'s own record does nothing for SendGrid mail and costs you lookups. Customers hitting the 10-lookup limit can often remove it.
:::

### 3.3 DKIM details
- Key size 1024 or 2048 bits; Google and Yahoo recommend 2048.
- With **automated security**, SendGrid publishes two selectors, `s1` and `s2`, behind CNAMEs, and **rotates keys** between them. Only one is active at a time.
- Unauthenticated SendGrid mail is signed `d=sendgrid.net`, which shows "via sendgrid.net" and never aligns with your From.
- SendGrid canonicalizes `relaxed/simple`.

### 3.4 DMARC details
`v=DMARC1; p=none; rua=mailto:dmarc@example.com`. Only `v` and `p` are required.

| Tag | Values | Notes |
|---|---|---|
| `p` | `none`, `quarantine`, `reject` | none = deliver and report; quarantine = spam folder; reject = refuse |
| `sp` | same | Policy for subdomains |
| `rua` | `mailto:` | Daily aggregate reports. Yahoo "strongly recommends" it |
| `ruf` | `mailto:` | Per-failure forensic reports. Microsoft and many others don't send them |
| `pct` | 0–100 | Share of failing mail the policy applies to |
| `adkim`, `aspf` | `r` (default), `s` | Relaxed or strict alignment |
| `fo` | `0` (default), `1`, `d`, `s` | When to generate forensic reports |

**Alignment** is the core idea. DMARC passes if SPF **or** DKIM passes **and** its domain matches the From domain:
- **Relaxed** (default): the organizational domains match, so `em1234.example.com` aligns with `example.com`.
- **Strict**: exact match. With SendGrid, `aspf=s` breaks SPF alignment (the Return-Path is a subdomain), so DKIM has to carry DMARC on its own. SendGrid advises against `aspf=s`.

**Rollout:** start at `p=none` with `rua`, read the reports, fix every legitimate sender (your CRM, help desk, billing system), then move to `quarantine` (optionally ramping `pct`), then `reject`. Twilio's position: `p=none` meets the bulk-sender rule, but enforcement "has and will remain a best practice."

- ⚠️ **CONFLICT:** the DMARC page's tag table gives `pct` as 0–100, and the same page's `pct` section says 1–100.
- **Free-mail From addresses fail.** Sending as `@gmail.com`, `@yahoo.com` or `@aol.com` through SendGrid fails DMARC because those domains publish enforcing policies. Receivers reject it (`521 5.2.1 … failed DMARC Evaluation`), and SendGrid logs it as a block. Always send from a domain you own.

:::nugget Why authentication now decides delivery
Before 2024, authentication mostly improved placement. Now it's a gate: Gmail requires SPF **or** DKIM from everyone and both plus DMARC from bulk senders, with permanent rejections since November 2025. Microsoft rejects failing bulk mail outright with `550 5.7.515`. When a program suddenly starts bouncing at one provider, check authentication and alignment first.
:::

### 3.5 BIMI, briefly
BIMI shows your logo next to messages in supporting inboxes. It's configured outside SendGrid:
- DMARC at `quarantine` or `reject` with `pct=100`.
- An SVG Tiny PS logo and a TXT record at `default._bimi.example.com`: `v=BIMI1; l=<logo URL>; a=<certificate URL>`.
- A **VMC** (needs a registered trademark; Gmail shows a blue check) or a **CMC** (accepted by Gmail since September 2024; no trademark, no check).
- ⚠️ **CONFLICT:** SendGrid's BIMI support article swaps the `l=` and `a=` tags and lists only Entrust and DigiCert as issuers. Per the BIMI spec, `l=` is the logo. Treat that article as dated.

### 3.6 ARC
ARC preserves authentication through forwarders and mailing lists. Twilio's FAQ: sending *through* SendGrid isn't forwarding, so SendGrid mail doesn't need ARC.

Build the records SendGrid would give you, then check an SPF and DMARC record. Load the broken example to see the most common mistakes:

:::widget email-auth
:::

:::quiz
Q: A customer's DMARC record is `v=DMARC1; p=reject; aspf=s`. Their From is `news@example.com` and SendGrid is authenticated for `example.com`. Does their mail pass DMARC?
A: Yes, through DKIM: it's signed `d=example.com`, which aligns even under strict DKIM alignment. SPF can't align strictly, because SendGrid's Return-Path is `em1234.example.com`. If DKIM ever broke, DMARC would fail and `p=reject` would refuse the mail.
Q: Why is `include:sendgrid.net` in the root SPF record usually unnecessary?
A: SPF checks the Return-Path domain, and with domain authentication that's SendGrid's `em…` subdomain, which SendGrid's CNAME covers. The root record isn't consulted for SendGrid mail.
Q: Name two prerequisites for BIMI.
A: Any two of: DMARC at quarantine or reject with pct=100; an SVG Tiny PS logo; a `default._bimi` TXT record; a VMC or CMC certificate.
:::

## Quiz: Part I review

Five questions on Chapters 1–3.

:::exam
MC: SendGrid returns `202 Accepted`. What has happened?
- [ ] The message reached the inbox
- [ ] The receiving server accepted it
- [x] SendGrid accepted the request and queued it for delivery
- [ ] The recipient opened it
EXPLAIN: 202 only means SendGrid accepted the request. Delivery (250 from the receiving server) and inbox placement come later.
REF: 1

MC: Which list does SendGrid NOT use to suppress future sends?
- [ ] Bounces
- [ ] Spam Reports
- [x] Blocks
- [ ] Global Unsubscribes
EXPLAIN: Blocks are recorded but not suppressed, because the next message might get through. They repeat until the cause is fixed.
REF: 2

FILL: SPF fails with a permerror if evaluating the record needs more than ___ DNS lookups.
ANSWER: 10 | ten
EXPLAIN: RFC 7208's limit. Includes nest, so each include can cost several lookups.
REF: 3

MULTI: Which are true of DMARC alignment? Select all that apply.
- [x] DMARC passes if SPF or DKIM passes and aligns with the Header From
- [x] Relaxed alignment lets em1234.example.com align with example.com
- [ ] DMARC requires both SPF and DKIM to align
- [ ] Alignment compares the Return-Path with the recipient's domain
EXPLAIN: Either aligned pass is enough. Relaxed (the default) compares organizational domains.
REF: 3

MC: A customer sends as marketing@yahoo.com through SendGrid. What happens at Gmail?
- [ ] Delivered, because Yahoo is a trusted domain
- [x] Rejected or quarantined for failing Yahoo's DMARC policy, logged by SendGrid as a block
- [ ] Delivered with "via sendgrid.net"
- [ ] Bounced and suppressed
EXPLAIN: Yahoo publishes an enforcing DMARC policy, so mail claiming to be from yahoo.com that isn't sent by Yahoo fails. Send from a domain you own.
REF: 3
:::

---

# Part II: Plan and set up

## Chapter 4: Plans, signup and account security

**Why it matters:** the plan decides whether you get Subusers, dedicated IPs, SSO and enough Activity history to debug anything. New accounts also go through a compliance review before they can send at volume, and that's often the first surprise in an onboarding.

### 4.1 Email API plans
| | Free Trial | Essentials | Pro | Premier |
|---|---|---|---|---|
| Price (from) | $0 for 60 days | $19.95/mo | $89.95/mo | Custom |
| Volume | 100 emails/day | 50K–100K/mo | 100K–2.5M/mo | High volume |
| IPs | Shared | Shared | **1 dedicated included** | **1 dedicated included** |
| Subusers | – | – | Yes (up to 15) | Yes (up to 15) |
| Teammates | 1 | 1 | 1,000 | 1,000 |
| SSO (SAML) | – | – | Yes | Yes |
| Event Webhooks | 1 | 2 | 5 | 5 |
| Searchable Email Activity | 3 days | 3 days | 7 days | 7 days |
| Email Address Validation | – | – | 2,500 included | 5,000 included |

- Prices are "starting at" list prices as of August 2026. Re-check twilio.com/en-us/products/email-api/pricing before quoting.
- **Marketing Campaigns is a separate plan**: Basic from $15/mo (up to 100K contacts, 300K emails), Advanced from $60/mo (up to 200K contacts, 1M emails). Automation, dedicated IPs, SSO and 1,000 Teammates are **Advanced only**. Email API and Marketing Campaigns upgrade independently.
- **Overages** are billed on the next month's invoice. Since **June 25, 2026**, Essentials and Pro are capped at **10× the plan allotment** per month (2.5× for reseller accounts). That cap is documented only in a support article.
- Every send counts as a credit, including deferred mail, spam-foldered mail and sends to suppressed addresses.

:::nugget The permanent free plan is gone
New accounts since **March 25, 2025** get a one-time **60-day trial** at 100 emails a day (and 100 contacts in Marketing Campaigns). The old free plans were retired from late May 2025 with a 60-day grace period; after that, sending paused and Marketing Campaigns accounts with more than 100 contacts lost them all. Plenty of Twilio pages still say "6,000 free emails a month" or "free forever". They're out of date.
:::

- ⚠️ **CONFLICT:** two changelog posts date the free-plan retirement May 27 and May 28, 2025.
- ⚠️ **CONFLICT:** the onboarding guide, the warmup page, the SEQ page and the Teammates page still refer to a "Free" plan. Read "Free" as "Trial".

### 4.2 Unlocking the account
For accounts created after September 17, 2020, you can't pick a paid plan until you:
1. Confirm the account email address.
2. Enable **two-factor authentication**.
3. Authenticate a sending domain (Chapter 6).
4. Add a payment method.

Then the account enters **compliance vetting for up to 24–72 hours**. The Onboarding and Compliance team may email a questionnaire about what you send and how you collect addresses. Answer it from the account email. Accounts that fail vetting are suspended.

### 4.3 Account review states
| State | Can send? | What happens |
|---|---|---|
| **Warned** | Yes | Respond or risk suspension. Validation API, new Subusers and plan downgrades are blocked |
| **Suspended** | No | New mail is queued up to **72 hours**, then expires. Billing continues |
| **Deactivated** | No | Queued mail deleted, tracking links disabled, dedicated IPs unassigned |
| **Banned** | No | Account closed |
| **Billing Terminated** | No | Failed payment. After 6 months it can't be reactivated |

- **Fastest path back:** reply directly to the review email. The main Support team can't reactivate accounts, and opening a separate ticket "may delay reactivation."
- The **Account Status Change** webhook event (July 29, 2024) tells you when the account or a Subuser is suspended or banned. Opt in per webhook.
- Documented suspension causes: phishing or elevated spam, a linked domain listed on **SURBL** (even your own), purchased lists, leaked API keys and account takeover, non-payment.
- ⚠️ **CONFLICT:** the docs say Warned accounts can still create Subusers; the support article says they can't. The support article is more specific.
- Twilio publishes **no numeric bounce or spam thresholds** that trigger suspension. Don't quote one.

### 4.4 Security
- **2FA is mandatory** for every user (SMS or an authenticator app; 7-digit codes). Unified-login users manage it in the Twilio Console.
- **No username/password API auth.** All API and SMTP calls use an **API key**. Basic auth with a username and password fails (`535 Authentication failed: Basic authentication is not allowed with 2FA enabled`).
- **SSO (SAML 2.0)** on Pro, Premier and Marketing Campaigns Advanced. Supports SP- and IdP-initiated login and just-in-time provisioning. SSO Teammates can be limited to specific Subusers.
- **IP Access Management** restricts the UI, API and SMTP to up to 1,000 allowed IPs. Your current IP isn't added automatically, so you can lock yourself out.
- **Leaked keys:** SendGrid scans GitHub. When it finds a key it emails "Action Required" and may **delete the key automatically**, so later calls return 401.
- TLS 1.0 and 1.1 haven't been accepted for mail send since June 5, 2023.
- **Unified login:** new signups (March 2024) and Teammate invites (May 2024) go through Twilio login. Existing users could link from July 2024, and multi-account access arrived July 15, 2025.

:::console Plan, billing and security settings
- **Plan:** **Settings → Account Details → Your Products → Change Plan** (Email API and Marketing Campaigns separately). Add-ons such as **Extended Email Activity History** are here too.
- **2FA:** **Settings → Two-Factor Authentication**, or the Twilio Console for unified-login users.
- **SSO:** **Settings → SSO Settings** (Pro and up).
- **IP Access Management:** **Settings → IP Access Management**. Add your own IP first.
- **What to look at:** the plan tier against the features the design needs (Subusers, IPs, Activity history, webhooks); whether the account is still in vetting; who holds Admin.
:::

:::quiz
Q: A new customer created their account last week and can't select a paid plan. What's usually missing?
A: One of the unlock steps: confirming the email, enabling 2FA, authenticating a domain, or adding a payment method. After that the account can still sit in compliance vetting for 24–72 hours.
Q: Their account is suspended. Should they open a support ticket?
A: No. Reply directly to the review email from the Onboarding and Compliance team. Support can't reactivate accounts, and a separate ticket can slow things down. Mail sent while suspended is queued for up to 72 hours.
Q: A design needs Subusers, a dedicated IP and SSO. What's the minimum Email API plan?
A: Pro. Essentials has none of the three.
:::

## Chapter 5: Account architecture: Subusers, Teammates, API keys and regions

**Why it matters:** architecture decides whose reputation affects whose mail. Get it right before the first send: Subusers can't be merged, regions can't be changed, and moving a stream later means re-warming IPs.

### 5.1 The recommended shape
The Strategy milestone's recommendation for a direct brand:

```text
                Parent account
     (billing, IPs, rDNS, Teammates, SSO)
          ┌──────────┴──────────┐
  Transactional Subuser    Marketing Subuser
   t.example.com            m.example.com
   IP pool "transactional"  IP pool "marketing"
   own suppressions,        own suppressions,
   templates, stats         templates, stats, SEQ
```

- **Separate mailstreams into Subusers.** Each has its own sending domains, IPs, stats, suppressions, templates, contacts and **reputation**.
- **Separate subdomains**: `t.example.com` and `m.example.com`. Each must be authenticated as its own domain.
- **Estimate volume** for the next 3 months. It decides how many IPs you need (Chapter 7).
- Set up one Subuser even if you only send one stream today. It's easier than restructuring later.

:::nugget Subdomains separate authentication, not all reputation
Separate subdomains give each stream its own authentication, link branding and reporting, and providers do track subdomain reputation. But the guide's own reverse DNS page notes that `billing.example.com` and `marketing.example.com` "share the reputation of `example.com`", and Gmail counts bulk volume across the whole primary domain. Subdomains limit the damage a bad campaign does to receipts; they don't make it disappear. Separate IPs and good marketing practice do the rest.
:::

- ⚠️ **CONFLICT:** the Strategy milestone recommends separate subdomains, but the domain authentication UI says to "type only your root domain" and "omit any subdomains." Both are true: you authenticate each sending subdomain as its own domain entry.

### 5.2 Subusers
- Need **Email API Pro or Premier, or Marketing Campaigns Advanced**. Up to **15** by default; more by support ticket.
- Billing and credits roll up to the parent. You can set **credit limits** per Subuser (recurring or one-off).
- Only the parent buys IPs, sets up reverse DNS and assigns IPs to Subusers.
- **Isolated** per Subuser: contacts, templates, suppressions, stats, reputation, SEQ score, API keys.
- Parent API calls can act for a Subuser with the `on-behalf-of: <subuser username>` header.
- **Impersonation:** admins can switch into a Subuser from the account menu ("View subusers"); a yellow "Subuser" badge shows.
- **ISVs:** one Subuser **per customer**, so one customer's bad list doesn't hurt the others.
- Disabling is reversible; deleting is immediate and permanent.

### 5.3 Teammates
| Level | Access |
|---|---|
| **Admin** | Everything, including billing and other Teammates. Only admins can impersonate Subusers |
| **Restricted** | Presets: Developer, Marketer, Accountant, or Custom (per-feature No / Read / Full) |
| **Read-only** | View only |

- 1 Teammate on Trial and Essentials; 1,000 on Pro and up. Invitations expire after **7 days**.
- **Request Access** approval grants *full* access to that feature. Narrow it afterwards.
- Deleting a Teammate keeps their templates, campaigns and API keys.

### 5.4 API keys
| Type | Can do |
|---|---|
| **Full Access** | Everything except billing and validation |
| **Restricted (Custom) Access** | Only the scopes you pick, for example `mail.send` |
| **Billing Access** | Billing only. A key can hold billing **or** other permissions, never both |
| **Email Address Validation Access** | The validation API (Pro and Premier). Full Access keys can't call it |

- **100 keys** per account. Keys start with `SG.` and are 69 characters long.
- The key is shown **once**. SendGrid can't recover it.
- A key can't have more permission than the person who creates it.
- Creating a key through the API **without a `scopes` list makes a Full Access key**. Always pass scopes.
- **Least privilege:** the sending service gets `mail.send` only. Rotate by creating a new key, deploying it, then deleting the old one.
- ⚠️ **CONFLICT:** the API reference calls scoped keys "Custom Access"; the UI calls them "Restricted Access". Same thing.

```bash title="Create a send-only key (needs an existing key with API Keys permission)"
curl -X POST https://api.sendgrid.com/v3/api_keys \
  -H "Authorization: Bearer $SENDGRID_ADMIN_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "orders-service-prod", "scopes": ["mail.send"]}'
# The response contains "api_key": "SG.xxxx". Store it in your secrets manager now; it's never shown again.
```

### 5.5 Regions: Global and EU
EU data residency stores recipient data, content and events in the EU. It needs **all** of:
1. Email API **Pro or above**.
2. An **EU Subuser** (`"region": "eu"` on create, or **Assign Region → EU User** in the UI). The region is **locked at creation**.
3. An **EU dedicated IP**. Global and shared IPs can't be linked to EU Subusers.
4. A domain authenticated with **Make domain EU-pinned** (authenticate it again per region).
5. Sending through **`https://api.eu.sendgrid.com`** with the EU Subuser's own key.

- EU Subusers **can't use** Marketing Campaigns, Email Activity, Email Address Validation or Geostats. SEQ scores aren't accurate for them.
- Sending through the parent or a global Subuser isn't EU-resident, even on an EU IP.
- Mismatched setup fails with "User is not authorized to send mail based on their regional attribute."
- Existing Subusers can't be migrated; create new ones and new keys.
- Timeline: EU sending beta April 23, 2024; configurable EU sending GA September 13, 2024; **full Data Residency (EU) GA July 15, 2025**.
- ⚠️ **CONFLICT:** the Webhooks API reference pages say webhook data staged for posting "is stored in the US"; the data residency pages say event data stays in the EU. Check with Twilio before promising webhook residency.

:::console Subusers, Teammates and keys
- **Subusers:** **Settings → Subuser Management** (app.sendgrid.com/settings/subusers) → **Create New Subuser**. Set the region here; it can't change later. **Change Sending → IP Addresses** links IPs.
- **Teammates:** **Settings → Teammates → Add Teammate**. **Pending Requests** shows access requests.
- **API keys:** **Settings → API Keys → Create API Key**. Pick **Restricted Access** and only the scopes the service needs.
- **What to look at:** which Subuser each stream sends from; whether any production service uses a Full Access key; who's Admin; whether EU Subusers have EU IPs and EU-pinned domains.
:::

:::quiz
Q: An ISV is onboarding 40 customers. What's the account design, and what limit will they hit first?
A: One Subuser per customer, so reputations stay separate. The default limit is 15 Subusers; they'll need a support ticket to raise it.
Q: A developer created a key through the API with only a name. What permissions does it have?
A: Full Access. Leaving out `scopes` creates a Full Access key. Recreate it with `scopes: ["mail.send"]`.
Q: A customer sends from an EU Subuser with an EU IP, but through `api.sendgrid.com`. Is their data EU-resident?
A: No. They must also send through `api.eu.sendgrid.com` with the EU Subuser's key. Otherwise the send fails with the regional-attribute error or isn't resident.
:::

## Chapter 6: Domain authentication, link branding and reverse DNS

**Why it matters:** SendGrid **requires** domain authentication, and so do the mailbox providers' sender rules. It's also the step that most often stalls an onboarding, because the person with DNS access isn't in the room.

### 6.1 The three pieces
| | What it does | Records | Needed |
|---|---|---|---|
| **Domain authentication** | SPF and DKIM for your domain; removes "via sendgrid.net" | 3 CNAMEs (automated security) | **Required** |
| **Link branding** | Rewrites tracked links and the open pixel onto your domain instead of `sendgrid.net` | 2 CNAMEs (+1 CNAME and 1 TXT for auto SSL) | Recommended |
| **Reverse DNS** | Maps a dedicated IP to a hostname on your domain (PTR) | 1 A record per IP | Required with dedicated IPs |

### 6.2 Domain authentication
- Enter the **domain you send from**: `example.com` for `orders@example.com`. Subdomains don't inherit authentication, so `t.example.com` is a separate entry.
- **Automated security** (on by default) gives you three CNAMEs:

| Type | Host | Points to | Purpose |
|---|---|---|---|
| CNAME | `em1234.example.com` | `u1234567.wl123.sendgrid.net` | Return path: SPF and bounces |
| CNAME | `s1._domainkey.example.com` | `s1.domainkey.u1234567.wl123.sendgrid.net` | DKIM |
| CNAME | `s2._domainkey.example.com` | `s2.domainkey.u1234567.wl123.sendgrid.net` | DKIM |

  The wizard also suggests a DMARC TXT (`v=DMARC1; p=none;`) at `_dmarc`. That one is yours; SendGrid doesn't manage it.
- **Automated security off** gives you an MX and SPF TXT on the return-path host plus a DKIM TXT, which you maintain yourself (including every new IP). Turn it off only if your DNS host doesn't accept underscores in CNAMEs.
- **Advanced settings:**
  - **Custom return path:** choose the label instead of a random 4-character one. It overwrites any existing CNAME with that name.
  - **Custom DKIM selector:** 3 letters or numbers. Use it to authenticate the same domain twice, or when another service already uses `s1`/`s2`.
  - **Assign to a subuser:** required when using Subusers.
  - **Make domain EU-pinned:** for EU Subusers.
- Verification can take **up to 48 hours**. If only half the records verify, check for typos or wait.
- Limits: 3,000 authenticated domains and 3,000 link brandings per user, and per Subuser.
- **Domain Connect** (one-click setup) works only with **GoDaddy**, automated security on, and no link branding.
- "Send to a Coworker" was removed from the wizard on **August 3, 2026**. Copy the records and send them yourself.
- ⚠️ **CONFLICT:** the domain authentication page's bullets describe the two DKIM CNAMEs as "link branding" records and say SendGrid maintains DMARC. Its own table shows `s1`/`s2` as DKIM, and DMARC is a static TXT you add. Use the table.

:::nugget The doubled-domain typo
GoDaddy, Route 53 and Namecheap append your domain to whatever you type in the host field. Paste `em1234.example.com` and you get `em1234.example.com.example.com`, which never verifies. Enter only `em1234`. It's the most common reason a domain sits "unverified" for days.
:::

### 6.3 Link branding
- The branded domain must match the **From** domain. Filters judge links by their root domain's reputation, so `url1234.example.com` borrows your reputation instead of sharing `sendgrid.net`'s.
- It also brands the **List-Unsubscribe** URL (Chapter 11).
- **SSL:** since **August 27, 2026**, new branded links can **auto-provision a certificate** (`auto_ssl`, set at creation only), ahead of Gmail warning about non-HTTPS links. Existing branded links have to be set up again to get it.
- **Cloudflare:** set CNAME flattening to "Flatten CNAME at root." A CDN in front of SSL click tracking must allow **POST** requests, or one-click unsubscribes fail silently.

### 6.4 Reverse DNS
- Needs a dedicated IP. **Get Started** only appears once you have one.
- SendGrid gives you an **A record**, for example `o1.ptr1234.example.com → 203.0.113.7`, then publishes the matching PTR. Receivers check the circle: IP → PTR hostname → A record → same IP. Gmail requires this from every sender.
- One reverse DNS entry per IP; the subdomain must be unique and contain no underscores. If you send from several domains, set it up for at least one IP per domain.
- Only the parent account can do it.
- An IP needs reverse DNS before it can join an **IP pool**.

### 6.5 Single Sender Verification
- Verifies one From address by email link. It's the quickest way to send a test.
- It **doesn't** give you SPF or DKIM for your domain. Twilio warns that bulk mail sent this way will be rejected under the Gmail and Yahoo rules. Use it for testing only.
- A sender whose domain matches an authenticated domain is verified automatically.

:::console Sender Authentication
- **Where:** **Settings → Sender Authentication** (app.sendgrid.com/settings/sender_auth).
- **Domain Authentication → Get Started:** pick the DNS host, enter the From domain, open **Advanced Settings** (return path, DKIM selector, Subuser, EU pin), then **Install DNS Records** and **Verify**.
- **Link Branding → Brand Your Links:** same flow. Tick **Auto provision SSL Certificate**.
- **Reverse DNS → Get Started:** choose the IP, enter the domain, add the A record, Verify.
- **Single Sender Verification → Verify a Single Sender:** for tests.
- **What to look at:** every sending domain and subdomain shows **Verified**; each is assigned to the right Subuser; link branding matches the From domain; every dedicated IP has reverse DNS.
:::

:::quiz
Q: A customer authenticated `example.com` but sends receipts from `receipts@t.example.com`. Is `t.example.com` authenticated?
A: No. Subdomains don't inherit authentication. Authenticate `t.example.com` as its own domain and assign it to the transactional Subuser.
Q: Their DNS host is GoDaddy and the domain hasn't verified in three days. What do you check first?
A: Whether they entered the full hostname (`em1234.example.com`) and GoDaddy appended the domain again. Enter only the host part, `em1234`.
Q: Why does link branding matter for deliverability?
A: Filters judge links by their domain's reputation. Without it, tracked links and the open pixel use `sendgrid.net`, a domain shared with every unbranded sender. Branding puts them on your own domain, matching the From.
:::

## Chapter 7: Shared vs dedicated IPs, IP pools and warmup

**Why it matters:** a dedicated IP gives you control of your reputation and the responsibility for building it. A cold IP blasted at full volume gets throttled and blocked, and that damage takes weeks to repair.

### 7.1 Shared or dedicated?
| | Shared IPs (Trial, Essentials) | Dedicated IPs (Pro, Premier, MC Advanced) |
|---|---|---|
| Reputation | Shared with other senders. SendGrid groups you with similar senders and moves you between pools as your behavior changes | Yours alone |
| Warmup | Not needed | Required, and again after **30 days** idle |
| Limits | Daily limits set from your Reputation score | Your plan and your reputation |
| Good for | Low or irregular volume | Steady volume you can keep warm |

**How many IPs** (SendGrid's guidance):
- At **250,000 messages a month**, at least **2 IPs**: one for marketing, one for transactional.
- About **1 IP per 3–4 million messages a day**.
- The warmup PDF's allocation table: 1–2 IPs up to 3M/day, 2–3 at 5–8M, 3–4 at 10–12M, up to 10–12 at 35M.
- Don't use more IPs than your volume needs. Spreading mail thin across many IPs looks like **snowshoeing**, a spammer technique the Email Policy prohibits.
- ⚠️ **CONFLICT:** the PDF table, the "1 per 3–4M" guidance and a support article ("250k–500k a day through one IP can cause deferrals") don't fully agree. Treat them as ranges that depend on the provider mix and engagement.

:::nugget A dedicated IP doesn't fix a bad list
Moving to a dedicated IP isolates you from other senders. It doesn't change how Gmail sees your domain, and low volume on a cold IP can perform *worse* than a good shared pool. If a customer's problem is engagement or list quality, a new IP just gives them a new place to lose reputation.
:::

### 7.2 Buying and assigning IPs
- Pro, Premier and Marketing Campaigns Advanced include one dedicated IP. The Console allows **one IP purchase a month**; ask Support for more. Buying needs Billing or Admin permission.
- **Settings → IP Addresses → Add an IP Address** asks:
  - the region (EU IPs can only go to EU Subusers)
  - **Use automated IP warmup**
  - whether the parent and/or Subusers may send on it.
- ⚠️ **CONFLICT:** the Subusers page says the included IP comes with "Pro 100k or higher"; the dedicated IP page says it comes with Pro.

### 7.3 IP pools
- Group dedicated IPs by stream, for example `transactional` and `marketing`, then send with `"ip_pool_name": "transactional"`.
- Each IP must have **reverse DNS** and be active. Up to **100 pools** per user; names up to 64 characters.
- Mail sent **without** a pool name can go out on any of your IPs, pooled ones included. One unpooled marketing send can land on the transactional IPs.

### 7.4 Warming up
**Rules from the docs:**
- Warm every new dedicated IP. Re-warm after more than **30 days** with no sends.
- "The slower you can warm up the better." Start with your **most engaged** recipients.
- If blocks or deferrals rise, **hold the previous day's volume** for a few days. Don't stop.
- Transactional mail can't follow a strict schedule, because you can't control when it triggers. Move it over gradually from the old provider.

**Manual: the Generic IP Warmup Schedule** (based on 1M/day):

| Day | Daily | Day | Daily | Day | Daily |
|---|---|---|---|---|---|
| 1 | 50 | 8 | 16,000 | 15 | 200,000 |
| 2 | 100 | 9 | 25,000 | 16 | 275,000 |
| 3 | 500 | 10 | 35,000 | 17 | 375,000 |
| 4 | 1,000 | 11 | 50,000 | 18 | 500,000 |
| 5 | 2,000 | 12 | 75,000 | 19 | 650,000 |
| 6 | 4,000 | 13 | 100,000 | 20 | 825,000 |
| 7 | 8,000 | 14 | 150,000 | 21 | 1,000,000 |

**Automated IP warmup:**
- SendGrid caps the warming IP's volume **per hour**, from 20/hour on day 0 to 19.6M/hour on day 41, about ×1.4 a day. After day 41 the IP leaves warmup.
- Mail over the cap goes to your **other warm IPs**. **Since June 23, 2025, it no longer overflows to shared IPs.** With nowhere to go, it's retried (about every 15 minutes) and expires after **72 hours**.
- So: **have at least one already-warm IP** before you turn it on. "Deferred (no IPs are available for this account)" is the symptom of getting this wrong, often on Subusers.
- Also available through the IP Warmup API (`/v3/ips/warmup`).
- ⚠️ **CONFLICT:** Twilio Email's warmup page and an older Twilio blog still say overflow goes to shared pools. That's Twilio Email's behavior, and SendGrid's before June 2025.
- ⚠️ **CONFLICT:** don't quote one "warmup length." The manual schedule reaches 1M/day on day 21; automated warmup runs 41 days on hourly caps. They're different models.

Plan a warmup. Try 400K a day on one IP, then two IPs, then switch to automated with a 6-hour sending window:

:::widget email-warmup
:::

:::console IPs, pools and warmup
- **IPs:** **Settings → IP Addresses** (app.sendgrid.com/settings/ip_addresses). The action menu → **Edit** sets automated warmup and which Subusers may use the IP.
- **Pools:** **Settings → IP Addresses → IP Pools → Create an IP Pool**.
- **What to look at:** each IP's warmup status and reverse DNS; which pools exist and whether every send names one; whether a warming IP has a warm IP beside it to overflow to; IPs that haven't sent in 30 days.
:::

:::quiz
Q: A customer turns on automated warmup on their only IP and sees mail sitting in "Deferred". Why?
A: Automated warmup caps the IP per hour and overflows the rest to other warm IPs on the account. Since June 23, 2025 it doesn't overflow to shared IPs, so with no other IP the excess is retried and expires after 72 hours. They need a warm IP alongside, or a manual schedule.
Q: Why might the transactional IP pool's reputation drop after a marketing send?
A: If the marketing send didn't specify `ip_pool_name`, it could go out over any of the account's IPs, including the transactional pool.
Q: A customer sends 20K emails a month and wants a dedicated IP "for better deliverability." What do you tell them?
A: At that volume a dedicated IP will struggle to stay warm and can perform worse than a good shared pool. Fix authentication, list quality and engagement first; consider dedicated IPs as volume grows (SendGrid suggests 2 at 250K a month).
:::

## Quiz: Part II review

Five questions on Chapters 4–7.

:::exam
MC: What do new SendGrid accounts get instead of the old free plan?
- [ ] Free forever at 100 emails a day
- [x] A one-time 60-day trial at 100 emails a day
- [ ] 6,000 free emails a month
- [ ] A 30-day trial with unlimited sending
EXPLAIN: Since March 25, 2025. The old free plans were retired in late May 2025. Twilio Email (a different product) has a 30-day trial.
REF: 4

MULTI: Which are true of Subusers? Select all that apply.
- [x] Each has its own suppressions, templates and reputation
- [x] They need Email API Pro, Premier or MC Advanced
- [ ] They can buy their own dedicated IPs
- [x] Billing rolls up to the parent
EXPLAIN: Only the parent buys IPs, sets up reverse DNS and assigns IPs. Default limit is 15.
REF: 5

MC: A Restricted key for the order service should have which scope?
- [x] `mail.send`
- [ ] Full Access, so it never breaks
- [ ] `user.webhooks.event.*`
- [ ] Billing Access
EXPLAIN: Least privilege. A sending service only needs Mail Send.
REF: 5

MC: Which DNS records does domain authentication create with automated security on?
- [ ] One TXT record with SendGrid's SPF include
- [x] Three CNAMEs: a return-path host and two DKIM selectors
- [ ] An MX record for the root domain
- [ ] An A record for the sending IP
EXPLAIN: em1234 (return path), s1._domainkey and s2._domainkey. The suggested DMARC TXT is separate and yours.
REF: 6

FILL: Re-warm a dedicated IP if it hasn't sent for more than ___ days.
ANSWER: 30 | thirty
EXPLAIN: An idle IP goes cold. Automated warmup runs 41 days; the manual schedule reaches 1M/day in 21.
REF: 7
:::

---

# Part III: Build

## Chapter 8: Sending with the v3 Mail Send API (and SMTP)

**Why it matters:** `POST /v3/mail/send` is where every other feature is switched on: templates, tracking, unsubscribe groups, IP pools, scheduling, metadata. Most "SendGrid isn't doing X" questions are a field missing from this request.

### 8.1 The request
```bash title="A complete send (curl)"
curl -i -X POST https://api.sendgrid.com/v3/mail/send \
  -H "Authorization: Bearer $SENDGRID_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "personalizations": [{
      "to": [{"email": "ada@example.com", "name": "Ada"}],
      "custom_args": {"order_id": "A-1001"}
    }],
    "from": {"email": "orders@t.example.com", "name": "Example Orders"},
    "reply_to": {"email": "support@example.com"},
    "subject": "Your order shipped",
    "content": [
      {"type": "text/plain", "value": "Your order shipped."},
      {"type": "text/html",  "value": "<p>Your order <strong>shipped</strong>.</p>"}
    ],
    "categories": ["transactional", "shipping"],
    "asm": {"group_id": 12345},
    "ip_pool_name": "transactional"
  }'
# -i shows the response headers: HTTP/1.1 202 Accepted and X-Message-Id
```

| Field | What it does |
|---|---|
| `personalizations[]` | **Required.** Each one is an envelope: `to`, `cc`, `bcc`, and optional per-envelope `subject`, `dynamic_template_data`, `custom_args`, `send_at` |
| `from` | **Required.** A verified sender or an address on an authenticated domain. No Unicode |
| `reply_to` or `reply_to_list` | One or the other, never both |
| `subject`, `content[]` | Not needed with a template. If you send several content types, `text/plain` comes first |
| `template_id` | `d-…` for a dynamic template (Chapter 9) |
| `categories` | Up to 10 broad labels for stats |
| `custom_args` | Your own key-values, echoed on every webhook event |
| `asm.group_id` | The unsubscribe group (Chapter 11) |
| `ip_pool_name` | Which IP pool to send from |
| `send_at`, `batch_id` | Scheduling and cancellation (Chapter 12) |
| `mail_settings` | `sandbox_mode`, bypass filters, footer |
| `tracking_settings` | Click, open, subscription tracking, Google Analytics |
| `attachments[]` | Base64 `content` and `filename`; `disposition: inline` with `content_id` for embedded images |

**How personalizations work:** everyone in one personalization's `to`/`cc`/`bcc` sees the others. For one private email per recipient, use one personalization per recipient (`sendMultiple` in Node, `is_multiple=True` in Python).

### 8.2 Limits
| Limit | Value |
|---|---|
| Recipients per request | **1,000** across all `to`, `cc` and `bcc` in all personalizations |
| Total message size | Under **30 MB** including attachments (base64 adds up to ~30%). Keep attachments ≤10 MB |
| Categories | 10 per message, 255 characters each |
| `custom_args` | Under 10,000 bytes total |
| `send_at` | At most **72 hours** ahead |
| Request rate | Up to 10,000 requests per second |

- ⚠️ **CONFLICT:** the API Getting Started page says 20 MB; the Mail Send overview and attachments page say 30 MB. The schema itself allows 1,000 personalizations each with 1,000 cc/bcc, but the overview caps the *total* at 1,000 recipients. Use 30 MB and 1,000 total.
- Rate limits show in `X-RateLimit-Limit`, `-Remaining` and `-Reset` headers; over the limit you get `429`. Back off and retry.

:::nugget Categories and custom_args are not private
SendGrid stores categories and custom args as "Not PII": they can't be redacted, Twilio staff may see them, and they may be kept after you leave. Never put an email address, a name or an account number in them. Use an opaque ID (`order_id: A-1001`) and look the rest up in your own database. One of SendGrid's own doc examples gets this wrong.
:::

### 8.3 Responses
| Code | Meaning | What to do |
|---|---|---|
| **202** | Accepted. `X-Message-Id` header | Store the ID |
| 200 | Sandbox mode: validated, nothing sent | – |
| 400 | Invalid request. The body lists every problem found | Fix the request; don't retry |
| 401 | Missing or bad key | Check the key |
| 403 | Forbidden: key lacks `mail.send`, unverified sender, wrong region | Check scopes, sender, endpoint |
| 413 | Over 30 MB | Shrink attachments |
| 429 | Rate limited | Back off and retry |
| 5xx | Server error | Retry with backoff |

### 8.4 SDKs
```js title="Node (@sendgrid/mail)"
const sgMail = require("@sendgrid/mail");
sgMail.setApiKey(process.env.SENDGRID_API_KEY);

const [res] = await sgMail.send({
  to: "ada@example.com",
  from: { email: "orders@t.example.com", name: "Example Orders" },
  subject: "Your order shipped",
  text: "Your order shipped.",
  html: "<p>Your order <strong>shipped</strong>.</p>",
  categories: ["transactional"],
  customArgs: { order_id: "A-1001" },
  asm: { groupId: 12345 },
  ipPoolName: "transactional",
});
console.log(res.statusCode, res.headers["x-message-id"]);   // 202 and the ID to store
```

```python title="Python (sendgrid)"
import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Asm, Category, CustomArg

msg = Mail(from_email=("orders@t.example.com", "Example Orders"), to_emails="ada@example.com",
           subject="Your order shipped", plain_text_content="Your order shipped.",
           html_content="<p>Your order <strong>shipped</strong>.</p>")
msg.category = Category("transactional")
msg.custom_arg = CustomArg("order_id", "A-1001")
msg.asm = Asm(12345)

resp = SendGridAPIClient(os.environ["SENDGRID_API_KEY"]).send(msg)
print(resp.status_code, resp.headers.get("X-Message-Id"))
```

- Official SDKs: C#, Go, Java, Node.js, PHP, Python, Ruby.
- **EU Subusers** send to `https://api.eu.sendgrid.com/v3/mail/send` with the EU Subuser's key. The SDKs have a data-residency setting; check the SDK README for the current method name.
- Use the hostname, never SendGrid IP addresses: they "occasionally change without notice."
- SendGrid's reference code samples contain errors (wrong placeholders, missing imports). Don't paste them unread.

### 8.5 SMTP relay
| Setting | Value |
|---|---|
| Host | `smtp.sendgrid.net` |
| Ports | 587 (recommended, STARTTLS), 25, 2525 (when ISPs block 25/587); 465 for SSL |
| Username | The literal string `apikey` |
| Password | An API key with Mail Send permission |
| Per connection | Up to 5,000 messages; up to 10,000 concurrent connections per server |

- The **`X-SMTPAPI`** header adds SendGrid features over SMTP: `category`, `unique_args` (the SMTP name for custom args), `asm_group_id`, `send_at`, `ip_pool`, `filters`. One header per message; fold lines to ≤1,000 characters; up to 10,000 addresses in its `to`.
- **SMTP can't use dynamic (`d-`) templates.** Only legacy templates work over SMTP.
- ⚠️ **CONFLICT:** the SMTP getting-started page mentions only port 587; the integration page lists all four.

:::console Sending setup
- **Integration guide:** **Email API → Integration Guide** walks through a first send in your language.
- **Keys:** **Settings → API Keys**.
- **Tracking defaults:** **Settings → Tracking** (open, click, subscription, Google Analytics). Request-level `tracking_settings` override them.
- **What to look at:** whether each service sends with its own Restricted key; whether `ip_pool_name` and `asm` are set on every send; tracking settings per Subuser.
:::

:::quiz
Q: A developer puts 1,500 addresses in one personalization's `bcc`. What happens?
A: It's rejected: a request can have at most 1,000 recipients in total across all `to`, `cc` and `bcc`. Split it into requests of 1,000 or fewer, ideally one personalization per recipient.
Q: Where should a customer's account number go if they want it on webhook events?
A: Nowhere in SendGrid. Custom args and categories are stored as non-PII and can't be redacted. Send an opaque ID and map it back in their own system.
Q: Can a legacy app on SMTP use the new dynamic templates?
A: No. X-SMTPAPI supports only legacy templates. Dynamic templates need v3 Mail Send.
:::

## Chapter 9: Dynamic templates and Handlebars

**Why it matters:** templates move design out of code. Marketers edit the template, developers send data. They're also how Verify and Segment send email through SendGrid.

### 9.1 How they work
- A **dynamic template** has an ID like `d-0123456789abcdef0123456789abcdef` and one or more **versions**. Exactly one version is **active**, and Mail Send always uses it.
- Each version has its own subject, preheader, HTML and plain text, built in the **Design editor** (drag and drop) or the **Code editor**.
- Send it with `template_id` plus `dynamic_template_data` in each personalization. If the template has a subject, it overrides the request's.
- Templates belong to one account or Subuser. A parent's templates aren't visible to its Subusers.
- Limit: **300 versions** per user across all templates (it can be raised by ticket).
- ⚠️ **CONFLICT:** the dynamic templates page says IDs are "`d-` followed by 62 hexadecimal characters". Real IDs are `d-` plus 32. Don't validate on length.

### 9.2 Handlebars in SendGrid
SendGrid supports "most but not all" of Handlebars:

| Helper | Example |
|---|---|
| Variable | `{{first_name}}`, `{{order.id}}` (empty if missing) |
| Unescaped HTML | `{{{html_block}}}` |
| Default value | `{{insert first_name "default=there"}}` |
| Conditionals | `{{#if vip}}…{{else if trial}}…{{else}}…{{/if}}`, `{{#unless}}` |
| Comparisons | `{{#equals tier "gold"}}`, `notEquals`, `greaterThan`, `lessThan`, `and`, `or` |
| Loops | `{{#each items}}{{this.name}}{{/each}}`; `{{@root.support_phone}}` inside a loop |
| Length | `{{length items}}`, for example `{{#greaterThan (length items) 0}}` |
| Dates | `{{formatDate shipped_at "MMMM DD, YYYY"}}` |

- `equals` **coerces types**: `3` equals `"3"`.
- `""` and `0` are false. Non-empty strings and non-zero numbers are true.
- Helpers not on SendGrid's list (for example `with`) aren't documented. Don't promise them.

```html title="Template body"
<p>Hi {{insert first_name "default=there"}},</p>
{{#if order.items}}
<ul>{{#each order.items}}<li>{{this.qty}} × {{this.name}}</li>{{/each}}</ul>
{{/if}}
<p>Shipped {{formatDate order.shipped_at "MMMM DD, YYYY"}}.</p>
<p><a href="{{{unsubscribe}}}">Unsubscribe</a></p>
```

```json title="The matching dynamic_template_data"
{"first_name": "Ada",
 "order": {"shipped_at": "2026-12-11T15:00:00Z",
           "items": [{"qty": 2, "name": "Mug"}, {"qty": 1, "name": "Kettle"}]}}
```

:::nugget Preview can lie
The editor's **Test Data** pane previews the template with sample JSON. SendGrid's docs warn it mis-renders some type-coerced comparisons. Always confirm with a real send to a seed inbox before you activate a version.
:::

### 9.3 Legacy templates
- Older templates use `-name-` or `%name%` **substitutions** and live on the Legacy tab. They're the only templates usable over SMTP and v2.
- Don't mix `substitutions` with a `d-` template in one request.
- No end-of-life date for legacy templates has been announced.

:::console Dynamic templates
- **Where:** **Email API → Dynamic Templates → Create a Dynamic Template**, then **Add Version** and pick the Design or Code editor.
- **Test Data** (in the editor) previews with sample JSON. **Make Active** switches the live version.
- **What to look at:** which version is active; whether the template has an unsubscribe link when it's marketing; whether a parent template the customer expects is actually in the Subuser that sends.
:::

:::quiz
Q: A template renders "Hi ," for some recipients. How do you fix it without changing the sending code?
A: Use a default: `{{insert first_name "default=there"}}`, or wrap it in `{{#if first_name}}`.
Q: A developer edits a template, but customers still get the old design. What's the likely cause?
A: They edited a version that isn't active. Mail Send always uses the active version; click Make Active.
:::

## Chapter 10: The Event Webhook

**Why it matters:** it's the only complete, permanent record of what happened to every message. The Monitor milestone "strongly recommends" it, and it's how every serious customer feeds their warehouse, CRM or Segment.

### 10.1 What arrives
SendGrid POSTs a **JSON array** of events to your URL. Fields on most events:

| Field | Notes |
|---|---|
| `event` | `processed`, `dropped`, `delivered`, `deferred`, `bounce`, `open`, `click`, `spamreport`, `unsubscribe`, `group_unsubscribe`, `group_resubscribe` |
| `email`, `timestamp` | Recipient; Unix seconds |
| `sg_event_id` | Unique per event. **Deduplicate on it** |
| `sg_message_id` | Starts with the send's `X-Message-Id`. Missing on some asynchronous bounces |
| `category`, your `custom_args` | Echoed back. Custom args are merged into the top level of the event |
| `type`, `bounce_classification`, `reason`, `status` | On bounces: `type` is `bounce` or `blocked` |
| `attempt`, `response` | On deferrals |
| `sg_machine_open` | On opens: `true` when Apple Mail Privacy Protection fetched the pixel |
| `url` | On clicks |
| `asm_group_id` | When the send used an unsubscribe group |

- Opt in to **`account_status_change`** to get compliance events: `compliance_suspend`, `compliance_deactivate`, `compliance_ban`, `reactivate`.
- ⚠️ **CONFLICT:** the reference's event list says `spam report`; payloads say `spamreport`. Match on `spamreport`.
- ⚠️ **CONFLICT:** `sg_event_id` is "up to 100 characters" in one place and "can exceed 100" in another. Size your database column generously.

### 10.2 Delivery mechanics
- **Batching:** posts within about **30 seconds**, or when a batch reaches **768 KB**. Batches are per server, so a big sender can see hundreds of posts a second.
- **Retries:** any non-2xx response is retried at increasing intervals for **24 hours** after the event (a rolling window per event).
- **Duplicates happen**, and order isn't guaranteed. Dedupe on `sg_event_id` and sort on `timestamp`.
- **HTTPS only:** required for new webhooks since October 14, 2025 and for all webhooks since **February 11, 2026**. TLS 1.2. Redirects aren't followed.
- Don't IP-allowlist SendGrid. Its IPs change.
- **Multiple webhooks** (since May 2023): 1 on Trial, 2 on Essentials, 5 on Pro and Premier. Each has its own URL, events and security. The API's `max_allowed` field tells you your limit. On a downgrade, the newest webhooks are disabled and aren't re-enabled on upgrade.

:::nugget Return 200 fast, process later
A webhook receiver that does real work before responding will time out under load, and SendGrid will retry, sending you the same events again. Verify the request, put the raw batch on a queue, return `2xx`, and do the work from the queue. Make processing idempotent on `sg_event_id`, because retries and duplicates are normal.
:::

### 10.3 Securing it
Two independent methods. You can use both.
- **Signed Event Webhook (ECDSA):** SendGrid signs each POST. Headers: `X-Twilio-Email-Event-Webhook-Signature` and `X-Twilio-Email-Event-Webhook-Timestamp`. Verify the signature over the **timestamp + the raw body bytes** with the webhook's public key.
  - Use the **raw** body. Parsing and re-serializing the JSON breaks verification.
  - The key pair is created when you **save**, so "Test Your Integration" before saving doesn't test signing.
- **OAuth 2.0 client credentials:** give SendGrid a client ID, secret and token URL; it sends `Authorization: Bearer <token>`, which you validate. Return `401` with `invalid_token` and it fetches a new token and retries.
- ⚠️ **CONFLICT:** the Build milestone lists the signed webhook as *Optional*; the Monitor milestone lists webhook security as *Recommended*. Treat it as required for production.

```js title="Node: verify, enqueue, return 204"
const express = require("express");
const { EventWebhook, EventWebhookHeader } = require("@sendgrid/eventwebhook");

const app = express();
const ew = new EventWebhook();
const key = ew.convertPublicKeyToECDSA(process.env.SG_WEBHOOK_PUBLIC_KEY);

app.post("/sendgrid/events", express.raw({ type: "application/json" }), (req, res) => {
  const sig = req.get(EventWebhookHeader.SIGNATURE());
  const ts = req.get(EventWebhookHeader.TIMESTAMP());
  if (!ew.verifySignature(key, req.body, sig, ts)) return res.sendStatus(403);
  queue.push(...JSON.parse(req.body));   // dedupe on sg_event_id downstream
  res.sendStatus(204);
});
```

### 10.4 Machine opens
- Apple Mail Privacy Protection (iOS 15 and later, macOS Monterey and later) pre-fetches images, including the open pixel, whether or not the person reads the email.
- SendGrid flags those opens with **`sg_machine_open: true`**. Even a real human open by an MPP user returns `true`, by design.
- For engagement, use opens where `sg_machine_open` is `false`, plus clicks. SEQ already excludes machine opens.

:::console Event Webhooks
- **Where:** **Settings → Mail Settings → Webhook Settings → Event Webhooks → Create new webhook**.
- Set the **Post URL** (HTTPS), tick the **Actions to be posted**, turn on **Signature Verification** and/or **OAuth**, save, then reopen it to copy the public key.
- **Test Your Integration** posts sample events. For a quick look, point a webhook at a request bin such as webhook.site with sample data only.
- **What to look at:** how many webhooks are configured against the plan limit; that each URL is HTTPS and signed; which events each one receives; whether Account Status Change is ticked.
:::

:::quiz
Q: The webhook endpoint was down for 6 hours. Are those events lost?
A: No. SendGrid retries non-2xx deliveries for 24 hours after each event, so they'll arrive once the endpoint is back. Expect duplicates and dedupe on `sg_event_id`.
Q: Signature verification fails on every request, though the key is right. What's the usual bug?
A: The code verifies a parsed and re-serialized body. The signature covers the timestamp plus the raw body bytes; capture the raw body before any JSON middleware.
Q: How do you compute a human open rate today?
A: Count opens where `sg_machine_open` is `false` (Apple MPP opens are `true`), and weight clicks, which machines don't generate.
:::

## Chapter 11: Suppressions, unsubscribe groups and one-click unsubscribe

**Why it matters:** honoring opt-outs is the law, a mailbox provider requirement and the cheapest reputation protection there is. It's also the area where "SendGrid lost my password reset" turns out to be a global unsubscribe.

### 11.1 Two mechanisms
| | **Subscription Tracking** | **Unsubscribe groups (ASM)** |
|---|---|---|
| What it does | Adds an unsubscribe footer link and `List-Unsubscribe` headers. A click = **global** unsubscribe | Recipients opt out of one **group** (for example "Promotions") and keep the rest |
| Effect | Blocks **all** mail to that address, password resets included | Blocks only mail sent with that `asm.group_id` |
| Set up | **Settings → Tracking → Subscription Tracking**, or `tracking_settings.subscription_tracking` | Create groups, then send with `asm.group_id` |
| Recommended for | Simple programs | Almost everyone. SendGrid calls ASM "preferred and more granular" |

**Groups:**
- Up to **200** unsubscribe groups. Name ≤30 and description ≤100 characters; recipients see both.
- One group per send: `"asm": {"group_id": 12345, "groups_to_display": [12345, 12346]}`. `groups_to_display` takes up to **25** groups for the preferences page.
- Wait about a minute after creating a group before sending with it.
- Links: `<%asm_group_unsubscribe_raw_url%>`, `<%asm_preferences_raw_url%>`, `<%asm_global_unsubscribe_raw_url%>`, or `{{{unsubscribe}}}` and `{{{unsubscribe_preferences}}}` in the editors. Group tags only render when the request includes an `asm` group.
- Deleting a group deletes its suppressions, so mail resumes to everyone who'd opted out of it.

:::nugget Put transactional mail in a group too
If promotions use Subscription Tracking, one "unsubscribe" click globally suppresses the address, and the next password reset is dropped. Give every stream its own group (Receipts, Account alerts, Promotions, Newsletter) and send each with its `asm.group_id`. People can leave the newsletter and still get their receipts.
:::

### 11.2 One-click unsubscribe (RFC 8058)
Gmail and Yahoo require it for bulk marketing mail (Chapter 15). Two headers:

```text
List-Unsubscribe: <https://url1234.example.com/asm/unsubscribe/?user_id=…>, <mailto:unsubscribe@em1234.example.com?subject=…>
List-Unsubscribe-Post: List-Unsubscribe=One-Click
```

- **Subscription Tracking** adds both headers automatically on API and SMTP mail. **Marketing Campaigns** adds them whenever it uses global or group unsubscribes.
- With **unsubscribe groups** on API mail, make sure both headers are present (send with `asm` and check a received message).
- Without either, API and SMTP senders must add the headers themselves.
- Unsubscribes sent to the **mailto** address are yours to process.
- Unsubscribes must be honored within **2 days**. SendGrid's lists update immediately.

### 11.3 Suppression lists and bypasses
| List | API |
|---|---|
| Bounces | `/v3/suppression/bounces` |
| Blocks | `/v3/suppression/blocks` (record only, not suppressed) |
| Invalid Emails | `/v3/suppression/invalid_emails` |
| Spam Reports | `/v3/suppression/spam_reports` |
| Global Unsubscribes | `/v3/asm/suppressions/global` |
| Group Unsubscribes | `/v3/asm/groups/{group_id}/suppressions` |

- Delete one address with `DELETE …/{email}`. Only remove an address if the person re-opted in or the underlying problem is fixed.
- **Bounce Purge** (Settings → Mail Settings) auto-deletes bounce entries after 1–3,650 days.
- **Address Allow List** (Mail Settings): addresses or domains that are never suppressed.
- **Bypass filters** (`mail_settings`), for legally required mail only:
  - `bypass_list_management`: ignores **all** lists. Can't be combined with the others.
  - `bypass_spam_management`, `bypass_bounce_management`, `bypass_unsubscribe_management` (global unsubscribes only).
- ⚠️ **CONFLICT:** the Suppressions overview page's bypass comparison table contradicts the Mail Send reference. Trust the reference.

:::console Suppressions and groups
- **Lists:** **Suppressions** in the left nav: Bounces, Blocks, Invalid Emails, Spam Reports, Global Unsubscribes, Group Unsubscribes. Search, export CSV, delete.
- **Groups:** **Marketing → Unsubscribe Groups → Create New Group**. Preview the unsubscribe and preferences pages here.
- **Subscription Tracking:** **Settings → Tracking**.
- **What to look at:** whether transactional mail could ever be globally unsubscribed; whether a received marketing message carries both `List-Unsubscribe` headers; how many addresses are on Blocks for the same reason.
:::

:::quiz
Q: A customer's password resets are being dropped for some users. They use Subscription Tracking on their newsletter. What's happening?
A: Those users clicked the newsletter's unsubscribe link, which globally unsubscribes them, so all mail, including resets, is dropped. Move to unsubscribe groups, and if resets must always arrive, consider `bypass_unsubscribe_management` on that send only.
Q: Which two headers make up one-click unsubscribe?
A: `List-Unsubscribe` (with an HTTPS URL) and `List-Unsubscribe-Post: List-Unsubscribe=One-Click`.
:::

## Chapter 12: Testing, scheduling, Inbound Parse and Validation

**Why it matters:** these are the features that keep test mail out of real inboxes, let marketing cancel a mistaken send, receive replies, and stop bad addresses before they bounce.

### 12.1 Sandbox mode
- Add `"mail_settings": {"sandbox_mode": {"enable": true}}` (a real boolean, not `"true"`).
- SendGrid validates the request and returns **200 OK** instead of 202. Nothing is delivered, **no events** are generated and **no credits** are used.
- With `template_id`, it doesn't validate the template's content.
- ⚠️ **CONFLICT:** the onboarding guide's "Send a test email" step links to the Marketing Campaigns Email Testing tool and never mentions sandbox mode. For API teams, sandbox mode plus real sends to seed inboxes is the test path.
- **Load testing:** send to `anything@sink.sendgrid.net`. It's accepted and discarded, it **does** use credits, and it doesn't count toward warmup.
- **Email Testing** (Pro and MC plans): inbox rendering across about 100 clients, spam filter tests and link validation, using monthly credits.

### 12.2 Scheduling and cancelling
1. `POST /v3/mail/batch` returns a `batch_id`.
2. Send with `send_at` (Unix time, ≤72 hours ahead) and that `batch_id`. Many requests can share one batch.
3. `POST /v3/user/scheduled_sends` with `{"batch_id": "…", "status": "pause" | "cancel"}`.

- Do it **at least 10 minutes** before `send_at`, or cancellation isn't guaranteed.
- At most **10** batches paused or cancelled at once.
- A cancelled batch is discarded. A paused batch is held, and discarded as **Expired** if still paused 72 hours after `send_at`.
- Schedule at off-peak minutes (10:53, not 11:00) to reduce deferrals.

```bash title="Schedule, then cancel"
BATCH=$(curl -s -X POST https://api.sendgrid.com/v3/mail/batch \
  -H "Authorization: Bearer $SENDGRID_API_KEY" | jq -r .batch_id)
# ...send with "send_at": <unix time> and "batch_id": "$BATCH"...
curl -X POST https://api.sendgrid.com/v3/user/scheduled_sends \
  -H "Authorization: Bearer $SENDGRID_API_KEY" -H "Content-Type: application/json" \
  -d "{\"batch_id\": \"$BATCH\", \"status\": \"cancel\"}"
```

### 12.3 Inbound Parse
Inbound Parse receives email for a domain and POSTs it to your URL. It's how Flex email and many support-ticket systems get replies.
- Add an **MX record** for a dedicated subdomain (for example `parse.example.com`) pointing to **`mx.sendgrid.net`**, priority 10. Never repoint your root MX.
- The domain must be authenticated. If it's the same domain you send from, turn off automated security for it, or messages loop.
- **Parsed** mode (default) posts multipart form fields: `from`, `to`, `subject`, `text`, `html`, `envelope`, `SPF`, `dkim`, `spam_score` and attachments. **Raw** mode posts the full MIME message as `email`.
- Up to **30 MB** per message. A `5xx` response is retried; mail is dropped after **3 days**. Redirects aren't followed.
- Security policies (signature and/or OAuth) can be attached to a parse host. Verify against the raw multipart body.

### 12.4 Email Address Validation
- **Real-time:** `POST /v3/validations/email` with one address. Returns a `verdict` (**Valid**, **Risky**, **Invalid**), a `score` from 0 to 1, typo `suggestion`s (gmial.com → gmail.com) and `checks` (syntax, MX, disposable, role address, known bounces).
- **Bulk:** upload a CSV of up to 1M addresses (under 50 MB); results are emailed.
- Pro and Premier only, with a **separate validation key**. Not for EU Subusers. Real-time is limited to **7 requests a second**.
- Call it from your server at signup, never from browser JavaScript, and don't block the form if it's slow.

:::console Testing and inbound
- **Inbound Parse:** **Settings → Inbound Parse → Add Host & URL**.
- **Email Testing:** **Marketing → Single Sends → (a send) → Test Your Email**, or from a dynamic template's preview.
- **Validation:** **Email API → Email Address Validation** (Pro and Premier). The dashboard shows 30 days of results.
- **What to look at:** test code that might be missing `sandbox_mode` in production config; the parse host's MX record; whether signup forms validate addresses.
:::

:::quiz
Q: A developer's integration tests send real email to customers. What should they change?
A: Turn on `sandbox_mode` in test environments. Requests are validated and return 200, with no delivery, no events and no credits. For load tests, send to `@sink.sendgrid.net`.
Q: Marketing scheduled the wrong campaign for 9:00. It's 8:55. Can they cancel it?
A: Not reliably. Cancellation has to be requested at least 10 minutes before `send_at`.
:::

## Chapter 13: Marketing Campaigns

**Why it matters:** many SendGrid customers never write code. Marketing Campaigns is their whole product, with its own plan, contact billing and limits.

### 13.1 Contacts
- Up to four unique identifiers per contact: `email`, `phone_number_id`, `external_id`, `anonymous_id` (since April 2024). Email is optional through the API but required in the console.
- Up to **500 custom fields** (Text up to 1,000 characters, Number, Date). Deleting a field breaks the sends and segments that use it.
- Reserved fields include `first_name`, `last_name`, address fields and `phone_number`; `whatsapp`, `line`, `facebook` and `unique_name` are deprecated.
- CSV upload up to **1M contacts or 5 GB**. A contact can be on up to 250 lists.
- Contacts are **billed by stored count**. Delete them before month-end (midnight UTC) to avoid next month's charge.

### 13.2 Lists and segments
- **Lists** are static. **Segments** are dynamic rules on all contacts or one list, combining fields and engagement ("opened in the last 30 days"). Up to 200 segments.
- Segments refresh **hourly** when an active automation or scheduled send uses them, otherwise up to every 24 hours. Single Sends pull membership at send time.

### 13.3 Single Sends and Automations
- **Single Sends:** one-off campaigns to lists or segments, with exclusions, scheduling, an unsubscribe group, categories and an IP pool. **A/B test** up to 6 variations of subject or content; the winner is picked on opens or clicks.
- **Automations** (**Advanced plan only**): Welcome or Custom series, entered from a list or segment. Only contacts added **after** activation enter. Keep a series to about 10 emails. Up to 15 custom exit conditions.
- **Signup forms:** 1 on Trial, 5 on Basic, 15 on Advanced. They feed a list, which can trigger a welcome series.
- Marketing Campaigns adds one-click unsubscribe headers automatically when global or group unsubscribes are used. **Turn off Subscription Tracking** for Single Sends and Automations.
- **Legacy Marketing Campaigns** was upgraded in phases from March 31, 2025. No hard shutdown date is published.
- Marketing Campaigns isn't available to EU Subusers.

:::nugget Segment on engagement, not just on the list
The cheapest deliverability fix in Marketing Campaigns is a segment like "opened or clicked in the last 90 days" and sending the regular newsletter only to it. Send to the rest less often, then a re-engagement message, then stop (Chapter 18). Using non-machine engagement keeps Apple MPP from making everyone look active.
:::

:::console Marketing Campaigns
- **Where:** **Marketing** in the left nav: **Contacts**, **Segments**, **Single Sends**, **Automations**, **Signup Forms**, **Design Library**, **Unsubscribe Groups**, **Integrations**.
- Before the first send: a verified sender, a time zone (**Settings → Account Details**), up to 10 notification recipients, contacts, and an unsubscribe option.
- **What to look at:** segment definitions behind the biggest sends; whether automations enter from a segment, not All Contacts; stored contact count against the plan.
:::

:::quiz
Q: A customer activates a welcome automation on a list of 20,000 existing contacts. How many get the welcome series?
A: None of the existing ones. Only contacts added to the list after activation enter the automation.
Q: Which Marketing Campaigns plan do Automations need?
A: Advanced (or the trial). Basic doesn't include automation.
:::

## Chapter 14: Email across Twilio: Twilio Email, Verify, Flex, Studio and Segment

**Why it matters:** customers rarely use email alone. Each Twilio product connects to it differently, and one of them isn't SendGrid at all.

### 14.1 Twilio Email (comms.twilio.com)
A Twilio-native email API, **GA May 5, 2026**, built on SendGrid infrastructure but sold and managed as a separate product in the new Twilio Console.

| | SendGrid Email API | Twilio Email |
|---|---|---|
| Endpoint | `api.sendgrid.com/v3/mail/send` | `comms.twilio.com/v1/Emails` |
| Credentials | `SG.` key, `Authorization: Bearer` | Twilio API key SID and secret (HTTP Basic) |
| Pricing | Plans (Essentials, Pro, Premier) | $0.0013 per email, pay as you go |
| Trial | 60 days, 100/day | 30 days, 100/day |
| Recipients per request | 1,000 | 10,000 |
| Size | 30 MB | 10 MB |
| Templating | Handlebars | LiquidJS, for example `{{ first_name }}` and `{% if %}` |
| Scheduling | ≤72 h, `batch_id` to cancel | ≤7 days, `schedule.sendAt` |
| Response | `202` plus `X-Message-Id` | `202` plus an `operationId` you poll |
| Tracking | Event Webhook (push), Activity, Logs | Poll operations and emails; records kept 7 days |
| Also has | SMTP, Inbound Parse, Validation, Marketing Campaigns, EU region | Not documented for Twilio Email |

- Twilio's positioning: Twilio Email is for teams "adding email to existing cross-channel workflows." It "does not replace Twilio SendGrid."
- Dedicated IPs arrived August 6, 2026 (41-day automatic warmup; up to 5 IPs since November 10, 2026). Unlike SendGrid, Twilio Email overflows to a shared pool.
- ⚠️ **CONFLICT:** Twilio Email's getting-started page authenticates with an API key and secret; its resource reference uses Account SID and Auth Token. Its size limit is 10 MB in one place and 5 MB in another.

:::nugget Don't mix up the two
A SendGrid `SG.` key won't work on `comms.twilio.com`, and a Twilio API key won't work on `api.sendgrid.com`. The two products also differ on templating language, the scheduling window and webhooks. When a customer says "Twilio email," ask which endpoint they call.
:::

### 14.2 Verify email
- Verify sends email codes through **your own SendGrid account**.
- You create an **Email Integration** in the legacy Twilio Console (**Settings → Email Integration**) with:
  - a SendGrid **Restricted key**: Mail Send full, Scheduled Send no access, Template Engine read
  - a verified From address and name
  - a **dynamic template ID**
- The template must include `{{twilio_code}}` or `{{twilio_message}}`.
- Send with `channel: "email"`. `channelConfiguration` can override the template, the From address and substitutions.
- $0.05 per successful verification, plus your own SendGrid sending.

### 14.3 Flex email
- Email in Flex went GA **December 7, 2023** (Flex UI 2.5.0). **Channels → Email → Enable email** auto-provisions a SendGrid account linked to Flex.
- You still authenticate domains in that SendGrid account, create addresses and **warm up an IP**. Inbound uses Inbound Parse.
- Use that SendGrid account for Flex only. Deleting the Flex account deletes it. Flex email isn't HIPAA eligible.

### 14.4 Studio
- Studio has **no email widget**. Send email from a **Run Function** (Twilio Functions with `@sendgrid/mail` and a `SENDGRID_API_KEY` environment variable) or an **HTTP Request** widget calling Mail Send or Twilio Email.

### 14.5 Segment
| Connection | What it does |
|---|---|
| **SendGrid (Actions) destination** | **Upsert Contact** to Marketing Campaigns, and **Send Email with Dynamic Template** (GA May 15, 2025) with IP pool, unsubscribe group, categories and `send_at` (≤72 h). Use a Subuser key whose domain is authenticated on that Subuser |
| **SendGrid Lists (Actions) destination** | Syncs an Engage Audience to a SendGrid list |
| **SendGrid Marketing Campaigns source** | Configured inside SendGrid (**Marketing → Integrations → Segment**); streams email events to Segment. Region must match the workspace |
| **SendGrid source** (cloud, warehouse-only) | Pulls Marketing Campaigns objects every 3 hours, and takes events through an Event Webhook URL Segment gives you |
| **Event Webhook → Source Function** | DIY: point a second SendGrid webhook at a Segment Source Function and map events yourself |

- **Engage Premier's native email ended** (end of sale June 10, 2024; **end of life December 15, 2025**). Engage Foundations (Audiences, Journeys, identity) remains; Twilio points email-first customers to Marketing Campaigns or a partner ESP.
- ⚠️ **CONFLICT:** the Segment SendGrid source doc still says SendGrid has "a single Event URL." Multiple Event Webhooks have existed since May 2023, so you can feed Segment and your own pipeline at once.

:::console Integrations
- **Verify:** legacy Twilio Console **Verify → Email Integration**, then each Verify Service's **Email** tab.
- **Flex:** Flex Console **Channels → Email**.
- **Segment:** in Segment, **Connections → Catalog → SendGrid**; in SendGrid, **Marketing → Integrations**.
- **Twilio Email:** the new Twilio Console, **Communications → Email** (domains, logs, suppressions).
- **What to look at:** which SendGrid account and Subuser each integration's key belongs to; whether Verify's template is the active version; whether Flex's SendGrid account has a warm IP.
:::

:::quiz
Q: A developer gets a 401 calling `comms.twilio.com/v1/Emails` with their SendGrid key. Why?
A: Twilio Email is a different product. It authenticates with Twilio credentials (an API key SID and secret), not an `SG.` key.
Q: Verify email codes stopped arriving after a marketer edited a template. What do you check?
A: The dynamic template ID in Verify's Email Integration: whether its active version still contains `{{twilio_code}}` or `{{twilio_message}}`. Then check the restricted key and the From address.
:::

## Quiz: Part III review

Five questions on Chapters 8–14.

:::exam
FILL: A v3 Mail Send request can include at most ___ recipients in total.
ANSWER: 1000 | 1,000 | one thousand
EXPLAIN: Across all to, cc and bcc in all personalizations. Twilio Email allows 10,000.
REF: 8

MC: What's the safest way to deduplicate Event Webhook events?
- [ ] On sg_message_id
- [x] On sg_event_id
- [ ] On email plus timestamp
- [ ] SendGrid never sends duplicates
EXPLAIN: sg_event_id is unique per event. sg_message_id is shared by every event for a message.
REF: 10

MC: A newsletter uses Subscription Tracking. A subscriber clicks unsubscribe. What else stops?
- [ ] Nothing else
- [ ] Only other newsletters
- [x] All mail to that address, including transactional mail
- [ ] Only mail from the same IP pool
EXPLAIN: Subscription Tracking is a global unsubscribe. Unsubscribe groups limit the opt-out to one group.
REF: 11

MULTI: What does sandbox mode do? Select all that apply.
- [x] Validates the request
- [x] Returns 200 instead of 202
- [ ] Delivers to a test inbox
- [x] Uses no credits and generates no events
EXPLAIN: Nothing is delivered. Use sink.sendgrid.net for load tests, which does use credits.
REF: 12

MC: Which statement about Twilio Email is true?
- [ ] It's a new name for the SendGrid Email API
- [x] It's a separate product at comms.twilio.com that uses Twilio credentials and Liquid templates
- [ ] It replaces SendGrid from 2027
- [ ] It uses SG. API keys
EXPLAIN: GA May 5, 2026. Twilio says it doesn't replace SendGrid.
REF: 14
:::

---

# Part IV: Operate

## Chapter 15: Mailbox provider rules: Gmail, Yahoo and Microsoft

**Why it matters:** these rules are no longer best practice; they're enforced at the SMTP door. A sender that misses one gets deferred, then rejected. They're also the first thing a deliverability consultant checks.

### 15.1 Who's a bulk sender?
- **Gmail:** close to **5,000 or more messages in 24 hours** to personal Gmail accounts (`@gmail.com`, `@googlemail.com`). Google Workspace mailboxes don't count.
- It's counted per **primary domain**: 2,500 from `example.com` plus 2,500 from `promo.example.com` makes 5,000. All mail from the domain counts: transactional and marketing, SendGrid and any other ESP or CRM.
- **Bulk status is permanent.** Dropping below 5,000 later doesn't remove it.
- **Yahoo** and **Microsoft** (Outlook.com, Hotmail, Live, MSN consumer mailboxes, not Microsoft 365) use the same ~5,000/day line.

### 15.2 The requirements
| Requirement | All senders (Gmail) | Bulk senders (Gmail, Yahoo, Microsoft) |
|---|---|---|
| SPF | SPF **or** DKIM | SPF **and** DKIM |
| DMARC | – | Published, at least `p=none` |
| Alignment | – | From domain aligns with SPF or DKIM |
| Reverse DNS | Valid forward and reverse DNS (PTR) | Same |
| TLS | Required | Required |
| Spam rate | Below 0.3% | Below **0.3%**; aim for under **0.1%** |
| One-click unsubscribe | – | Marketing and subscribed mail: RFC 8058 headers plus a visible link |
| Honor unsubscribes | – | Within **2 days** |
| Format | RFC 5322 | Same; no impersonating Gmail From addresses |

- ⚠️ **CONFLICT:** Twilio's Google page says Gmail requires SPF **and** DKIM "at any volume." Google's own rule is SPF **or** DKIM for all senders and both for bulk senders. Twilio's version is the better practice; Google's is the rule.
- Yahoo measures spam rate on **inbox-delivered** mail and still accepts a mailto unsubscribe, though it "highly recommends" one-click POST.

### 15.3 Enforcement timeline
| Date | What happened |
|---|---|
| Oct 3, 2023 | Gmail and Yahoo announce the rules |
| Feb 1, 2024 | Enforcement starts: non-compliant mail is **deferred** (temporary errors) |
| Apr 2024 | A growing share is **rejected** (per Twilio's FAQ) |
| Jun 1, 2024 | One-click unsubscribe deadline. Senders over 0.3% become ineligible for Gmail mitigation |
| May 5, 2025 | **Microsoft** enforces for Outlook.com: failing bulk mail is rejected with `550 5.7.515` |
| Nov 2025 | Gmail "ramping up" to **temporary and permanent rejections** |

- Microsoft first said failing mail would go to Junk before rejection; its April 29, 2025 update switched to rejecting from day one.
- ⚠️ **CONFLICT:** Twilio's Microsoft page prints the code as `550 5.7.15`. Microsoft's is **`550 5.7.515`**.
- Gmail restores mitigation eligibility after **7 consecutive days below 0.3%**.

### 15.4 Gmail's rejection codes
| Temporary | Permanent | Meaning |
|---|---|---|
| 4.7.23 | 5.7.25 | No PTR, or the PTR doesn't forward-confirm |
| 4.7.27 | 5.7.27 | SPF failure |
| 4.7.29 | 5.7.29 | No TLS |
| 4.7.30 | 5.7.30 | DKIM failure |
| 4.7.31 | – | No DMARC record |
| 4.7.32 | – | From isn't aligned with SPF or DKIM |
| – | 5.7.26 | Unauthenticated, or DMARC failed |
| 4.7.28 | – | Rate limited: unusual volume or complaints |

- ⚠️ **CONFLICT:** Twilio's Google page shows `550 5.7.40` for missing DMARC. That code isn't in Google's published list.

:::nugget How SendGrid covers each rule
- **SPF + DKIM + alignment:** domain authentication with automated security. All three pass for a From on the authenticated domain.
- **DMARC:** you publish it. SendGrid only suggests the record.
- **PTR:** SendGrid's shared IPs have it. Each dedicated IP needs **Reverse DNS**.
- **One-click:** Subscription Tracking or Marketing Campaigns add both headers. Otherwise add them yourself, and process mailto unsubscribes.
- **Spam rate:** feedback-loop complainers (Yahoo and others) are suppressed automatically. Gmail's rate is visible only in Postmaster Tools.
:::

### 15.5 Apple and others
- **Apple iCloud** (`icloud.com`, `me.com`, `mac.com`): Twilio's summary is SPF and DKIM at any volume and DMARC above 5,000 a day. Apple has no feedback loop and uses Proofpoint for blocklisting.
- **Orange (France)** requires DMARC above **1,000 a day**. Its feedback loop is Signal Spam, which Twilio doesn't subscribe to, so Orange complaints aren't auto-suppressed.

Check a program against these rules. The starting numbers belong to a sender who's crossed 5,000 a day to Gmail without one-click unsubscribe:

:::widget email-health
:::

:::quiz
Q: A brand sends 3,000 a day to Gmail from SendGrid and 3,000 a day from their CRM, both as `@example.com`. Are they a bulk sender?
A: Yes. Gmail counts all mail from the primary domain, from every platform, so 6,000 a day makes them bulk, and the status is permanent.
Q: Outlook.com rejects mail with `550 5.7.515`. What's wrong?
A: The sending domain doesn't meet Microsoft's authentication requirement for bulk senders: SPF, DKIM and an aligned DMARC record must all be in place.
Q: Which of the bulk rules does SendGrid not handle for you?
A: Publishing a DMARC record, processing unsubscribes sent to the mailto address, keeping the spam rate down, and adding one-click headers if you use neither Subscription Tracking nor Marketing Campaigns.
:::

## Chapter 16: Monitoring: Activity, Email Logs, Insights, SEQ and provider tools

**Why it matters:** "is it us or them?" is the first question in every incident. SendGrid has several overlapping places to look, and they keep data for very different lengths of time.

### 16.1 Where to look
| Tool | Best for | Keeps |
|---|---|---|
| **Email Activity** (feed and API) | "What happened to this message to this person?" | 3 / 7 / 30 days by plan and add-on |
| **Email Logs** (Nov 2025) | The same, with every event, for every customer; filter by sender, IP, event, API key (Nov 12, 2026) | 30 days, no extension |
| **Stats** | Global, category, Subuser, mailbox provider, device and geo trends | Category stats 13 months |
| **Deliverability Insights** | Delivery, bounces and blocks, spam and unsubscribes by mailbox provider | Lags up to 48 h |
| **Email Insights** (GA Nov 5, 2026) | Overview, Delivery Errors and Audience Health dashboards, drilling into Email Logs | History from Aug 20, 2026, building to 13 months |
| **Event Webhook** | Everything, in your own storage | Forever, if you keep it |
| **Alerts** | Usage at 90% of the plan, periodic stats emails | – |

- Email Activity's API needs the 30-day add-on and allows **6 requests a minute** (since December 9, 2025). Email Logs is a separate newer API (`POST /v3/logs`) open to everyone.
- ⚠️ **CONFLICT:** the docs don't say whether Email Logs is replacing Email Activity, or Email Insights is replacing Deliverability Insights. All four exist today.
- **Unsubscribes** in Stats count **global** unsubscribes only, not group ones.
- **Expert Insights** is a paid periodic report from SendGrid's deliverability team.

### 16.2 Reading the numbers by provider
From Deliverability Insights' guidance:
- Audit address collection if bounces are **consistently above 5%**. A 2% average can hide 10% at one provider.
- Aim for **3% or less blocked** at each major provider.
- A spam report rate above **0.1%** is excessive, overall or at any single provider.
- Gmail and Yahoo at 99% delivered with Microsoft at 89% means Microsoft's filters don't trust you.
- Open-rate swings of 5–10% at one provider suggest one message type is going to spam there.

:::nugget Gmail complaints don't show up in SendGrid
Gmail gives no per-recipient feedback loop to senders, so SendGrid's spam report count barely includes Gmail users. A program can show 0.02% spam reports in SendGrid and be at 0.4% in Google Postmaster Tools. Gmail's complaints show up in SendGrid as **deferrals and blocks**, not spam reports. For any sender with real Gmail volume, Postmaster Tools is required.
:::

### 16.3 SEQ: SendGrid Engagement Quality score
- A 1–5 score (5 is best), overall and for five metrics. API GA August 21, 2023. Available on all plans.
- **Eligibility:** open tracking on and **at least 1,000 messages in the previous 30 days**. Scores are kept 90 days. Not accurate for EU Subusers.

| Metric | Measures |
|---|---|
| **Engagement recency** | Share of recipients mailed in the last 30 days who opened or clicked in the last 90 (machine opens excluded) |
| **Open rate** | Unique opens at your top 5 mailbox providers over 7 and 30 days; the lowest counts |
| **Bounce rate** | Hard bounces to non-existent addresses over 7 and 30 days; the highest counts |
| **Bounce classification** | Bounces and blocks classified as Reputation or Content |
| **Spam rate** | Complaints over the last 7 days |

- API: `GET /v3/engagementquality/scores?from=…&to=…` and `/v3/engagementquality/subusers/scores?date=…`. A `202` means the score isn't computed yet.
- Use the lowest metric to choose the fix: low recency means tighten targeting; a low bounce rate score means fix acquisition. ISVs can rank Subusers by SEQ and group them into IP pools.

### 16.4 Mailbox provider tools
- **Google Postmaster Tools:** free, verified by DNS. Spam rate (daily), authentication, encryption, delivery errors and a **Compliance status** dashboard. Gmail's feedback loop needs a `Feedback-ID` header, which SendGrid has enabled since March 18, 2025.
  - ⚠️ **CONFLICT:** Postmaster Tools v2 **removed the IP and domain reputation dashboards**. Twilio's Google page still lists them. Don't teach customers to look for "High / Medium / Low / Bad."
- **Microsoft SNDS:** IP-level data and color-coded status for consumer Outlook. **JMRP**, inside SNDS, is Microsoft's complaint feedback loop.
- **Yahoo Sender Hub** and its complaint feedback loop, keyed on the DKIM domain. SendGrid double-signs mail to Yahoo so complaints come back and get suppressed.
- SendGrid Support **doesn't contact** Gmail, Yahoo or Microsoft for you. Dedicated-IP customers use the providers' sender forms; Expert Services works with providers directly.

:::console Monitoring
- **Activity:** **Activity** in the left nav. Search by recipient; **Advanced Search** filters by event, category, template, IP, API key or Teammate. CSV export covers the last 1M events.
- **Stats:** **Stats → Overview**, **Deliverability Insights**, **Email Insights** (also in the new Twilio Console under **Monitor → Insights → Email**).
- **Alerts:** **Settings → Alerts**.
- **What to look at:** delivery and block rates per mailbox provider, not just the average; SEQ per Subuser; Gmail's spam rate in Postmaster Tools next to SendGrid's numbers.
:::

:::quiz
Q: A customer on Essentials needs to investigate a complaint about a message sent 10 days ago. Where can they look?
A: Email Logs, which keeps 30 days for everyone. Email Activity on Essentials only searches 3 days without the add-on. Going forward, the Event Webhook is the only complete record.
Q: Why might a customer have no SEQ score?
A: Open tracking is off, or they sent fewer than 1,000 messages in the last 30 days. EU Subusers' scores also aren't reliable.
Q: SendGrid shows almost no spam reports, but Gmail is rate-limiting with 4.7.28. How do you see Gmail's real complaint rate?
A: Google Postmaster Tools. Gmail doesn't send per-recipient complaints to SendGrid, so its spam reports don't appear in SendGrid's numbers.
:::

## Chapter 17: Bounces, blocks and deferrals

**Why it matters:** every deliverability incident starts as a change in these three numbers. Reading the SMTP response, not just the event name, is the core diagnostic skill.

### 17.1 The three failure modes
| | Deferral | Bounce | Block |
|---|---|---|---|
| SMTP code | `4xx` (temporary) | `5xx`, bad address (`550 5.1.1`) | `5xx` for anything else, or a deferral that ran out |
| Event | `deferred` | `bounce`, `type: bounce` | `bounce`, `type: blocked` |
| SendGrid retries? | Yes, up to **72 hours** | No | No |
| Suppressed? | – | **Yes** (Bounces list) | **No** (recorded on Blocks) |
| Usually means | Throttling, temporary policy, busy server, full mailbox | The address doesn't exist | Reputation, content, authentication, blocklist |

- **Synchronous** bounces come back during the SMTP conversation (most big providers). **Asynchronous** bounces arrive later as a bounce message, so one message can show `delivered` and then `bounce`, sometimes without a message ID. They're common at corporate domains.
- **Dropped** isn't a delivery failure: SendGrid never tried (suppressed address, invalid address, template failure).
- ⚠️ **CONFLICT:** what a deferral becomes after 72 hours. The Deferrals page says `blocked`; the glossary says "Bounced - Expired"; the drop reasons include "Expired". Handle all three.

### 17.2 The seven classifications
SendGrid labels every bounce and block with a `bounce_classification`:

| Classification | Means | Do |
|---|---|---|
| **Invalid Address** | Bad syntax or no such mailbox | Keep hard bounces under 5%. Validate at signup, confirmed opt-in, never buy lists, sunset inactive addresses |
| **Technical** | DNS, authentication, connection problems | Check SPF, DKIM, DMARC, MX and reverse DNS. A short spike at one provider needs no action |
| **Content** | The provider thinks the content is spam or unsafe | Brand your links, drop public link shorteners, keep text with images, trim messages over 5 MB |
| **Reputation** | Your domain or IP reputation | Tighten targeting (for example from 6 months inactive to 4), slow down, check blocklists |
| **Frequency/Volume** | Too much, too fast, for one provider | Spread the send (4 smaller sends instead of one 1 pm blast), slow down at that provider |
| **Mailbox Unavailable** | Mailbox full, disabled or suspended | SendGrid **doesn't auto-suppress** these. Suppress after 3–5 |
| **Unclassified** | Ambiguous responses | Read the raw response string |

- `GET /v3/suppression/bounces/classifications` gives totals; Email Insights' **Delivery Errors** dashboard charts them by domain and IP.
- Content-size limits from SendGrid's docs: Gmail 25 MB, Hotmail 10 MB, some legacy providers 2 MB.

:::nugget Read the whole response string
The three-digit code tells you temporary or permanent. The enhanced code (`5.7.26`, `4.7.28`) and the text tell you why. "550" alone could be a dead mailbox, a DMARC failure or a blocklisting, which need completely different fixes. Before recommending anything, pull five raw `response` strings from the failing provider out of Email Logs or the webhook.
:::

### 17.3 Deferrals
- SendGrid retries for up to **72 hours** from the first deferral, quickly at first and then about every 15 minutes.
- "All senders receive deferrals." Judge the impact by **end-to-end time** (`delivered` minus `processed`): many deferrals with low end-to-end time is fine.
- Common causes: provider throttling (`421 4.7.28`), a missing PTR (`421 4.7.23`), sending too much through one IP, a cold IP, misconfigured automated warmup, full mailboxes.
- Google's recovery advice, relayed by Twilio: pause about 15 minutes, send a single message, stay below the deferred volume for 24 hours, then raise volume about 25% a day.
- Since November 2025, persistent 4.7.x deferrals at Gmail can escalate to 5.7.x rejections.

Sort these responses. A few are situations rather than SMTP lines:

:::widget email-response
:::

:::console Bounces and blocks
- **Lists:** **Suppressions → Bounces** and **Suppressions → Blocks**. Each entry has the reason; export CSV to group them.
- **Classifications:** **Stats → Email Insights → Delivery Errors**, or **Deliverability Insights → Bounced & blocked**.
- **Forward Bounce** (**Settings → Mail Settings**) emails you bounce notices (bounces only, not blocks).
- **What to look at:** which classification grew, at which provider, starting when; the top five raw responses; whether Mailbox Unavailable addresses are piling up unsuppressed.
:::

:::quiz
Q: Blocks at Microsoft jumped from 1% to 12% overnight; Gmail and Yahoo are normal. What's your first move?
A: Pull raw responses from Microsoft domains in Email Logs. If it's `550 5.7.515`, it's authentication or DMARC for bulk senders; if it's a blocklist or reputation message, look at what changed in the sends (list, volume, content) and check SNDS and JMRP.
Q: Why should a customer suppress Mailbox Unavailable addresses themselves?
A: SendGrid doesn't auto-suppress them. Repeatedly mailing full or disabled mailboxes hurts reputation; suppress after 3–5 such rejections.
:::

## Chapter 18: Consent, content, list hygiene and account review

**Why it matters:** authentication gets you to the door; whether the recipient wanted the email decides the rest. SendGrid's Email Policy is also stricter than the law, and breaking it gets accounts suspended.

### 18.1 Affirmative consent (SendGrid's Email Policy)
- Required for **all email except transactional**. Transactional means non-marketing mail about something the recipient did or agreed to.
- Before sending, the person must have been:
  1. offered the choice to give or withhold consent
  2. told who you are, how you'll use the address and what you'll send
  3. told how to withdraw at any time
- Consent is **not transferable**, covers only what was described, and can't come from purchased lists, lead generators or affiliates. "You need to be the one who got the consent."
- **Keep proof** of consent until it's withdrawn. **Reconfirm** after an extended period without engagement (no number is given).
- **Prohibited:** purchased, rented or scraped lists; mailing generic aliases (info@, webmaster@) without consent; tracking before legally required consent; **snowshoeing** (spreading mail across domains or IPs to dilute metrics); **waterfalling** (cleaning a bad list through other ESPs first); falsified headers.
- Age-gated content (alcohol, firearms, gambling, tobacco, cannabis) needs age verification before consent.

### 18.2 The laws, briefly
| | CAN-SPAM (US) | CASL (Canada) | GDPR (EU) |
|---|---|---|---|
| Model | **Opt-out**: allowed until they object | **Opt-in**: consent before the first message | Consent (or another lawful basis), documented |
| Must include | Accurate headers, honest subject, physical postal address, a working opt-out | Sender ID, contact info, an unsubscribe | Easy withdrawal; data-subject rights |
| Honor opt-outs | Within **10 business days**; the link must work ≥30 days | Within **10 business days**; valid ≥60 days | Without undue delay |
| Notes | Covers B2B too. Up to $53,088 per email (2025 figure) | Implied consent: 2 years after a purchase, 6 months after an inquiry. Up to C$10M per violation | Sender is the controller, SendGrid the processor |

- SendGrid and the mailbox providers are stricter than CAN-SPAM. Twilio calls the law "the bare minimum."
- Check the current CAN-SPAM penalty before quoting it; it's adjusted for inflation each year.
- Twilio's GDPR glossary still says Twilio is "Privacy Shield certified." Privacy Shield was struck down in 2020. Don't repeat it.

### 18.3 List hygiene
- **Confirmed (double) opt-in** is SendGrid's "gold standard." **CAPTCHA** on every form stops bots from filling your list with spam traps.
- **Spam traps** never engage, and one hit can block all your mail:
  - **Pristine:** never belonged to a person. They come from purchased or scraped lists and bots. The most severe.
  - **Recycled:** abandoned addresses repurposed by providers. They signal no sunsetting.
  - **Typo:** `gmial.com`, `yaho.com`. Validation's suggestions catch these.
- **Sunsetting:** SEQ's guidance is to send less after 1 month without engagement, less again after 3 months, send a re-engagement campaign at 6 months, then remove non-responders. Microsoft is "especially sensitive" past 6 months.
- ⚠️ **CONFLICT:** SendGrid's sunset windows range from "a few weeks" to 6 months across pages. The right window depends on how often you send: weekly senders sunset sooner.
- Base engagement on **non-machine opens** and clicks, not raw opens.
- Offer a **"downsubscribe"** (less often) option. Unsubscribes don't hurt reputation; spam complaints do.

### 18.4 Content
- At least **40%** of the message should be text, and at least two sentences of text per image. No image-only emails.
- **Don't use public link shorteners** (bit.ly and the like). Use your branded link domain.
- SendGrid monitors linked domains against **SURBL**. A listed domain in your content, even your own, can get the account suspended.
- Avoid deceptive "Re:" or "Fwd:" subjects and display names.
- "Fiddling with subject lines and new templates is almost never the answer." Engagement problems are list problems.

:::nugget Who you send to beats what you send
When placement drops, customers want to rewrite the subject line. SendGrid's own bounce guidance says that's "almost never the answer." Mailbox providers judge mostly on how recipients react, and recipients who never asked for the mail, or stopped reading it months ago, react badly whatever the content. Fix acquisition and sunsetting first, then test content.
:::

:::console Policy and review
- **Account status:** shown in the app when the account is under review; the review email comes from the Onboarding and Compliance team.
- **Prohibited content and opt-in requirements:** SendGrid support articles "Email Prohibited Content Types and Uses" and "Email Opt-in and Opt-out Requirements."
- **Abuse reports:** abuse@sendgrid.com, with full headers.
- **What to look at:** how the customer collects addresses (forms, CAPTCHA, confirmation); proof-of-consent records; the oldest engagement date in their marketing segment.
:::

:::quiz
Q: A customer bought a list of 50,000 "opted-in" contacts from a trade show partner. Can they mail it through SendGrid?
A: No. Consent isn't transferable, and purchased or third-party lists are prohibited by the Email Policy. They're also the main source of pristine spam traps.
Q: What's the difference between a recycled and a pristine spam trap, and what does each signal?
A: A pristine trap never belonged to a person, which signals purchased or scraped addresses or bot signups. A recycled trap was once real and was repurposed after abandonment, which signals mailing people who stopped engaging long ago (no sunset policy).
:::

## Chapter 19: Deliverability playbook: diagnosing a drop

**Why it matters:** this is the job. A customer says "our emails are going to spam," and you need to get from that sentence to a cause and a plan, with evidence, in one working session.

### 19.1 Scope it first
Ask, and get numbers for each:
1. **What changed, and when?** Pin a start date. Then look at what else changed around it: new list, new campaign type, new IP or domain, volume spike, DNS change, new ESP or CRM sending as the same domain.
2. **Which provider?** Split by Gmail, Microsoft, Yahoo/AOL, Apple and corporate domains. A problem at one provider is reputation or policy there; a problem everywhere is usually authentication or the list.
3. **Which stream?** Transactional, marketing, one Subuser, one IP pool, one template or category.
4. **Which symptom?** Bounces, blocks, deferrals, falling opens with stable delivery (spam folder), or drops (your own suppressions).

### 19.2 Then work down the stack
| Layer | Check | Where |
|---|---|---|
| **Authentication** | Domain verified; SPF, DKIM, DMARC pass and align in a received message's headers ("Show original" in Gmail); DMARC policy didn't just tighten | Sender Authentication; message headers; DMARC rua reports |
| **Infrastructure** | Reverse DNS on every dedicated IP; IP warm (not idle 30+ days); every send names an IP pool; automated warmup has overflow | IP Addresses; Email Logs (IP field) |
| **Provider rules** | One-click headers on marketing; unsubscribes in 2 days; spam rate under 0.3% (target 0.1%) | A received message; Postmaster Tools |
| **Reputation and engagement** | SEQ by Subuser; human open rate by provider; Postmaster spam rate; blocklists | SEQ API; Email Insights; Postmaster Tools; SNDS |
| **List and acquisition** | Bounce rate trend; new sources; sunset policy; consent records | Deliverability Insights; customer's signup flow |
| **Content** | Link domains (SURBL, shorteners), image/text balance, size | Email Testing; a sample message |

### 19.3 Common patterns
| Pattern | Likely cause | First fix |
|---|---|---|
| Blocks at Outlook.com with `550 5.7.515` from May 2025 | Missing or failing DMARC/SPF/DKIM for a bulk sender | Authenticate the domain; publish DMARC |
| Gmail `421 4.7.23` deferrals on a new dedicated IP | No reverse DNS | Set up Reverse DNS; retest after 24–48 h |
| Gmail `4.7.28` deferrals after a big campaign | Volume spike or complaints | Slow down at Gmail; send only to recent engagers; check Postmaster spam rate |
| Delivery steady, opens collapsing at one provider | Spam-foldering | Narrow to engaged recipients for a few weeks; ramp back |
| Hard bounces jump on one day | A new or old list was imported | Stop that segment; validate; review the source |
| Receipts delayed whenever marketing sends | Shared IPs or no pool separation | Separate Subusers and IP pools |
| Password resets dropped for some users | Global unsubscribe from Subscription Tracking | Move to unsubscribe groups |
| Everything blocked after adding a new IP | Cold IP at full volume | Warm it; hold volume where blocks rise |

### 19.4 Write it down
A good deliverability readout has four parts:
1. **Evidence:** the metric, the provider, the date range and five raw responses.
2. **Cause:** one sentence, with the layer from 19.2.
3. **Plan:** the fix, who owns it (customer DNS team, marketing, engineering), and the ramp (for example "engaged-90-days only for two weeks, then +25% a day").
4. **What to watch:** the metric that proves it worked, and when you'll check.

:::nugget Recovering reputation is slow on purpose
Providers lose trust fast and give it back slowly. A sender who cleans their list on Monday won't see Gmail recover by Wednesday. Plan in weeks: send only to the most engaged, hold volume while blocks fall, then grow by about a quarter a day. Gmail's 0.3% mitigation rule makes the clock explicit: 7 straight clean days before you're even eligible.
:::

:::checklist Deliverability readout
- [ ] Start date and the change around it identified
- [ ] Split by mailbox provider, stream and symptom
- [ ] Five raw SMTP responses from the failing provider collected
- [ ] Authentication and alignment confirmed in a received message's headers
- [ ] Reverse DNS, warmup state and IP pool use checked
- [ ] Postmaster Tools spam rate and SEQ reviewed
- [ ] Cause written in one sentence, with an owner and a ramp plan
:::

:::quiz
Q: A customer's problem is at every mailbox provider at once, starting the day they changed DNS hosts. What's your first hypothesis?
A: Authentication broke in the migration: the SendGrid CNAMEs (or the DMARC record) didn't move, so SPF, DKIM or alignment now fails everywhere. Check Sender Authentication's verification status and a received message's headers.
Q: What are the four parts of a deliverability readout?
A: Evidence (metric, provider, dates, raw responses), cause (one sentence and the layer), plan (fix, owner, ramp), and what to watch to confirm it worked.
:::

## Quiz: Part IV review

Five questions on Chapters 15–19.

:::exam
MC: What makes a sender a Gmail bulk sender?
- [ ] Sending marketing email of any volume
- [x] About 5,000 or more messages a day to personal Gmail accounts from one primary domain
- [ ] 5,000 messages a day from one IP
- [ ] Buying a dedicated IP
EXPLAIN: Counted per primary domain, across every platform that sends for it. The status is permanent.
REF: 15

FILL: Gmail and Yahoo's spam rate ceiling is ___%.
ANSWER: 0.3 | 0.30 | .3
EXPLAIN: Aim for under 0.1%. Above 0.3%, Gmail stops offering mitigation until you've had 7 straight days below it.
REF: 15

MC: Why can SendGrid's spam report rate look healthy while Gmail is filtering?
- [ ] SendGrid hides Gmail data on lower plans
- [x] Gmail doesn't send per-recipient complaints to senders
- [ ] Gmail complaints count as unsubscribes
- [ ] Spam reports take 30 days to arrive
EXPLAIN: Use Google Postmaster Tools for Gmail's spam rate.
REF: 16

MULTI: Which are true of blocks? Select all that apply.
- [x] They're recorded as bounce events with type "blocked"
- [x] SendGrid keeps sending to the address
- [ ] They mean the address doesn't exist
- [x] A DMARC rejection is a block
EXPLAIN: Blocks are rejections for reasons other than a bad address, and aren't suppressed.
REF: 17

MC: Which is prohibited by SendGrid's Email Policy?
- [ ] Sending receipts without marketing consent
- [x] Mailing a purchased list described as opted-in
- [ ] Using unsubscribe groups
- [ ] Sending to role addresses that opted in
EXPLAIN: Consent isn't transferable and must be collected by you.
REF: 18
:::

---

# Part V: Capstone

## Chapter 20: Capstone: an authenticated, tracked send in 30 minutes

**What you'll do:** send real email through SendGrid and watch every concept in this book happen: a scoped key, sandbox validation, a 202 and its `X-Message-Id`, webhook events arriving, authentication results in the headers, an unsubscribe group, and a dropped send. Nothing here needs a dedicated IP or a paid plan.

**You need:** a SendGrid account (a trial is fine), `curl` and `jq`, a Gmail inbox you can read, and a free request bin from webhook.site. Ideally, also a domain where you can add DNS records. Without one, use Single Sender Verification and skip the authentication checks in Step 6.

### Step 1: A send-only key (3 min)
1. **Settings → API Keys → Create API Key**. Name it `booklet-capstone`, choose **Restricted Access**, set **Mail Send** to Full Access, and leave everything else off.
2. Copy the key now. It's shown once.

```bash title="Save your details"
export SENDGRID_API_KEY="SG.xxxxxxxx"
export FROM="capstone@example.com"        # an authenticated domain or a verified single sender
export ME="you@gmail.com"
export BIN="https://webhook.site/your-unique-id"
```

:::checklist Checkpoint: key
- [ ] The key is Restricted, with only Mail Send
- [ ] You can explain why a sending service shouldn't hold a Full Access key
:::

### Step 2: A sender (5 min)
- **With a domain:** **Settings → Sender Authentication → Domain Authentication**. Keep automated security on, add the three CNAMEs (only the host part at GoDaddy, Route 53 or Namecheap), and Verify. DNS can take a while, so start it and come back.
- **Without one:** **Single Sender Verification → Verify a Single Sender** and click the link in the email.

:::checklist Checkpoint: sender
- [ ] The domain shows Verified, or the single sender is verified
- [ ] You know which of the two you have, and what it means for SPF, DKIM and DMARC
:::

### Step 3: Validate without sending (2 min)

```bash title="Sandbox mode: validated, not delivered"
curl -s -o /dev/null -w "%{http_code}\n" -X POST https://api.sendgrid.com/v3/mail/send \
  -H "Authorization: Bearer $SENDGRID_API_KEY" -H "Content-Type: application/json" \
  -d "{\"personalizations\":[{\"to\":[{\"email\":\"$ME\"}]}],\"from\":{\"email\":\"$FROM\"},
       \"subject\":\"Sandbox\",\"content\":[{\"type\":\"text/plain\",\"value\":\"Not sent\"}],
       \"mail_settings\":{\"sandbox_mode\":{\"enable\":true}}}"
# 200: valid, and nothing was sent

curl -s -X POST https://api.sendgrid.com/v3/mail/send \
  -H "Authorization: Bearer $SENDGRID_API_KEY" -H "Content-Type: application/json" \
  -d "{\"personalizations\":[{\"to\":[{\"email\":\"$ME\"}]}],\"subject\":\"Broken\",
       \"content\":[{\"type\":\"text/plain\",\"value\":\"x\"}],\"mail_settings\":{\"sandbox_mode\":{\"enable\":true}}}" | jq
# 400: the errors array names the missing "from"
```

### Step 4: Point an Event Webhook at your bin (4 min)
1. **Settings → Mail Settings → Webhook Settings → Event Webhooks → Create new webhook**.
2. **Post URL:** your `$BIN` URL (it's HTTPS, which SendGrid requires). Tick every delivery and engagement action. Save.
3. Click **Test Your Integration** and find the sample batch in webhook.site. It's a JSON **array**.

:::checklist Checkpoint: webhook
- [ ] Sample events arrived as one JSON array
- [ ] You found `sg_event_id` and `sg_message_id` in them
:::

### Step 5: A real send (5 min)

```bash title="Send and capture the X-Message-Id"
curl -s -i -X POST https://api.sendgrid.com/v3/mail/send \
  -H "Authorization: Bearer $SENDGRID_API_KEY" -H "Content-Type: application/json" \
  -d "{\"personalizations\":[{\"to\":[{\"email\":\"$ME\"}],\"custom_args\":{\"run\":\"capstone-1\"}}],
       \"from\":{\"email\":\"$FROM\",\"name\":\"Booklet Capstone\"},\"subject\":\"Capstone: first send\",
       \"categories\":[\"capstone\"],
       \"content\":[{\"type\":\"text/plain\",\"value\":\"Hello\"},{\"type\":\"text/html\",\"value\":\"<p>Hello from the capstone. <a href=\\\"https://www.twilio.com/docs/sendgrid\\\">A tracked link</a>.</p>\"}]}" \
  | grep -i -E "^HTTP|x-message-id"
```

1. Note the `202` and the `X-Message-Id`.
2. Within a minute, webhook.site shows `processed` and `delivered`. Their `sg_message_id` starts with your `X-Message-Id`, and `run: capstone-1` sits at the top level of each event.
3. Open the email and click the link. Watch for `open` (check `sg_machine_open`) and `click`.

:::checklist Checkpoint: events
- [ ] processed and delivered arrived, matching your X-Message-Id
- [ ] Your custom arg and category appear on the events
- [ ] You saw an open and a click, and noted the value of sg_machine_open
:::

### Step 6: Read the authentication results (5 min)
In Gmail, open the message, then **⋮ → Show original**.
- At the top: **SPF**, **DKIM** and **DMARC** each show PASS or FAIL, with the domains used.
- **mailed-by** is the Return-Path domain (`em1234.yourdomain` when authenticated). **signed-by** is the DKIM `d=` domain.
- With only a single sender, you'll see DKIM signed by `sendgrid.net` and a "via sendgrid.net" label: unauthenticated and unaligned for your domain.
- Find the `List-Unsubscribe` headers, if any. This send had no unsubscribe settings, so there probably aren't any.

:::checklist Checkpoint: headers
- [ ] You can say whether DMARC passed, and through SPF or DKIM
- [ ] You found mailed-by and signed-by, and know which protocol each belongs to
:::

### Step 7: Unsubscribe, then get dropped (6 min)
1. **Marketing → Unsubscribe Groups → Create New Group** named "Booklet test". Note its numeric ID. Wait a minute.
2. Send with the group and a group unsubscribe link:

```bash title="Send with an unsubscribe group"
export GROUP=12345
curl -s -o /dev/null -w "%{http_code}\n" -X POST https://api.sendgrid.com/v3/mail/send \
  -H "Authorization: Bearer $SENDGRID_API_KEY" -H "Content-Type: application/json" \
  -d "{\"personalizations\":[{\"to\":[{\"email\":\"$ME\"}]}],\"from\":{\"email\":\"$FROM\"},
       \"subject\":\"Capstone: unsubscribe me\",\"asm\":{\"group_id\":$GROUP},
       \"content\":[{\"type\":\"text/html\",\"value\":\"<p>Leave the group: <a href=\\\"<%asm_group_unsubscribe_raw_url%>\\\">unsubscribe</a></p>\"}]}"
```

3. In **Show original**, look for `List-Unsubscribe` and `List-Unsubscribe-Post`. Chapter 11 explains what to do if they're missing.
4. Click the unsubscribe link. A `group_unsubscribe` event with `asm_group_id` arrives at your bin.
5. Run the same command again. This time the bin gets **`dropped`** with the reason **Group Unsubscribe**. The 202 didn't change, which is why you watch events, not response codes.
6. Clean up: remove yourself from the group under **Suppressions → Group Unsubscribes**, disable the webhook, and delete the capstone key.

:::checklist Checkpoint: suppression
- [ ] group_unsubscribe arrived with your group ID
- [ ] The second send returned 202 and was then dropped
- [ ] You removed the suppression, the webhook and the key
:::

:::nugget What the capstone shows
Every step returned 202, including the one SendGrid never delivered. The response code tells you SendGrid accepted the request; only events tell you what happened next. A production integration stores the `X-Message-Id`, receives the webhook, and makes decisions on events.
:::

## Final exam

Twelve questions across the whole book. Aim for 10 or more correct before you lead a customer session.

:::exam
MC: A customer's dashboard shows 99% delivered. What does "delivered" mean?
- [ ] It reached the inbox
- [x] The receiving server accepted it with a 250
- [ ] The recipient opened it
- [ ] SendGrid accepted the API request
EXPLAIN: The provider can still file it in spam. SendGrid's acceptance is the 202 and the processed event.
REF: 1

MC: Which list keeps a record but doesn't stop future sends?
- [ ] Bounces
- [ ] Invalid Emails
- [x] Blocks
- [ ] Spam Reports
EXPLAIN: Blocks repeat until the cause (reputation, content, authentication) is fixed.
REF: 2

MULTI: Which statements about DMARC with SendGrid's automated security are true? Select all that apply.
- [x] DKIM signs with your domain, so it aligns
- [x] The Return-Path is an em subdomain, which aligns only under relaxed SPF alignment
- [ ] SendGrid publishes and manages your DMARC record
- [x] p=none satisfies the Gmail, Yahoo and Microsoft bulk-sender rule
EXPLAIN: SendGrid only suggests a DMARC record; you publish it.
REF: 3

MC: What's the minimum Email API plan for Subusers and a dedicated IP?
- [ ] Trial
- [ ] Essentials
- [x] Pro
- [ ] Premier only
EXPLAIN: Pro includes one dedicated IP, Subusers (up to 15), SSO and 1,000 Teammates.
REF: 4

MC: An EU customer needs data residency. Which setup works?
- [ ] Parent account, EU IP, api.sendgrid.com
- [ ] Global Subuser, EU IP, api.eu.sendgrid.com
- [x] EU Subuser, EU dedicated IP, EU-pinned domain, api.eu.sendgrid.com
- [ ] Any account with the EU checkbox on the domain
EXPLAIN: All pieces are required. EU Subusers can't use Marketing Campaigns, Activity or Validation.
REF: 5

MC: Automated IP warmup on a customer's only IP leaves mail deferred and expiring. Why?
- [ ] Automated warmup doesn't work on Pro
- [x] Overflow goes only to other warm IPs on the account; since June 2025 not to shared IPs
- [ ] The IP needs SEQ eligibility first
- [ ] Warmup requires Marketing Campaigns
EXPLAIN: With no other warm IP, excess mail retries and expires at 72 hours.
REF: 7

FILL: The maximum time ahead you can schedule a v3 Mail Send with send_at is ___ hours.
ANSWER: 72 | seventy-two | seventy two
EXPLAIN: Twilio Email allows 7 days.
REF: 12

MC: Your webhook code verifies signatures and fails on every request. Most likely cause?
- [ ] The public key rotates hourly
- [x] It verifies a parsed and re-serialized body instead of the raw bytes
- [ ] Signing only works with OAuth
- [ ] SendGrid signs only test events
EXPLAIN: The signature covers the timestamp plus the raw body.
REF: 10

MULTI: Which help a password reset reach a user who unsubscribed from your newsletter? Select all that apply.
- [x] Using unsubscribe groups instead of Subscription Tracking
- [x] Sending resets with their own group, or bypass_unsubscribe_management if legally required
- [ ] Adding the user to the Address Allow List for all senders
- [ ] Sending resets from a different IP pool
EXPLAIN: Global unsubscribes stop all mail. IP pools don't affect suppression.
REF: 11

MC: Outlook.com returns 550 5.7.515. What's the fix?
- [ ] Warm the IP more slowly
- [x] Make SPF, DKIM and an aligned DMARC record pass for the sending domain
- [ ] Reduce image size
- [ ] Add a List-Unsubscribe header
EXPLAIN: Microsoft's bulk-sender authentication rejection, enforced since May 5, 2025.
REF: 15

MC: Which tool shows Gmail's real spam complaint rate?
- [ ] SendGrid Spam Reports
- [ ] SEQ's spam metric
- [x] Google Postmaster Tools
- [ ] Microsoft SNDS
EXPLAIN: Gmail doesn't send per-recipient complaints to senders.
REF: 16

MC: Hard bounces spiked to 9% on one day. What do you look at first?
- [ ] DKIM key length
- [x] Which list or source was mailed that day
- [ ] The subject line
- [ ] The time of day
EXPLAIN: Invalid Address bounces come from acquisition: an imported, old or bought list.
REF: 17
:::

## Appendix A: Numbers cheat sheet

| Item | Value |
|---|---|
| Free trial | 60 days, 100 emails/day (since Mar 25, 2025). Twilio Email: 30 days |
| Plans (from) | Essentials $19.95, Pro $89.95, Premier custom; MC Basic $15, Advanced $60 |
| Monthly cap | Essentials and Pro: 10× plan allotment (since Jun 25, 2026) |
| Subusers | Up to 15 (Pro, Premier, MC Advanced); more by ticket |
| Teammates | 1 (Trial, Essentials); 1,000 (Pro and up) |
| API keys | 100 per account; `SG.` prefix, 69 characters |
| Account vetting | Up to 24–72 h; suspended mail queued 72 h |
| Domains | 3,000 authenticated domains and link brandings per user and per Subuser; DNS up to 48 h |
| Automated security | 3 CNAMEs (em return path, s1 and s2 DKIM) |
| SPF | 10 DNS lookups; 512 bytes |
| Dedicated IPs | ≥2 at 250K/month; ~1 per 3–4M/day; 1 self-serve purchase per month |
| IP pools | 100 per user; reverse DNS required |
| Warmup | Manual: 50 → 1M/day in 21 days. Automated: 20 → 19.6M/hour over 41 days. Re-warm after 30 days idle |
| Mail Send | 1,000 recipients/request; 30 MB; 10 categories; custom_args 10,000 bytes; send_at ≤72 h; 10,000 req/s |
| SMTP | smtp.sendgrid.net; 587 / 25 / 2525 / 465; user `apikey`; 5,000 messages per connection |
| Templates | 300 versions per user |
| Scheduling | Cancel ≥10 min before; 10 batches at once; paused batches expire 72 h after send_at |
| Deferral retries | Up to 72 h |
| Event Webhook | ~30 s or 768 KB batches; retries 24 h; HTTPS only (Feb 11, 2026); 1 / 2 / 5 webhooks by plan |
| Unsubscribe groups | 200 per account; 25 on the preferences page; name ≤30 chars |
| Inbound Parse | MX → mx.sendgrid.net (priority 10); 30 MB; dropped after 3 days |
| Validation | Pro and Premier; 7 req/s; bulk ≤1M addresses or 50 MB |
| Activity | 3 / 7 days by plan; 30 with add-on; API 6 req/min |
| Email Logs | 30 days for all |
| SEQ | 1–5; ≥1,000 messages in 30 days plus open tracking; kept 90 days |
| Bulk sender (Gmail, Yahoo, Microsoft) | ~5,000/day per primary domain; permanent |
| Spam rate | Target <0.1%; ceiling 0.3%; 7 clean days to regain Gmail mitigation |
| Unsubscribes | Gmail/Yahoo 2 days; CAN-SPAM and CASL 10 business days |
| SendGrid guidance | Bounces <5%; blocks ≤3% per provider; opens <5% "extremely problematic"; suppress Mailbox Unavailable after 3–5 |
| Content | ≥40% text; 2 sentences per image; Gmail 25 MB, Hotmail 10 MB |
| Twilio Email | 10,000 recipients; 10 MB; ≤7 days scheduling; $0.0013/email; records 7 days |

## Appendix B: Timeline 2023–2026

| Date | Change |
|---|---|
| May 3, 2023 | Multiple Event Webhooks |
| Jun 5, 2023 | TLS 1.0 and 1.1 no longer accepted for mail send |
| Aug 21, 2023 | SEQ API GA |
| Oct 3, 2023 | Gmail and Yahoo announce bulk-sender rules |
| Dec 7, 2023 | Email in Flex GA |
| Feb 1, 2024 | Gmail and Yahoo enforcement begins (deferrals) |
| Mar 4, 2024 | New signups through Twilio login |
| Apr 23, 2024 | EU regional sending (beta) |
| Jun 1, 2024 | One-click unsubscribe deadline; 0.3% mitigation rule |
| Jun 10, 2024 | Engage Premier end of sale |
| Jun 20, 2024 | Marketing Campaigns Integrations and Segment source GA |
| Jul 29, 2024 | Account Status Change webhook |
| Sep 13, 2024 | Configurable sending in the EU GA |
| Sep 2024 | Gmail accepts CMC certificates for BIMI |
| Mar 12, 2025 | Invalid addresses dropped instead of bounced |
| Mar 18, 2025 | Gmail feedback-loop headers enabled |
| Mar 25, 2025 | 60-day trial replaces the free plan for new accounts |
| Mar 31, 2025 | Legacy Marketing Campaigns phased upgrade begins |
| May 5, 2025 | Microsoft Outlook.com rejects non-compliant bulk mail (5.7.515) |
| May 15, 2025 | Segment SendGrid destination "Send Email" GA |
| May 27–28, 2025 | Old free plans retired (60-day grace) |
| Jun 23, 2025 | Automated warmup stops overflowing to shared IPs |
| Jul 15, 2025 | Data Residency (EU) GA; multi-account access |
| Oct 14, 2025 | HTTPS required for new Event Webhooks |
| Nov 4, 2025 | Email Logs |
| Nov 2025 | Gmail escalates to permanent rejections |
| Dec 9, 2025 | Email Activity API limit 6 req/min |
| Dec 15, 2025 | Engage Premier end of life |
| Feb 11, 2026 | All Event Webhooks must be HTTPS |
| May 5, 2026 | Twilio Email GA |
| Jun 25, 2026 | 10× monthly cap on Essentials and Pro |
| Aug 3, 2026 | "Send to Coworker" removed from domain authentication |
| Aug 6, 2026 | Dedicated IPs for Twilio Email |
| Aug 20, 2026 | Email Insights history starts |
| Aug 27, 2026 | Automatic SSL for link branding |
| Nov 5, 2026 | Email Insights GA |
| Nov 12, 2026 | Email Logs filters and text search |

## Appendix C: Conflicts in the docs

Check these before quoting them to a customer.

| Topic | What the docs say |
|---|---|
| Free plan | "Free" plan in the onboarding guide and several pages vs a 60-day trial (upgrade page, support, changelog). The trial is current |
| Free-plan retirement date | May 27 vs May 28, 2025 |
| Activity retention | "30 days by default" (guide) vs 30 days with the add-on (feed page) vs 3 / 7 days by plan (pricing) |
| Message size | 20 MB (API getting started) vs 30 MB (Mail Send overview) |
| Recipients per request | 1,000 total (overview) vs 1,000 personalizations × 1,000 cc/bcc (schema) |
| Template ID | "d- + 62 hex" (docs) vs d- + 32 in practice |
| Signed webhook | Optional (Build milestone) vs Recommended (Monitor milestone) |
| SPF qualifier | `-all` example vs `~all` in generated records and "ends with ~all" |
| DMARC `pct` | 0–100 vs 1–100 on the same page |
| DKIM CNAMEs | Described as "link branding" in bullets vs DKIM in the table on the same page |
| Subdomains | Separate subdomains (Strategy) vs "type only your root domain" (UI) and shared root reputation (rDNS page) |
| Included IP | "Pro 100k or higher" vs "Pro" |
| IP sizing | 1–2 IPs to 3M/day (PDF) vs 1 per 3–4M/day vs "250–500K/day on one IP can defer" |
| Warmup overflow | To shared pools (Twilio Email, older blog) vs not since Jun 23, 2025 (SendGrid) |
| Deferral end state | blocked vs "Bounced - Expired" vs dropped "Expired" |
| Spam report event | `spam report` (enum) vs `spamreport` (payload) |
| `sg_event_id` length | ≤100 vs "can exceed 100" |
| Webhook data residency | Staged in the US (Webhooks API) vs EU (data residency pages) |
| Bypass filters | Suppressions overview table vs Mail Send reference |
| API key naming | "Custom Access" vs "Restricted Access" |
| SMTP ports | 587 only vs 25 / 587 / 2525 / 465 |
| Warned accounts | Can create Subusers (docs) vs can't (support) |
| Gmail SPF/DKIM | "SPF and DKIM at any volume" (Twilio) vs SPF or DKIM, both for bulk (Google) |
| Microsoft code | 550 5.7.15 (Twilio) vs 550 5.7.515 (Microsoft) |
| Microsoft feedback loop | "No FBL" vs JMRP described on the same page |
| Gmail 5.7.40 | On Twilio's page; not in Google's code list |
| Postmaster Tools | IP and domain reputation dashboards listed (Twilio) vs removed in v2 |
| BIMI | `l=` and `a=` swapped, Entrust/DigiCert only, no CMC (SendGrid article) vs the BIMI spec and Gmail |
| Sunset windows | "A few weeks" to 6 months across pages |
| Twilio Email auth and size | API key + secret vs Account SID + Auth Token; 10 MB vs 5 MB |
| Segment SendGrid source | "Single Event URL" vs multiple webhooks since May 2023 |

**Not documented anywhere we found:** the base Activity retention for accounts on older plans; whether Email Logs replaces Email Activity, or Email Insights replaces Deliverability Insights; an EU SMTP hostname; numeric thresholds that trigger account suspension; an end-of-life date for legacy templates, v2 Mail Send or Legacy Marketing Campaigns; Twilio Email support for SMTP, webhooks, inbound or an EU region.

## Appendix D: Source index

**Onboarding guide:** /docs/sendgrid/onboarding/email-api and its four milestones: /email-foundations, /evaluate-and-plan-your-strategy, /build-and-test-your-application, /monitor-and-optimize; the Generic IP Warmup Schedule PDF

**Account and settings:** /docs/sendgrid/ui/account-and-settings (subusers, teammates, teammate-permissions, api-keys, two-factor-authentication, upgrading-your-plan, dedicated-ip-addresses, ip-pools, how-to-set-up-domain-authentication, how-to-set-up-link-branding, how-to-set-up-reverse-dns, dkim-records, tracking, mail, alerts, sso, ip-access-management, account-under-review); /docs/sendgrid/data-residency (overview, faq, migrate-subusers)

**Sending:** /docs/sendgrid/api-reference/mail-send, /for-developers/sending-email (api-getting-started, web-api-vs-smtp, getting-started-smtp, integrating-with-the-smtp-api, building-an-x-smtpapi-header, sandbox-mode, categories, unique-arguments, using-handlebars, automating-subusers, stopping-a-scheduled-send), /ui/sending-email (how-to-send-an-email-with-dynamic-templates, sender-verification, dmarc, verify-sender-with-spf, index-suppressions, global-unsubscribes, group-unsubscribes, create-and-manage-unsubscribe-groups, list-unsubscribe, subscription-tracking, bounces, blocks, email-testing, editor), /api-reference (api-keys, api-key-permissions, cancel-scheduled-sends, ip-warmup, reverse-dns, domain-authentication)

**Events and data:** /docs/sendgrid/for-developers/tracking-events (event, getting-started-event-webhook, getting-started-event-webhook-security-features, twilio-sendgrid-event-webhook-overview, understanding-apple-mail-privacy-protection-and-open-events), /api-reference/webhooks, /api-reference/email-activity, /api-reference/email-logs, /ui/analytics-and-reporting (email-activity-feed, stats-overview, deliverability-insights, email-insights, bounce-and-block-classifications, interpreting-expert-insights), /api-reference/sendgrid-engagement-quality-api, /for-developers/parsing-email (inbound-email, setting-up-the-inbound-parse-webhook, securing-your-parse-webhooks), /ui/managing-contacts/email-address-validation

**Deliverability:** /docs/sendgrid/concepts (reputation/warm-up-ip-addresses, reputation/establish-maintain-reputation, deliverability/deferrals, inbox-provider-insights and its google, yahoo, microsoft and apple pages), /for-developers/sending-email/smtp-errors-and-troubleshooting, /glossary (affirmative-consent, spf, spam-traps, can-spam, casl, gdpr, email-reputation-score, expired, x-message-id)

**Marketing Campaigns:** /docs/sendgrid/ui/managing-contacts (create-and-manage-contacts, custom-fields, segmenting-your-contacts), /ui/sending-email (how-to-send-email-with-marketing-campaigns, getting-started-with-automation), /ui/integrations/segment

**Twilio Email and integrations:** /docs/email (overview, api/getting-started, api/reference/mail-send-resource, api/errors, security/domains); /docs/verify/email; /docs/flex/admin-guide/setup/email; /docs/studio/widget-library; /docs/segment/connections/destinations/catalog/actions-sendgrid and actions-sendgrid-audiences; /docs/segment/connections/sources/catalog/cloud-apps/sendgrid

**Pricing and Help Center:** twilio.com/en-us/products/email-api/pricing, /marketing-campaigns/pricing, /email-api/twilio-pricing; support.sendgrid.com articles on the 60-day trial, overage rates, maximum credits, account review states, unable to upgrade, shared IP pools, automated IP warmup, rDNS troubleshooting, List-Unsubscribe headers, SSL for click tracking, custom return path, BIMI, deferrals, Gmail spam complaints, content filtering, SURBL suspensions, prohibited content, opt-in requirements, exposed API keys, account takeover, contacting service providers

**Mailbox providers and regulators:** support.google.com/a/answer/81126 and /mail/answer/14229414; senders.yahooinc.com/best-practices; Microsoft's Outlook high-volume sender post (Apr 2, 2025, updated Apr 29); FTC CAN-SPAM compliance guide; CRTC CASL guidance

**Changelog and blog (2023–2026):** free plan changes, EU data residency (three stages), automated warmup overflow, HTTPS webhooks, Email Logs, Email Insights, Email Activity rate limit, invalid-address drops, Gmail feedback-loop headers, SSL for branded links, Send to Coworker removal, Twilio Email GA and dedicated IPs, SEQ, Account Status Change webhook, Engage Premier end of sale and end of life, Segment SendGrid destination GA, Gmail and Yahoo requirements FAQ, Twilio–Valimail partnership
