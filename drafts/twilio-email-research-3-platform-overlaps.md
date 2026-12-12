# Report: Twilio Email across the Twilio platform, SendGrid and Segment overlaps

Research notes for the Twilio Email onboarding booklet (dated 2026-12-11).
Scope rule: Twilio Email = the Twilio-native email channel in the new Twilio Console, API host `comms.twilio.com`. SendGrid and Segment are covered only where they overlap with Twilio Email.

Legend used throughout:
- **[VERIFIED]** = stated in a Twilio doc page, changelog or press release I read for these notes (source and date given).
- **[BETA]** = private or public beta, subject to change, not covered by SLA.
- **[CONFLICT]** = two Twilio sources disagree. Both versions are quoted.
- **[NOT DOCUMENTED]** = I found no doc stating it either way. Do not present it as fact in the booklet.
- **[INFERENCE]** = my reading of several docs. Label it as such if used.

Doc dates are the `dateModified` value from the raw `.md` version of each twilio.com/docs page, fetched 2026-12-11.

---

## 0. One-screen summary

| Area | Works with Twilio Email? | How | Since / status |
|---|---|---|---|
| New Twilio Console | Yes. Email lives only here | Communications > Email (Domains, Settings); Monitor > Logs > Email; Monitor > Insights > Email | Console GA and Email GA both 2026-05-05 (changelog) |
| Email API | Yes (the core) | `POST https://comms.twilio.com/v1/Emails`, `GET /v1/Emails`, `GET /v1/Emails/{emailId}`, `GET /v1/Emails/Operations[/{operationId}]` | GA 2026-05-05 |
| Bulk Messaging `/v1/Messages` | Shares host, Operations model, Liquid and Profile recipients. **Does not send email** | Channel enum on `/v1/Messages` is `PHONE`/`WHATSAPP` (sender channel `SMS`/`RCS`/`WHATSAPP`) | Bulk Messaging private beta 2025-12-01. Current GA status not confirmed |
| Twilio Cohorts, now **Twilio Audiences** | Yes, `audienceId`/`audienceSnapshotId` as the only `to` entry, on `comms.twilio.com/preview/Emails` | `/docs/cohorts` 308-redirects to `/docs/audiences` | **[BETA]** Private Beta announced 2026-10-14 as "Cohorts". Docs renamed "Audiences" by 2026-12-09 |
| Conversation Memory profiles as recipients | Yes, `to[]` item `{profileId, memoryStoreId, variables}` | Profile traits via `${...}` expressions | In the Email resource reference (dated 2026-06-05). Memory GA 2026-05-05/06 |
| Conversation Orchestrator | **No** email channel | Channels: Voice, SMS, RCS, WhatsApp, Chat (classic bridge) | Orchestrator GA 2026-05-05 |
| Conversation Intelligence | **No**. Email is listed as "Not yet available" | Cross-channel support table | Page dated 2026-10-02 |
| Agent Connect (TAC) | **No** email channel | TAC channels: voice, sms, whatsapp, rcs, chat | Page dated 2026-05-05 |
| Event Streams | **No email event types** in the catalog | The catalog has no Email product. `com.twilio.comms-api.*` events are documented only for Bulk Messaging | Catalog dated 2026-11-04 |
| Data Destinations | **No** email events eligible | Messaging, Voice and Voice Insights only | **[BETA]** Private Beta 2026-11-04 |
| Monitor / Insights | Yes | Email Logs (30 days), Email Insights (13-month target, data from 2026-08-20) | Insights GA 2026-11-05. New Logs filters 2026-11-12 |
| Workbench Debugger / Alarms | **[NOT DOCUMENTED]** for email | — | — |
| Studio | No email widget | Only indirect, through HTTP Request or Run Function **[INFERENCE]**. The Profiles widgets share Memory stores | — |
| Functions | No documented Twilio Email helper | Could call `comms.twilio.com` with the `twilio-comms` SDK **[INFERENCE]** | — |
| TaskRouter / Flex | Flex email runs on an **auto-provisioned SendGrid account**, not Twilio Email | Flex > Channels > Email > Enable email | Flex email page dated 2026-07-17 |
| Verify email channel | Requires a **SendGrid** email integration (SG. key + Dynamic Template). Twilio Email is not an option | Legacy Console > Settings > Email Integration | Verify email page dated 2026-10-08 |
| Segment | There is **no Twilio Email destination**. The link is Segment > Conversation Memory > `profileId` recipients | Unify > Conversation Memory Sync, or the Conversation Memory (Actions) destination | Memory integration pages dated 2026-09-25 |
| Pricing | $0.0013 per email, pay-as-you-go, on the Twilio invoice | 30-day trial with 100 free emails per day | Pricing page says "current as of October 2026" (the search index copy said August 2026) |

---

## 1. The new Twilio platform around Twilio Email

### 1.1 Launch timeline (exact dates)

| Date | Event | Source |
|---|---|---|
| 2023-12-12 | Product Switcher. Twilio users can sign up for SendGrid and Segment with their Twilio login | changelog `twilio-users-can-now-sign-up-for-sendgrid-and-segment-using-thei` |
| 2024-07-18 | Unified Login available to existing SendGrid users (link SendGrid credentials to a Twilio user) | changelog `single-login-existing-sendgrid-users` |
| 2025-05-26 / 2025-06-04 | Engage Premier EOL announced, effective 2025-12-15 | changelog (two entries) |
| 2025-12-01 | Bulk Messaging API on the Communications API: Private Beta (SMS, RCS, WhatsApp) | changelog `bulk-messaging-on-the-communications-api---private-beta` |
| Jan 2026 | Next-gen platform capabilities available to private beta customers ("since January, 2026") | press release 2026-05-06 |
| **2026-05-05** | **Twilio Email GA** (changelog) | changelog `twilio-email-ga` |
| **2026-05-05** | **New Twilio Console GA**, opt-in | changelog `new-twilio-console-is-now-generally-available` |
| 2026-05-05 | Conversation Orchestrator GA | changelog `conversation-orchestrator-is-now-generally-available` |
| **2026-05-06** | Press release "Twilio's Next Generation Platform: An Infrastructure Layer for Every Conversation in the Agentic Era" (SIGNAL SF, May 6-7). Memory, Orchestrator, Intelligence and Agent Connect GA. Twilio Email (GA) announced | press release |
| 2026-08-06 | Dedicated IPs and IP Management for Twilio Email (41-day warm-up, pools, subaccount assignment) | changelog `dedicated-ips` |
| 2026-08-06 | SIGNAL São Paulo press release repeats the four platform products | press release `signal2026-sao-paulo` |
| 2026-08-20 | Email Insights history start date | docs `/docs/email/insights` |
| **2026-10-14** | **Twilio Cohorts Private Beta**. "Pass a single CohortID" to the Email API or Bulk Messaging API | changelog `twilio-cohorts-for-native-list-building-and-bulk-messaging` |
| 2026-10-15 | Webhook Configuration API GA (platform-wide outbound webhook auth). Console UI "later this year" | changelog |
| 2026-11-04 | Twilio Data Destinations Private Beta (18 connectors) | changelog `data-destinations-private-beta` |
| **2026-11-05** | **Email Insights GA**, "in both the Twilio Console and the SendGrid Console" | changelog `email-insights-is-now-generally-available` |
| 2026-11-10 | Up to 5 dedicated IPs; overflow and fallback at account and subaccount level; shared-pool fallback limit 1M per month | changelog `multiple-ip-purchase-and-ip-overflow-logic` |
| **2026-11-12** | New Email Logs filters and text search, "in both the Twilio Console and the Twilio SendGrid Console" | changelog `email-logs-new-filters-and-text-search` |
| 2026-12-09 | Audiences docs (formerly Cohorts) last modified | docs `/docs/audiences` |

**[CONFLICT] GA date: 05-05 or 05-06.** The changelog dates Twilio Email GA and Console GA to **May 5, 2026**. The press release and the SIGNAL blog are dated **May 6, 2026** and say "Generally available today". Booklet wording: "GA on May 5, 2026 (changelog), announced at SIGNAL on May 6, 2026."

**[CONFLICT] Console rollout.** The changelog (05-05) says "Customers can opt-in to the new Twilio Console starting today... self-service opt-in." The SIGNAL blog (05-06) says "Over the coming months, we'll roll out this new Console experience to customers automatically. You can also opt in to gain early access." Both can be true (opt-in now, automatic later). No completion date for the automatic migration is documented.

### 1.2 What the press release actually says about Twilio Email (verbatim, 2026-05-06)

> "Twilio Email (General Availability): Available in the new Twilio Console, Twilio Email is a streamlined, developer-friendly email capability built on SendGrid technology. Twilio Email is designed for teams adding email to existing cross-channel workflows, and allows customers to add high-deliverability, scalable email to applications without the overhead of juggling separate tools and vendors. Twilio Email does not replace Twilio SendGrid, which remains as a leading email platform for high-volume transactional and marketing emails."

Points worth highlighting in the booklet:
- "built on SendGrid technology". The pricing FAQ says the same: "built off the same powerful email infrastructure as Twilio SendGrid, but these are two separate tools for different purposes."
- "does not replace Twilio SendGrid".
- Email is **not** named among the four next-gen platform products (Memory, Orchestrator, Intelligence, Agent Connect). It sits under "An Expansion of Trusted Channels and Partners."

### 1.3 New Twilio Console (GA 2026-05-05)

Changelog feature list: redesigned UI, unified sender onboarding (Numbers & Senders), **Workbench** (developer hub with Overview, Debugger and Alarms tabs), **Twilio Console Assistant** (public beta), and a consolidated billing experience.

- Console URL used by the Email docs: `https://1console.twilio.com`. The docs also call it "OneConsole" or "1Console" (HIPAA page, Help Center). The legacy Console is still separate.
- The Product Switcher at the bottom of the left rail opens: Twilio Console, Twilio Segment, Twilio SendGrid, Legacy Twilio Console. Source: `/docs/sendgrid/ui/account-and-settings/twilio-login-overview`, dated 2026-10-06.
- "Explore Products" offers built-in trials. The blog names Twilio Email as an example: "test out new channels like Twilio Email".
- **Twilio Email is effectively new-Console-only.** The press release says "Available in the new Twilio Console". The pricing FAQ says "embedded in the new Twilio Console". All Email docs link to `1console.twilio.com`. **[NOT DOCUMENTED]**: any Twilio Email UI in the legacy Console.
- Workbench docs: "Twilio Workbench appears in the Twilio Console, not the legacy Twilio Console." Workbench quick actions do not include Email (Home, Messaging, Buy a Number, Phone Numbers, Messaging Logs, API Keys, Debugger, Usage, Docs).

Console paths for Twilio Email (from the Email docs):

| Task | Console path | Doc (dateModified) |
|---|---|---|
| First-run entry | Console home > **Email** > **Try out Email** > Set up domain authentication | `/docs/email/security/domains` (2026-09-25) |
| Domain authentication | **Communications > Email > Domains** > Create authenticated domain | same |
| Settings (Event, IP Addresses, Address Allow List tabs) | **Communications > Email > Settings** | `/docs/email/settings` (2026-12-10) |
| Email Logs | **Monitor > Logs > Email** | `/docs/email/logs` (2026-11-05) |
| Email Insights | **Monitor > Insights > Email** | `/docs/email/insights` (2026-11-05) |
| Suppressions (Blocks, Bounces, Global Unsubscribes, ...) | Email > Suppressions (exact rail path not stated in the page body) | `/docs/email/suppressions` (2026-07-17) |
| API keys | **Builder tools > API Key & creds > API Keys & auth tokens** | `/docs/global-infrastructure/managing-regional-resources-in-console` |
| Subaccounts | **Settings > Account settings > Subaccount management** | `/docs/usage/how-do-i` |
| Usage | **Billing & Usage > Account usage** | same |

### 1.4 Communications API on `comms.twilio.com`

**Twilio Email endpoints (v1)**, from the Email resource reference (2026-06-05) and the Email Operation resource (2026-05-06):
- `POST https://comms.twilio.com/v1/Emails`: send. Returns `202 Accepted` with `operationId` and `operationLocation`.
- `GET https://comms.twilio.com/v1/Emails`: list. Supports `pageToken` and `pageSize` (1–1,000, default 50) and the tag filter `?tags=key1:value1;key2:value2;` (AND match).
- `GET https://comms.twilio.com/v1/Emails/{emailId}`: fetch. ID pattern `comms_email_...`.
- `GET https://comms.twilio.com/v1/Emails/Operations` and `/v1/Emails/Operations/{operationId}`: operation tracking. ID pattern `comms_operation_...`.
- Operation status: `SCHEDULED | PROCESSING | COMPLETED | CANCELED`.
- Operation `stats`: `total, recipients, attempts, queued, sent, scheduled, delivered, opened, undelivered, failed, canceled`.
- Email status: `SCHEDULED, QUEUED, SENT, DELIVERED, UNDELIVERED, OPENED, FAILED, CANCELED, INBOUND`.
- Retention: "Twilio Email retains data for seven days after creation." This applies to the API resource. Console Email Logs keep 30 days.
- The Operation schema mentions "`GET /Emails/{emailId}/Receipts`" for multi-recipient emails. **[NOT DOCUMENTED]** as its own endpoint in the reference.
- `CANCELED` exists as a status, but **[NOT DOCUMENTED]**: a cancel endpoint for Twilio Email.
- `INBOUND` status: "received by Twilio from an external source". **[NOT DOCUMENTED]**: any inbound email setup (no MX or Inbound Parse equivalent in the Email docs).

**Request body (`SendEmailsRequest`)**: required `from`, `to`, `content`.
- `from`: `{address, name}`.
- `to`: 1–10,000 items. Each item is one of:
  - `SendEmailsAddressRecipient`: `{address (required), name, variables}`.
  - `SendEmailsProfileRecipient`: `{profileId (required, ^mem_profile_...), memoryStoreId (required, ^mem_store_...), variables}`.
- `content`: `subject` and `html` required, `text` optional (auto-generated from HTML if omitted), plus `attachments[] {filename, contentType, content (base64), cid}` and custom headers.
- `schedule.sendAt`: array of RFC 3339 strings. Only the first value is used. At most 7 days ahead.
- `tags`: up to 10 pairs, key ≤128 characters, value ≤256 characters. Can be Liquid-templated.
- `ipPoolName`: 2–64 characters. Can be Liquid-templated. Only for accounts with dedicated IPs.
- Limits: whole request ≤10 MB, ≤10,000 recipients, no Unicode in `from`.
- Liquid (LiquidJS) works in `subject`, `text` and `html`.
- Auth: HTTP Basic with API key SID and secret (recommended), or Account SID and Auth Token.
- SDK naming in the reference samples: TS `import { TwilioClient } from "twilio-comms"` (constructor `{accountId, authToken}`), Python `from twilio_comms import TwilioComms`, Java `com.twilio.sdk.TwilioComms`, PHP `Twilio\Comms\TwilioComms`. These are **separate from the classic `twilio` helper libraries** (flag for the booklet).
- The `RelatedResource.name` enum on Email metadata is shared across the Comms API: `EMAIL, MESSAGE, PUSH_NOTIFICATION, SESSION, MEDIA, SENDER, SENDER_POOL, OPERATION, ENGAGEMENT, CREDENTIAL, PUSH_NOTIFICATION_APP, PUSH_NOTIFICATION_USER, DEVICE_REGISTRATION`. This hints at a broader Comms API surface (push, sessions). **[NOT DOCUMENTED]** for email use.

**Bulk Messaging `/v1/Messages` and how it relates to Email**:
- Same host and pattern: `POST https://comms.twilio.com/v1/Messages` returns `202`, then `GET /v1/Messages/Operations/{operationId}`. Up to 10,000 recipients. Liquid personalization. A Profile recipient (`profileId` + `memoryStoreId`) is supported there too.
- **The Bulk Messaging channel enum is `PHONE` and `WHATSAPP`.** The sender channel is `SMS | RCS | WHATSAPP`. **No `EMAIL` channel** on `/v1/Messages` (Messages resource reference, dated 2026-08-13). Email always goes through `/v1/Emails`.
- **[CONFLICT]** The Cohorts changelog (2026-10-14) says "...the Twilio Email API or the Twilio Bulk Messaging API (supporting Email, SMS/MMS, RCS, and WhatsApp)". The Bulk Messaging reference does not support Email (or MMS as a distinct channel). Read the changelog as covering the two APIs together.
- Twilio Email GA changelog: "Coordinating email alongside other Twilio-powered actions such as the Bulk Messaging API has never been easier." The docs show no single request that sends to both email and SMS. The Bulk Messaging `SendMessagesConnectedAddressRecipient` (a list of addresses, "Twilio will pick the best one... retry across channels") covers phone and WhatsApp only.

### 1.5 Twilio Cohorts, renamed Twilio Audiences [BETA]

- Changelog **2026-10-14** "Twilio Cohorts for Native List Building and Bulk Messaging": Private Beta. "Pass a single CohortID when triggering a send with the Twilio Email API or the Twilio Bulk Messaging API." Access is by request form.
- **Rename:** `https://www.twilio.com/docs/cohorts` returns **HTTP 308 to `/docs/audiences`**. The docs now say "Twilio Audiences" (dated 2026-12-09). No changelog entry announces the rename **[NOT DOCUMENTED]**. Note for Segment readers: "Twilio Audiences" is not Segment Engage Audiences.
- Still **Private Beta**. "Not a HIPAA Eligible Service or PCI compliant." No SLA. Access through an Airtable form.
- Audiences API host: `https://audiences.twilio.com/preview/Audiences`, `/preview/AudienceSnapshots`, `/preview/AudienceOperations/...`. An Audience has `storeId` (a Memory Store `mem_store_...`) and `criteria` (a CEL expression, for example `profile.trait.Account.status == "active"`).
- **There is no field called `CohortID`.** The send uses `audienceId` (`aud_audience_...`, membership resolved at send time) or `audienceSnapshotId` (`aud_snapshot_...`, frozen list). That entry must be the **only** entry in `to`. Mixing it with other recipients returns `400`. The 10,000 cap applies to the array length, not to audience size.
- Email example in `/docs/audiences/bulk-messaging-and-email` (2026-12-09) uses **`POST https://comms.twilio.com/preview/Emails`** with `to: [{audienceId, variables: {firstName: "${profile.trait.Contact.firstName}"}}]`.
- **[CONFLICT] API version.** The Audiences guide uses `comms.twilio.com/preview/Emails` and `/preview/Messages`. The Bulk Messaging "Send a Message to an Audience" page (same date) uses `comms.twilio.com/v1/Messages`. The Email `v1` reference (2026-06-05) has no `audienceId` recipient type. For email, treat audience sends as **preview-only**.
- Personalization limits (Bulk Messaging Audiences page): each `${...}` ≤500 characters, at most one `${...}` per `variables` value, at most 25 distinct expressions per recipient. A missing trait key fails that recipient, and the Liquid `default` filter does **not** cover it. Use `has(...)` in the criteria instead. There is no automatic retry or partial-retry endpoint.
- Prerequisites listed: "access to Twilio Audiences, Bulk Messaging, and Email", API key and secret, a connected profile store.

### 1.6 Conversation Memory profiles as email recipients

- Email resource reference (2026-06-05): `SendEmailsProfileRecipient` is "Specify a recipient by their Twilio `Profile` identified by ID & Memory Store ID". Fields: `profileId` (`mem_profile_...`) and `memoryStoreId` (`mem_store_...`), both required, plus `variables`.
- Content description: "When targeting `Profile` recipients, you may specify `variables` with values that reference stored traits, on the `Profile` -- for example: `${Twilio.Profile.dateLastPurchase}` `${Twilio.Profile.firstName}` or `${Twilio.Profile.myCustomField}`."
- **[CONFLICT] Expression syntax.** The newer Audiences and Bulk Messaging docs (2026-12-09) use `${profile.trait.<Group>.<field>}` (for example `${profile.trait.Contact.firstName}`) and `${profile.address.email}`, with Memory trait groups (`Contact.$.email` style keys). The `${Twilio.Profile.*}` form appears only in the older Email reference. Confirm with the product team before printing either form. Recommendation: show `${profile.trait.Contact.firstName}` and mark it as the latest documented form.
- **[NOT DOCUMENTED]**: what happens when a profile has no email identifier. **[NOT DOCUMENTED]**: which identifier wins when a profile has several emails.
- Memory itself: GA 2026-05-05/06. Identity Resolution page (2026-07-17): "When a customer contacts you through any channel — Voice, SMS, WhatsApp, or Email — Conversation Memory determines who that customer is." `email` is a default identifier (normalized to lowercase, priority 2). The page recommends "proactive hydration" (pre-load profiles with user_id, phone and email linked) so an email contact resolves to the same profile.
- **[CONFLICT, implied]** Memory lists Email as a contact channel, but Orchestrator (the documented capture path into Memory) does not capture email (see 1.7). Today, email identity reaches Memory through profile upload (API, Segment sync, Studio profile widgets) or Orchestrator **active API ingestion** ("Ingest communications from non-supported channels"). It does not arrive through passive email capture.

### 1.7 Conversation Orchestrator, Intelligence, Agent Connect: email status

| Product | Email support | Evidence (date) |
|---|---|---|
| Conversation Orchestrator | **Not a supported channel.** "Conversation Orchestrator supports voice, SMS, RCS, and WhatsApp channels. You can also bring Chat traffic in through the Conversations API (classic) bridge." | `/docs/conversations/orchestrator/concepts/channels` (2026-05-05). GA changelog 2026-05-05 lists Voice, SMS, WhatsApp, RCS, Chat |
| Orchestrator workaround | Active (API) ingestion: "Ingest communications from non-supported channels" | Intelligence cross-channel page (2026-10-02) **[INFERENCE: could carry email content you post yourself. No email example exists]** |
| Conversation Intelligence | "Email: ⏳ Not yet available" (also Video, Voice-Conference) | `/docs/conversations/intelligence/cross-channel-support` (2026-10-02) |
| Agent Connect (TAC) | Channels: Voice, SMS, WhatsApp, RCS, Chat. `ConversationSession.channel` ∈ `"voice"`, `"sms"`, `"whatsapp"`, `"rcs"`, `"chat"` | `/docs/conversations/agent-connect/channels` (2026-05-05) |
| Conversations layer prerequisite | "You should have at least one channel (Voice, SMS, WhatsApp, RCS, or Chat) deployed in production before adding Conversation Intelligence, Memory, or Orchestrator." Email is not listed | `/docs/conversations` (2026-11-13) |

Booklet message: **Twilio Email is not part of the Conversations layer today.** It connects to the platform through **Memory profiles** (recipients) and **Audiences** (beta), not through Orchestrator, Intelligence or TAC.

### 1.8 Event Streams, Data Destinations, webhooks

- Event Types catalog (`/docs/events/event-types-overview`, 2026-11-04): products listed are A2P, Conference Insights, Conversations, Engagement Intelligence, Errors, IAM, IoT, Link Shortening, Lookup, Messaging, Notify, Studio, TaskRouter, Toll Free, Verify, Video Insights, Voice, Voice Insights. **No Email product.** The "Brand Registration ... Email" entries are A2P events, not email delivery.
- Bulk Messaging events (`/docs/bulk-messaging/events`, 2026-08-13): `com.twilio.comms-api.operation.processing|completed|scheduled` and `com.twilio.comms-api.message.queued|sent|failed|delivered|undelivered|read|inbound-received`. Message event `channel` values are `sms`, `whatsapp`, `rcs`. **[NOT DOCUMENTED]**: whether the `comms-api.operation.*` events also fire for `/v1/Emails` operations. **[NOT DOCUMENTED]**: any `comms-api.email.*` events.
- **Twilio Email has no documented delivery webhook** (no Event Webhook equivalent). The documented ways to observe email are: poll `/v1/Emails/Operations/{id}` and `/v1/Emails/{id}`, Console Email Logs, Console Email Insights, plus **Forward Bounce / Forward Spam** to a mailbox (Settings > Event tab). The Settings "Event" tab is email forwarding, not webhooks.
- Data Destinations **[BETA]** (Private Beta 2026-11-04; Segment destination page 2026-11-04): eligible events are Messaging, Voice and Voice Insights. "No other event types are currently eligible". Email events cannot be streamed to Segment, Snowflake and so on through this path.
- Webhook Configuration API GA (2026-10-15) is platform-wide. **[NOT DOCUMENTED]** whether it applies to anything in Twilio Email, which has no outbound webhooks to configure.

### 1.9 Monitor / Insights / Logs

- **Email Logs**: Console **Monitor > Logs > Email**. Search by recipient (starts-with). Filters: Date Range (3/7/30 days or custom), Timezone, Subject (Starts with / Contains), Status (Delivered, Processed, Deferred, Bounced, Dropped, Blocked), Response, From Email, Message ID, Outbound IP, Category, Event (Processed, Deferred, Delivered, Bounce, Dropped, Open, Click, Spam Report, Unsubscribe, Group Unsubscribe, Group Resubscribe), API Key ID. New filters and text search shipped 2026-11-12.
- **Email Insights**: Console **Monitor > Insights > Email**. Tabs: Overview, Delivery Errors, Audience Health. Included at no extra cost. Events are grouped by **send date**. History starts **2026-08-20**, with a design target of 13 months. All times are UTC. **View Logs** deep-links into Email Logs while the messages are inside log retention.
- Insights filters in the Twilio Email doc include **Template, Single send, Marketing campaign, Unsubscribe group, Category**. These are SendGrid concepts the Twilio Email API does not expose (no template IDs, ASM groups or campaigns in `/v1/Emails`). **[INFERENCE]**: the dashboard is shared SendGrid UI. For a pure Twilio Email account these filters will probably be empty.
- Event vocabulary mismatch: the Email API status set is `QUEUED/SENT/DELIVERED/UNDELIVERED/OPENED/FAILED...`, but Logs and Insights use SendGrid events `Processed/Deferred/Delivered/Bounce/Dropped/Blocked/Open/Click/Spam Report`. **[NOT DOCUMENTED]**: an official mapping between the two. Booklet should show both and not invent a mapping.
- **Email Insights has no public API** (SendGrid Insights doc: "available in the console only, with no public API... keep using the Stats APIs"). For Twilio Email there is also **no documented Stats API**.
- The Email Logs changelog says "The new filters and search also work in the Email Logs API". That API is SendGrid's `GET https://api.sendgrid.com/v3/logs/...` (SG. key). **[NOT DOCUMENTED]**: a Twilio Email (`comms.twilio.com`) Email Logs API.
- Workbench Debugger / Alarms: **[NOT DOCUMENTED]** for email. The Email "Status codes and errors" page lists only HTTP codes (202, 400, 404, 429, 500, 503) and no Twilio numeric error codes.

### 1.10 Studio

- Widget library (2026-10-05): Trigger, Split Based On, Set Variables, Say/Play, Gather, Connect Call To, Make Outgoing Call, Record Voicemail, Call Recording, Enqueue Call, Capture Payments, Fork Stream, Connect Virtual Agent, Send Message, Send & Wait For Reply, Run Function, HTTP Request, TwiML Redirect, Send to Flex. **No email widget.**
- **Profiles widgets**: Resolve Profile (2026-10-16) and Create or Update Profile (2026-09-24) read and write "Twilio Profiles" in a Profile Store (`/docs/conversations/memory/memory-stores`). They can resolve by email address. Not HIPAA or PCI eligible. Not in IE1.
- **[INFERENCE]** Pattern: Resolve Profile gives a profile ID, then an HTTP Request widget calls `POST comms.twilio.com/v1/Emails` with a `{profileId, memoryStoreId}` recipient. Not documented as a recipe. Studio's HTTP Request auth handling for Twilio APIs is not covered in the Email docs.

### 1.11 Functions (Serverless)

- **[NOT DOCUMENTED]**: a Twilio Email sample in Functions. The classic `context.getTwilioClient()` helper is the `twilio` library, and the Email samples use a separate `twilio-comms` package. **[INFERENCE]** You would add `twilio-comms` as a Functions dependency, or call the REST endpoint with Basic auth.
- The Twilio CLI `twilio email:send` and `twilio email:set` commands use **SendGrid** (`SENDGRID_API_KEY` env var, `/docs/twilio-cli/examples/send-email-sendgrid`). There is no CLI command for Twilio Email.

### 1.12 TaskRouter / Flex

- Flex email (`/docs/flex/admin-guide/setup/email`, 2026-07-17): "Flex relies on Twilio SendGrid for sending and receiving email. When you set up email as a channel in Flex, Twilio automatically sets up a SendGrid account for you."
- Enable: **Flex > Channels > Email > Enable email** (`enable-email-in-flex`, dated 2025-09-25). One auto-provisioned SendGrid account per Flex account. Twilio recommends not using it for other production use. Unlinking requires Support. Deleting Flex deletes it. Requires Flex UI ≥ 2.5.0. Email in Flex is **not HIPAA eligible**. Flex plans may include an email quota with per-email overage.
- **[NOT DOCUMENTED]**: any way to use Twilio Email (`comms.twilio.com`) as the Flex email transport.
- TaskRouter: no email-specific integration. Flex email tasks are routed by TaskRouter as usual. Nothing ties TaskRouter to Twilio Email.

### 1.13 Verify email channel

- `/docs/verify/email` (2026-10-08): "Send Email Verifications with Verify and Twilio SendGrid". Steps: "Log in to the **legacy Twilio Console**. Go to **Settings > Email Integration**." Required fields: Integration name, From address (verified in SendGrid), From name, **SendGrid API key** (`SG.xxxxxxxx.yyyyyyyy`, 69 characters), **Template ID** (SendGrid Dynamic Template). Then attach it to a Verify Service on the Email tab (one integration per service, reusable across services).
- Error 60217 "Add an email integration before using the Email channel... Create a SendGrid email integration". Error 60428 "Verify email requires a SendGrid integration".
- Usage category `authy-outbound-email` ("Authy one-time tokens requested to be delivered via email") is billed separately.
- **Twilio Email cannot be used as the Verify email transport (not documented).** Setup still sits in the **legacy** Console.

---

## 2. Overlap with SendGrid

### 2.1 Positioning (official wording)
- Press release (2026-05-06): "built on SendGrid technology... does not replace Twilio SendGrid".
- Pricing FAQ: "Twilio Email is built off the same powerful email infrastructure as Twilio SendGrid, but these are two separate tools for different purposes. Twilio Email is embedded in the new Twilio Console and is designed for teams that are adding email to existing cross-channel workflows... Twilio SendGrid remains as a leading email platform for high-volume transactional and marketing emails."
- Pricing FAQ "features": "send and track **transactional** emails directly from the Twilio Console". The docs home page says "transactional and marketing email". **[CONFLICT, mild]** Positioning is transactional-first. Marketing tooling (templates, contacts, campaigns) is not part of Twilio Email.

### 2.2 Evidence of shared infrastructure
- **DNS records point to SendGrid.** Twilio Email domain authentication (`/docs/email/security/domains`, 2026-09-25) creates `CNAME <custom-return-path> → <subdomain>.sendgrid.net`, `CNAME <dkim-selector>._domainkey → <dkim-selector>.domainkey.<subdomain>.sendgrid.net`, and `...2._domainkey → ...2.domainkey.<subdomain>.sendgrid.net`.
- The same Insights product appears in both consoles: Twilio Console **Monitor > Insights > Email** and SendGrid Console **Stats > Email Insights**. Both docs are dated 2026-11-05.
- Email Logs live in both consoles. The 2026-11-12 changelog is tagged "Twilio Email and Twilio SendGrid".
- The Email Logs filter set and event names are SendGrid's (Processed, Deferred, Group Unsubscribe, ...).
- The Insights KPI doc on the SendGrid side defines Processed as "accepted by Twilio SendGrid". The Twilio Email doc does not repeat this.
- Settings mirror SendGrid Mail Settings: Forward Bounce, Forward Spam, Address Allow List (SendGrid "Address Whitelist"), dedicated IPs, IP pools, warm-up.
- Glossary pages exist twice: `/docs/glossary/bounces` ("Twilio Email accepts a message...") and `/docs/sendgrid/glossary/bounces` ("Twilio SendGrid accepts...").
- Twilio Email has no Valimail or Entri equivalent in SendGrid docs scope. The Twilio Email domain wizard adds Entri automated DNS setup and a Valimail monitoring toggle. **[NOT DOCUMENTED]** whether SendGrid has the same wizard.

**[NOT DOCUMENTED]**: whether a Twilio Email account is a SendGrid account or subuser under the hood. Whether it appears in the SendGrid Console. Whether SendGrid API keys work against it. Whether Twilio Email suppressions are shared with a linked SendGrid account. Keep these as open questions, since Logs and Insights being "in both consoles" refers to each product's own data.

### 2.3 Feature comparison (from docs. Twilio publishes no parity table)

**[NOT DOCUMENTED]**: an official Twilio Email vs SendGrid feature parity table. Twilio has not published one. The table below is assembled from the two doc sets and must be labelled "compiled from docs" in the booklet.

| Capability | Twilio Email (`comms.twilio.com`) | SendGrid (`api.sendgrid.com/v3`) |
|---|---|---|
| Auth | Twilio API key SID+secret or Account SID+Auth Token (HTTP Basic) | SG. API key (Bearer) with scopes |
| Send endpoint | `POST /v1/Emails`, async, `202` + `operationId` | `POST /v3/mail/send`, `202`, `X-Message-Id` |
| Recipients per request | `to` ≤ 10,000 (address or Memory profile, or audience in preview) | `personalizations` ≤ 1,000 |
| Templating | LiquidJS inline in subject, html and text | Handlebars Dynamic Templates (`d-...`) and substitutions |
| Stored templates | **[NOT DOCUMENTED]** (variables mention a "pre-stored Content template", but there is no template ID field) | Yes |
| Scheduling | `schedule.sendAt`, ≤ 7 days | `send_at`, ≤ 72 hours, with batch cancel |
| Tags / categories | `tags` (10 pairs) | `categories`, `custom_args` |
| Profile / audience recipients | Yes (Memory `profileId`; Audiences preview) | No (Marketing Campaigns contacts are separate) |
| Event webhook | **None documented** | Event Webhook |
| Inbound email | **None documented** (`INBOUND` status exists) | Inbound Parse |
| SMTP relay | **None documented** | Yes |
| Logs | Console Email Logs (30 days). API resource keeps 7 days | Email Logs UI and `/v3/logs` API |
| Insights / stats | Console Email Insights, no API | Email Insights (UI) plus `/v3/stats` APIs |
| Suppressions | Console: blocks, bounces, global unsubscribes, ... (UI-documented) | Full suppression APIs, ASM groups |
| Dedicated IPs | Up to 5. Pools. 41-day auto warm-up. Subaccount assignment. Shared fallback ≤1M per month | Yes (plan-dependent) |
| Multi-tenant | Twilio subaccounts | SendGrid subusers, `on-behalf-of` |
| EU data residency | **Not listed** for IE1 | Yes (EU subuser, `api.eu.sendgrid.com`) |
| Marketing Campaigns | No | Yes |
| Engagement Quality (SEQ), Email Validation | **[NOT DOCUMENTED]** | Yes |
| Pricing | $0.0013 per email, no tiers | Plans (Free trial 100/day for 60 days, Essentials from $19.95/mo, Pro from $89.95/mo, Premier custom) |
| Trial | 30 days, 100 emails per day | 60 days, 100 emails per day |
| Billing | Twilio invoice | SendGrid billing |

### 2.4 Unified login and linking SendGrid to Twilio
- `/docs/sendgrid/ui/account-and-settings/twilio-login-overview` (2026-10-06): "All Twilio SendGrid signups and teammates use Twilio Login. Twilio Login manages all users of Twilio Console, SendGrid, and Segment accounts."
- Linking an existing SendGrid account **deactivates the SendGrid login credentials**. Change emails before linking. **One SendGrid account per Twilio user**. The emails must match. After linking, both consoles accept only Twilio credentials.
- Help Center "Getting Started With the Product Switcher": Role-based access control stays in SendGrid and Segment. Users are still invited per product. "Your Twilio account will not change." Timezone settings stay per product.
- Linking is a **user/login** link. **[NOT DOCUMENTED]**: any data, billing or suppression link between a SendGrid account and a Twilio Email account. SendGrid billing remains separate from the Twilio invoice **[INFERENCE from the pricing FAQ's "single Twilio invoice" claim, which is made only for Twilio Email]**.

### 2.5 Migration guidance between SendGrid and Twilio Email
- **[NOT DOCUMENTED]**: no SendGrid-to-Twilio-Email migration guide, no reverse guide, no domain or suppression import tool. Searched twilio.com/docs, the SendGrid docs, the Help Center and the changelog. The existing migration guides are SendGrid v2→v3 and competitor→SendGrid.
- Practical implications to state carefully **[INFERENCE]**:
  - Domains must be authenticated again in Communications > Email > Domains, which generates new `sendgrid.net` CNAMEs.
  - Suppressions are not documented as shared.
  - Code must change from `personalizations` + Handlebars to `to[]` + Liquid, and from Bearer SG key to Basic Twilio key.
  - IP warm-up restarts on new dedicated IPs (41 days).

### 2.6 Twilio products that still use SendGrid under the hood

| Product | Email transport | Can it use Twilio Email? |
|---|---|---|
| Verify (channel `email`) | SendGrid integration (SG key + Dynamic Template), configured in the **legacy** Console | **No (not documented)** |
| Flex email | Auto-provisioned SendGrid account | **No (not documented)** |
| Twilio CLI `email:send` | SendGrid API key | No |
| Authy email (deprecated API) | SendGrid | No |
| Segment SendGrid (Actions) / SendGrid Lists (Actions) | SendGrid API key | n/a |
| Engage Premier email (EOL 2025-12-15) | Was SendGrid-based. Gone | n/a |
| Twilio Email itself | "built on SendGrid technology" (`sendgrid.net` CNAMEs) | — |

---

## 3. Overlap with Segment

### 3.1 Is there a Segment integration for Twilio Email?
- **No Twilio Email destination or source in the Segment catalog.** `/docs/segment/connections/destinations/catalog/actions-twilio-email` returns 404, and so do `twilio-email` and `actions-twilio-comms`. Search found nothing.
- **Twilio Messaging (Actions) destination** (public beta, page dated 2026-06-09): channels "SMS, MMS, WhatsApp, RCS, and Facebook Messenger". **No email.** Auth uses a Twilio Account SID + API Key SID + Secret (Standard key). Content templates or inline.
- **Twilio source** (Object cloud source, 2026-06-10): syncs calls, messages, conferences and transcriptions every 3 hours. **No email collection.**
- **Data Destinations → Segment** (Twilio-side, Private Beta, 2026-11-04): Messaging, Voice and Voice Insights events only. **No email events.**
- So email engagement from Twilio Email **cannot** currently flow into Segment through any documented native path. **[INFERENCE]** The only route is to poll `/v1/Emails` yourself and forward the results (for example, with a Source Function).

### 3.2 Segment → Conversation Memory → Twilio Email recipients (the real linkage)
- **Unify > Conversation Memory Sync** (`/docs/conversations/memory/segment-customer-memory-integration`, 2026-09-25): connect with Twilio API Key, API Secret and Account SID. Map Segment traits and identifiers to Memory trait groups (`Contact.$.email`). Identifier strategy Last Added (default), First Added or All. Full sync plus real-time profile updates, batches of 1,000. **Unidirectional Segment → Memory**.
  - Limits: 1 connection and 1 sync instance per Segment space, ≤5 mappings, ≤30 rows each, 1 Memory store per mapping, ≥2 rows and ≥1 identifier.
  - "When you configure a new mapping, Segment deducts one audience usage credit."
  - Deletion and DSR requests must be made separately in both systems.
  - Not HIPAA or PCI eligible.
- **Conversation Memory (Actions) destination** (`actions-memora`, 2026-09-25): an Upsert Profile action from any source. Store dropdown loads from the Twilio account. Batches of 1,000. Requires ≥1 non-null identifier and ≥2 non-null fields.
- Resulting chain for the booklet: Segment profile (email trait) → Memory profile (`mem_profile_...` in `mem_store_...`) → Twilio Email `to: [{profileId, memoryStoreId, variables}]` or Audience (`storeId` = same Memory store) → `/preview/Emails` with `audienceId`.
- **[NOT DOCUMENTED]**: subscription or consent state. Twilio Email has no subscription management, and Memory sync does not document consent mapping. Global Unsubscribes are kept in Twilio Email suppressions. Segment consent fields are not synced to them.

### 3.3 Segment Engage / Engage Premier EOL context
- Changelog 2025-05-26 (re-posted 2025-06-04): **Engage Premier EOL 2025-12-15**. Removed: multichannel campaign delivery (Email, SMS/MMS, Push, WhatsApp), Marketing Engagement Analytics, Subscription Management. Kept: Engage Foundations (Audiences, Connections, Journeys, ID Resolution, CustomerAI Predictions).
- Official migration paths named: **SendGrid Marketing Campaigns** for email-first needs, or ISV partners (Airship, Attentive, Bloomreach, Braze, Customer.io, Insider, Iterable, Klaviyo). **Twilio Email is not named** (it did not exist yet).
- **[INFERENCE, flag]** Twilio Email plus Memory sync is a possible developer-built replacement for the transactional part of Engage email. It has no campaign builder, subscription groups or engagement analytics comparable to Engage Premier. Do not present it as the official successor.
- Naming collision: Segment **Engage Audiences** and **Twilio Audiences** (formerly Cohorts) are different products. Twilio Audiences filters Memory profiles with CEL.

### 3.4 SendGrid (Actions) destination, for contrast only
- `/docs/segment/connections/destinations/catalog/actions-sendgrid` (2026-06-09): actions **Upsert Contact** (Marketing Campaigns contacts, batch up to 30k) and **Send Email with Dynamic Template**. SendGrid API key. Regional endpoint setting (EU). Max 5 mappings per instance.
- SendGrid Lists (Actions): Engage Audiences only, needs a Full Access SendGrid key.
- Contrast: Segment can send email through SendGrid directly, but **not through Twilio Email**.

---

## 4. Pricing, trial, billing, Organizations, subaccounts, API keys

### 4.1 Pricing and trial
- `https://www.twilio.com/en-us/products/email-api/twilio-pricing`: **Email sends $0.0013 per email**. "No plans to choose from. No feature tiers. Zero hidden costs." No monthly base fee, no overage charges. Committed-use discounts through Sales.
- **[CONFLICT, minor]** The live page says "Pricing current as of **October 2026**". The search-index copy of the same page says "August 2026". Same price in both.
- Trial: "a **30-day trial** for new users, providing **100 free emails per day**. Adding a payment method transitions you to standard usage-based pricing." SendGrid's free trial is 60 days at 100 per day, so don't mix them up.
- The Console blog says "free trial units" in Explore Products. **[NOT DOCUMENTED]**: trial restrictions (for example verified recipients only, sending domain requirements, or whether the trial needs an authenticated domain). The getting-started prerequisite is "A Verified Sender: An approved domain identity in the Twilio Console that matches the domain of the from address."
- **Dedicated IP price: [NOT DOCUMENTED]** on the pricing page. The Console flow is Settings > IP Addresses > Purchase > Subscribe (a subscription). Twilio Email includes one IP pool called `default`. The Settings page also says Twilio Email "includes one Dedicated IP address called `default`".
- **[CONFLICT]** The pricing page lists only per-email pricing, while the Settings doc describes a purchasable dedicated IP subscription.
- Per-email definition: **[NOT DOCUMENTED]** whether a multi-recipient send counts one charge per recipient. Assume per recipient email, as SendGrid does, but flag it.

### 4.2 Billing on the Twilio invoice
- Pricing FAQ: "your email costs are consolidated onto your single Twilio invoice alongside your SMS and Voice usage". "One payment. One invoice."
- GA changelog: "using your existing Twilio account structure, API keys, procurement and billing."
- New Console billing: an organization-level billing home with a single view of usage, payment methods, auto-recharge and statements (blog, 2026-05-06).
- Usage Records API: **[NOT DOCUMENTED]** usage category for Twilio Email. The category list has `authy-outbound-email` but nothing for comms email.
- Subaccounts: "Twilio bills all subaccount usage directly to your main account" (`/docs/iam/api/subaccounts`, 2026-09-15). This applies generically.

### 4.3 Organizations, accounts, subaccounts
- GA changelog: Twilio Email includes "Subaccount management for segmenting email traffic".
- Settings (2026-12-10):
  - Dedicated IP edit page has a **Subaccounts enabled** tab (Add > Assign subaccounts).
  - Overflow behavior "Permissions: **Allow subaccount override**".
  - Up to five dedicated IPs per account.
- Changelog 2026-11-10: fallback is configurable "both on the account and the subaccount level, to other IPs on the account or directly to the shared pools (limit of 1M per month)".
- The new Console "introduces an organizational model that centralizes the management of accounts, subaccounts, and billing groups" (`/docs/usage/how-do-i`).
- Subaccount limits (generic): 1,000 per main account by default. Closed subaccounts are deleted after 30 days. Main account API keys cannot access subaccount resources. Subdomain APIs (which **[INFERENCE]** includes `comms.twilio.com`) must be called with **subaccount** credentials.
- **[NOT DOCUMENTED]**: whether authenticated domains, suppressions and settings are shared from parent to subaccount or isolated per subaccount. **[NOT DOCUMENTED]**: the Email Logs/Insights account filter for subaccounts. The SendGrid Logs "Account" filter matches subusers, but the Twilio Email Logs filter list has no Account filter.
- Reseller: the glossary defines "Reseller email account". A reseller "resells Twilio Email under their product" after a formal Reseller Partnership.

### 4.4 API keys
- Email getting-started: "include a Basic Auth header using your API key SID and API key secret". Samples use `-u $TWILIO_API_KEY:$TWILIO_API_SECRET`. The reference SDK samples use Account SID and Auth Token.
- Key types (`/docs/iam/api-keys`, 2026-09-21): **Main** (full, Console-only), **Standard** (all except Accounts and Keys), **Restricted** (fine-grained, Key resource v1).
- **Restricted API keys and Twilio Email: [NOT DOCUMENTED].** The Restricted keys page (2026-12-01) lists Studio, Voice, Messaging, Long Codes, TaskRouter, Monitor, Lookup, Verify, Video, Event Streams, Webhooks, Usage, Serverless, IAM and Flex. Email, Comms API, Memory and Audiences are absent. Booklet advice: use a **Standard** key for Twilio Email until Restricted permissions are documented.
- The Email Logs **API Key ID** filter lets you see which key sent a message (Twilio Email docs, 2026-11-05).
- API credentials are region-specific. The new-Console path to keys is **Builder tools > API Key & creds > API Keys & auth tokens**.

### 4.5 Regions, compliance
- Regional availability page (2026-11-18), IE1 list: Voice, SIP Trunking, SMS, **SendGrid** (via its EU blog link), Segment, Conversations Chat, Lookup v2, Verify SNA, Studio, Functions and Assets, TaskRouter. **Twilio Email is not listed**, so treat it as **US1-only [INFERENCE]**.
- HIPAA: the HIPAA accounts page says "All services that are HIPAA-eligible in the Twilio Console are also HIPAA-eligible in OneConsole". Twilio Email's HIPAA status is not in the docs I read. The eligible list is a separate PDF **[NOT DOCUMENTED here]**. Audiences, Studio Profiles widgets, the Segment-Memory integration, Data Destinations and Flex email are each explicitly **not** HIPAA eligible.

---

## 5. Conflicts register (for the booklet's "watch-outs" box)

1. **GA date.** Changelog: 2026-05-05. Press release and SIGNAL blog: 2026-05-06.
2. **Console rollout.** Self-service opt-in from 2026-05-05 (changelog) vs "roll out... automatically over the coming months" (SIGNAL blog).
3. **Cohorts vs Audiences.** Changelog 2026-10-14 says "Twilio Cohorts... CohortID". The docs URL `/docs/cohorts` 308-redirects to "Twilio Audiences" with `audienceId`/`audienceSnapshotId`. No rename notice.
4. **Bulk Messaging "supporting Email".** The Cohorts changelog says it does. The `/v1/Messages` reference channel enums have no EMAIL.
5. **Audience send API version.** `comms.twilio.com/preview/Emails` and `/preview/Messages` (Audiences guide) vs `/v1/Messages` (Bulk Messaging audience page, same 2026-12-09 date). The Email v1 reference has no audience recipient.
6. **Profile trait syntax.** `${Twilio.Profile.firstName}` (Email reference, 2026-06-05) vs `${profile.trait.Contact.firstName}` / `${profile.address.email}` (Audiences and Bulk Messaging, 2026-12-09).
7. **Memory says Email is a channel; Orchestrator, Intelligence and TAC don't support Email.** Intelligence says "Not yet available".
8. **Transactional vs marketing.** Pricing FAQ: "send and track transactional emails". Docs home: "transactional and marketing email".
9. **Pricing "as of".** October 2026 (live) vs August 2026 (indexed copy).
10. **Dedicated IP.** The Settings doc says one dedicated IP called `default` is included and others are purchased by subscription. The pricing page lists no IP fee.
11. **Insights filters** (Template, Marketing campaign, Unsubscribe group) refer to SendGrid features the Twilio Email API doesn't have.
12. **Status vocabularies.** API (`QUEUED/SENT/DELIVERED/UNDELIVERED/OPENED/FAILED`) vs Logs (`Processed/Deferred/Delivered/Bounced/Dropped/Blocked`).
13. **Retention.** API resource 7 days vs Logs 30 days vs Insights 13-month target.

## 6. Gaps register ([NOT DOCUMENTED])

- An Event Webhook or Event Streams event types for Twilio Email delivery and engagement.
- Inbound email (despite the `INBOUND` status).
- A cancel endpoint (despite the `CANCELED` status). The `/Emails/{id}/Receipts` endpoint is mentioned but not specified.
- A Twilio Email Logs/Stats API on `comms.twilio.com`.
- Stored templates or a template ID (variables mention a "pre-stored Content template").
- Restricted API key permissions for Comms/Email.
- Usage Records category for Twilio Email. The definition of a billable "email" for multi-recipient sends.
- Dedicated IP price.
- Subaccount inheritance of domains and suppressions.
- SendGrid ↔ Twilio Email migration guide, data sharing, or account mapping. An official parity table.
- Verify or Flex using Twilio Email instead of SendGrid.
- A Segment destination or source for Twilio Email. Email events into Segment or Data Destinations.
- EU / IE1 availability. HIPAA eligibility.
- What happens to a profile recipient with no email identifier.
- Studio or Functions recipes for Twilio Email.

---

## Sources

Twilio Email docs (raw `.md`, dateModified in parentheses):
- https://www.twilio.com/docs/email (2026-08-20)
- https://www.twilio.com/docs/email/api/overview (2026-07-17)
- https://www.twilio.com/docs/email/api/getting-started (2026-08-20)
- https://www.twilio.com/docs/email/api/mail-send (2026-08-20)
- https://www.twilio.com/docs/email/api/reference/mail-send-resource (2026-06-05)
- https://www.twilio.com/docs/email/api/reference/email-operation-resource (2026-05-06)
- https://www.twilio.com/docs/email/api/errors (2026-05-06)
- https://www.twilio.com/docs/email/logs (2026-11-05)
- https://www.twilio.com/docs/email/insights (2026-11-05)
- https://www.twilio.com/docs/email/settings (2026-12-10)
- https://www.twilio.com/docs/email/suppressions (2026-07-17)
- https://www.twilio.com/docs/email/security/domains (2026-09-25)
- https://www.twilio.com/docs/glossary/bounces
- https://www.twilio.com/docs/glossary/reseller-email-account

Platform docs:
- https://www.twilio.com/docs/bulk-messaging (2026-09-17)
- https://www.twilio.com/docs/bulk-messaging/api/message-resource (2026-08-13)
- https://www.twilio.com/docs/bulk-messaging/getting-started (2026-08-20)
- https://www.twilio.com/docs/bulk-messaging/events (2026-08-13)
- https://www.twilio.com/docs/bulk-messaging/audiences (2026-12-09)
- https://www.twilio.com/docs/bulk-messaging/send-to-an-audience (2026-12-09)
- https://www.twilio.com/docs/audiences (2026-12-09). https://www.twilio.com/docs/cohorts 308-redirects here.
- https://www.twilio.com/docs/audiences/bulk-messaging-and-email (2026-12-09)
- https://www.twilio.com/docs/audiences/getting-started (2026-12-09)
- https://www.twilio.com/docs/conversations (2026-11-13)
- https://www.twilio.com/docs/conversations/memory (2026-12-01)
- https://www.twilio.com/docs/conversations/memory/identity-resolution (2026-07-17)
- https://www.twilio.com/docs/conversations/memory/segment-customer-memory-integration (2026-09-25)
- https://www.twilio.com/docs/conversations/orchestrator (2026-05-05)
- https://www.twilio.com/docs/conversations/orchestrator/concepts/channels (2026-05-05)
- https://www.twilio.com/docs/conversations/intelligence (2026-12-11)
- https://www.twilio.com/docs/conversations/intelligence/cross-channel-support (2026-10-02)
- https://www.twilio.com/docs/conversations/agent-connect (2026-11-13)
- https://www.twilio.com/docs/conversations/agent-connect/channels (2026-05-05)
- https://www.twilio.com/docs/events (2026-09-07)
- https://www.twilio.com/docs/events/event-types-overview (2026-11-04)
- https://www.twilio.com/docs/data-destinations (2026-12-08)
- https://www.twilio.com/docs/data-destinations/event-types (2026-12-08)
- https://www.twilio.com/docs/data-destinations/destination/segment (2026-11-04)
- https://www.twilio.com/docs/studio/widget-library (2026-10-05)
- https://www.twilio.com/docs/studio/widget-library/resolve-profile (2026-10-16)
- https://www.twilio.com/docs/studio/widget-library/create-or-update-profile (2026-09-24)
- https://www.twilio.com/docs/flex/admin-guide/setup/email (2026-07-17)
- https://www.twilio.com/docs/flex/admin-guide/setup/email/enable-email-in-flex (2025-09-25)
- https://www.twilio.com/docs/verify/email (2026-10-08)
- https://www.twilio.com/docs/api/errors/60217
- https://www.twilio.com/docs/api/errors/60428
- https://www.twilio.com/docs/twilio-cli/examples/send-email-sendgrid
- https://www.twilio.com/docs/usage/new-twilio-console (2026-08-31)
- https://www.twilio.com/docs/usage/how-do-i
- https://www.twilio.com/docs/usage/workbench
- https://www.twilio.com/docs/usage/api/usage-record
- https://www.twilio.com/docs/iam/api-keys (2026-09-21)
- https://www.twilio.com/docs/iam/api-keys/restricted-api-keys (2026-12-01)
- https://www.twilio.com/docs/iam/api/subaccounts (2026-09-15)
- https://www.twilio.com/docs/iam/twilio-editions/hippa
- https://www.twilio.com/docs/global-infrastructure/regional-product-and-feature-availability (2026-11-18)
- https://www.twilio.com/docs/global-infrastructure/managing-regional-resources-in-console

SendGrid docs (overlap only):
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-insights (2026-11-05)
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-insights/overview (2026-11-05)
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-logs (2026-11-05)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/twilio-login-overview (2026-10-06)
- https://www.twilio.com/docs/sendgrid/api-reference/mail-send (2026-08-14)
- https://www.twilio.com/docs/sendgrid/data-residency
- https://help.twilio.com/articles/19652187501211 (Product Switcher / Unified Login)
- https://help.twilio.com/articles/51172334843675 (Overview of the Twilio Console)

Segment docs (overlap only):
- https://www.twilio.com/docs/segment/connections/destinations/catalog/actions-twilio-messaging (2026-06-09)
- https://www.twilio.com/docs/segment/connections/destinations/catalog/actions-memora (2026-09-25)
- https://www.twilio.com/docs/segment/connections/destinations/catalog/actions-sendgrid (2026-06-09)
- https://www.twilio.com/docs/segment/connections/destinations/catalog/actions-sendgrid-audiences (2026-06-09)
- https://www.twilio.com/docs/segment/connections/sources/catalog/cloud-apps/twilio (2026-06-10)
- https://www.twilio.com/docs/segment/engage (2026-10-19)
- 404s checked: /docs/segment/connections/destinations/catalog/actions-twilio-email, /twilio-email, /actions-twilio-comms

Changelog, press, marketing:
- https://www.twilio.com/en-us/changelog/twilio-email-ga (2026-05-05)
- https://www.twilio.com/en-us/changelog/new-twilio-console-is-now-generally-available (2026-05-05)
- https://www.twilio.com/en-us/changelog/conversation-orchestrator-is-now-generally-available (2026-05-05)
- https://www.twilio.com/en-us/changelog/dedicated-ips (2026-08-06)
- https://www.twilio.com/en-us/changelog/twilio-cohorts-for-native-list-building-and-bulk-messaging (2026-10-14)
- https://www.twilio.com/en-us/changelog/webhook-configuration-api-is-now-generally-available (2026-10-15)
- https://www.twilio.com/en-us/changelog/data-destinations-private-beta (2026-11-04)
- https://www.twilio.com/en-us/changelog/email-insights-is-now-generally-available (2026-11-05)
- https://www.twilio.com/en-us/changelog/multiple-ip-purchase-and-ip-overflow-logic (2026-11-10)
- https://www.twilio.com/en-us/changelog/email-logs-new-filters-and-text-search (2026-11-12)
- https://www.twilio.com/en-us/changelog/bulk-messaging-on-the-communications-api---private-beta (2025-12-01)
- https://www.twilio.com/en-us/changelog/single-login-existing-sendgrid-users (2024-07-18)
- https://www.twilio.com/en-us/changelog/twilio-users-can-now-sign-up-for-sendgrid-and-segment-using-thei (2023-12-12)
- https://www.twilio.com/en-us/changelog/twilio-engage-premier-end-of-life--eol-- (2025-05-26)
- https://www.twilio.com/en-us/changelog/2025/twilio-engage-premier-end-of-life-eol (2025-06-04)
- https://www.twilio.com/en-us/press/releases/twilio-s-next-generation-platform--an-infrastructure-layer-for-e (2026-05-06)
- https://www.twilio.com/en-us/press/releases/signal2026-sao-paulo (2026-08-06)
- https://www.twilio.com/en-us/blog/products/signal-2026-product-announcements (2026-05-06)
- https://www.twilio.com/en-us/blog/products/launches/new-twilio-console (2026-05-06)
- https://www.twilio.com/en-us/blog/partners/partners-platform-signal-2026
- https://www.twilio.com/en-us/products/email-api/twilio-pricing ("current as of October 2026")
