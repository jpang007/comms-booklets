# Report: Twilio Email product, Console and API

Research pass 1 of the Twilio Email booklet (dated 2026-12-11). Scope: the product, the new Twilio Console, the `comms.twilio.com` API. Twilio Email is a separate product from Twilio SendGrid (`api.sendgrid.com`). Where Twilio says the two share infrastructure or features, this report says so.

Legend: **[FLAG]** = dated, beta or likely to change. **[CONFLICT]** = sources disagree. **[GAP]** = not documented anywhere I could find. Every source URL, with its dateModified where one exists, is listed at the end.

Method: I pulled raw markdown for every page in the `twilio.com/docs/email` tree (the `.md` suffix, 34 pages found via the docs sitemap and in-page links). I parsed the request and response JSON schemas embedded in the API reference pages. I downloaded Twilio's public OpenAPI spec for the Communications API (`github.com/twilio/comms-oai`, v1 and preview). I also read the changelog entries, the pricing page, the trial docs, and the Audiences / Bulk Messaging pages that cover email.

---

## 1. What Twilio Email is

- **Definition (docs index):** "Twilio Email lets you send transactional and marketing email with domain authentication, delivery tracking, and a scalable API." Tagline: "Send transactional and marketing email at scale. Authenticate your domain, manage deliverability, and integrate with the Email API — all from one product." (docs/email, modified 2026-08-20)
- **Positioning vs SendGrid (pricing FAQ):** "Twilio Email is built off the same powerful email infrastructure as Twilio SendGrid, but these are two separate tools for different purposes. Twilio Email is embedded in the new Twilio Console and is designed for teams that are adding email to existing cross-channel workflows… Twilio SendGrid remains as a leading email platform for high-volume transactional and marketing emails."
- **Press release (SIGNAL SF, May 6 2026):** "a streamlined, developer-friendly email capability built on SendGrid technology… Twilio Email does not replace Twilio SendGrid."
- **OpenAPI tag description (comms-oai v1):** "*Use `Emails` to send and receive email with Twilio SendGrid.*" This is the most direct statement that the engine is SendGrid's.
- **Shared-infrastructure evidence in the docs:**
  - The DNS records created by domain authentication point to `*.sendgrid.net` (see §5).
  - The headers you can't override include SendGrid's `x-sg-id` and `x-sg-eid`.
  - The Email Insights and Email Logs changelog entries are tagged "Twilio Email and Twilio SendGrid" and ship to both Consoles at once.
  - Concept pages reuse SendGrid terms: "Event Webhook", "Trial and Essentials plans / Pro and Premier plans", "Group Unsubscribes", "subscription tracking".
- **Pricing FAQ, "What features are available?":** "high-deliverability infrastructure to send and track **transactional** emails directly from the Twilio Console. Key features include real-time email logs, deliverability tools, and centralized account management." **[CONFLICT]** The docs index says "transactional and marketing". The pricing FAQ says only transactional.
- **What the GA changelog (May 5 2026) lists as included:** the Mail Send API, automated domain authentication, suppression management, email logs, and "Subaccount management for segmenting email traffic". It lets you use "your existing Twilio account structure, API keys, procurement and billing". It pitches coordination with the Bulk Messaging API.
- **Core value pitch (pricing page):** "One payment. One invoice." Email is billed on the same Twilio invoice as SMS and Voice. You get "a single view for user authentication and organization settings".

### How Twilio Email compares with SendGrid

These are facts as stated or implied by Twilio's sources.

| Aspect | Twilio Email | Twilio SendGrid |
|---|---|---|
| Console | New Twilio Console (`1console.twilio.com`) | SendGrid Console (app.sendgrid.com) |
| API host | `https://comms.twilio.com/v1` (and `/preview`) | `https://api.sendgrid.com/v3` |
| Auth | Twilio API key SID:secret or Account SID:Auth Token (HTTP Basic) | SendGrid API key (`SG.` prefix, Bearer) |
| Templating | Liquid (LiquidJS) | Handlebars (dynamic templates) |
| Max recipients per request | 10,000 (`to` array) | 1,000 personalizations (from the twilio-email-send skill comparison table, not Twilio docs) |
| Max request size | 10 MB (one schema field says 5 MB, see §7.6) | 30 MB (skill table) |
| Status model | Async Operation resource, polled | Event Webhook push |
| Pricing | $0.0013/email pay-as-you-go, no plans | Plans from $19.95/mo (pricing page) |
| Billing | Single Twilio invoice | Separate SendGrid billing |

---

## 2. Dates, GA and the 2026 changelog

| Date | Entry | Tag | Notes |
|---|---|---|---|
| Jan 2026 | Private beta | — | The press release says "Twilio's new platform capabilities have been available to private beta customers since January, 2026." This refers to the platform as a whole, not Email specifically. **[FLAG]** I found no Email-specific private beta changelog entry. |
| **May 5 2026** | "Twilio Email is now Generally Available (GA)" (`/changelog/twilio-email-ga`) | Twilio Email · GA | Includes Mail Send API, automated domain auth, suppressions, logs, subaccounts. "navigate to the Email section in the Twilio Console under products and services." |
| May 5 2026 | "New Twilio Console is now Generally Available" | Twilio Platform · GA | The new Console is opt-in via a wizard or banner. Twilio Email lives only in the new Console. |
| May 6 2026 | Press release "Twilio's next-generation platform…" (SIGNAL SF) | — | **[CONFLICT]** The press release dates the GA to May 6 2026. The changelog says May 5 2026. |
| May 6 2026 | Push Notifications API private beta | Messaging · Beta | Says the API shares primitives "across SMS/MMS, RCS and Email using the Bulk Messaging API and Twilio Email". |
| **Aug 6 2026** | "Dedicated IPs and IP Management for Twilio Email" (`/changelog/dedicated-ips`) | Twilio Email · GA | New IPs automatically enter a **41-day warm-up**. Includes shared-pool overflow protection, custom IP pools, assigning IPs to subaccounts, and fallback options. |
| Aug 20 2026 | (no entry) | — | Email Insights history starts on this date. The docs index page was also last modified this day. |
| **Oct 14 2026** | "Twilio Cohorts for Native List Building and Bulk Messaging" | Messaging, Twilio Email · **Beta (Private)** | "Pass a single CohortID when triggering a send with the Twilio Email API or the Twilio Bulk Messaging API". **[CONFLICT]** The current docs (Dec 9 2026) call the product **Twilio Audiences** and use `audienceId` (`aud_audience_…`), not CohortID. It appears to have been renamed. |
| **Nov 5 2026** | "Email Insights is now Generally Available" | Twilio Email, SendGrid Email API, Twilio SendGrid Platform · GA | Three dashboards. Free. Available in both Consoles. History starts Aug 20 2026, about two months at launch. Existing Stats pages and APIs unchanged. |
| **Nov 10 2026** | "Multiple IP Purchase and IP Overflow Logic" | Twilio Email · GA | Up to **5 dedicated IPs**. Fallback is configurable at account and subaccount level, to other IPs or to shared pools (**limit of 1M per month**). |
| **Nov 12 2026** | "New filters and text search in Email Logs" | Twilio Email, SendGrid Email API, SendGrid Platform · GA | New filters for sender, sending IP, event and API key. Subject and server-response search matches words in any order. "The new filters and search also work in the Email Logs API." **[GAP]** There is no Email Logs API in the comms spec. That line most likely refers to SendGrid's Email Logs API. |
| Dec 10 2026 | (no entry) | — | Docs edits to `/email/settings` and `/concepts/reputation/shared-ip-addresses` (pages now say 5 IPs and 1M/month on shared pools). |

The RSS feed (`/en-us/changelog.feed.xml`) holds only the latest 30 items. The changelog's product filter (`products:twilio-email`) runs client-side. I found the entries above by search plus direct fetches. No other 2026 Twilio Email entries turned up.

---

## 3. Pricing, trial and limits

### Pricing
- **$0.0013 per email sent**, flat. "No plans to choose from. No feature tiers. Zero hidden costs." "There are no monthly base fees, no 'feature tiers,' and no overage charges." Committed-use discounts are available via sales.
- **[FLAG]** The live pricing page says "Pricing current as of **October 2026**". The search-index copy of the same page said "August 2026". The rate is the same in both.
- `/en-us/pricing` lists "Twilio Email — Email that works alongside native Twilio channels like SMS, WhatsApp, and more. Starts at $0.0013/email." The SendGrid Email API is listed separately: "Start for free with 100 emails/day. Paid plans start at $19.95/month."
- **Dedicated IP price:** **[GAP]** Not published. The docs only say "Dedicated IP addresses come at an additional monthly cost" (shared-ip-addresses page). The Console purchase flow runs Purchase → Subscribe → Order complete.
- **[CONFLICT]** The blocklists concept page refers to "Trial and Essentials plans" and "Pro and Premier plans". Those are SendGrid plan names, and the pricing page says Twilio Email has "No plans".

### Trial
- **Pricing FAQ:** "We offer a 30-day trial for new users, providing **100 free emails per day**. Once you are ready to scale, adding a payment method to your account will transition you to our standard usage-based pricing."
- **Trial docs (`/docs/usage/trials`, modified 2026-12-03):** The 30-day trial uses product-specific free units, not a dollar balance. **Email: 3,000 emails** in the trial. No credit card is needed. Trials expire after 30 days.
- **[CONFLICT]** The pricing page says 100/day. The trial docs say a 3,000-email pool. That is roughly 100 × 30, but the docs don't say there is a daily cap.
- **Post-upgrade free units:** another **3,000 emails** on upgrade, granted automatically with no opt-in. If you upgrade during sign-up you get a +30% bonus. Free units are granted and deducted at the **parent account** level, and subaccounts draw from the parent. An organization can have at most **2 parent accounts** with trial entitlements.
- **Trial restrictions (try-out-email page, modified 2026-10-20):**
  - You can only send to the email address you signed up with.
  - Mail goes **from a Twilio trial email address**.
  - You must pick one of the predefined plain-text bodies (order confirmation / order delivery notification, appointment reminder, security alert). Custom content isn't supported.
  - Trial logs can take **up to 5 minutes** to appear.
  - Upgrade to authenticate your own domain and unlock everything else.
- **Trial API:** You "can only use or change" two parameters: `to` (required) and `body` (required, must name one of the Twilio templates shown in the Console).
  - **[CONFLICT]** The v1 schema has no `body` field; content goes in `content`. The trial API contract appears to differ from the documented v1 schema. **[GAP]** The trial request format isn't documented beyond copying it from the Console.
- **Trial Console path:** On the Console home page, go to the **Try it out** section, open the **Communications** tab, and click **Send an email**. The Send an email page shows the API request and response. Use **Logs** to see email logs and **Free units tracker** to see remaining trial emails.
- **Upgrade:** Click the **Trial** banner (top left) or **Upgrade your account** (right side), then **Upgrade**. You can also search "Upgrade" in the Console search bar.

### Limits (all documented)

| Limit | Value | Source |
|---|---|---|
| Recipients per request | 1–10,000 (`to` minItems 1, maxItems 10000) | API overview, schema |
| Request size | 10 MB including attachments | API overview, Email resource prose |
| Request size (schema text on `attachments[].content`) | "Your full request must not exceed **5 MB**" | Schema / OpenAPI **[CONFLICT]** |
| `from` | Unicode encoding isn't supported | API overview |
| Tags per email | Max 10 pairs. Key ≤128 chars, value ≤256 chars. Charset `[a-zA-Z0-9._~-]` | API overview, schema |
| Schedule window | Up to **7 days** ahead. `sendAt` takes one RFC 3339 value; only the first array item is used | API overview, schema |
| `ipPoolName` | 2–64 chars | schema |
| List page size | 1–1000, default 50 | schema |
| Data retention (API Email/Operation records) | **7 days** after creation | Email and Operation reference |
| Shared IP pool volume | **1,000,000 emails/month per account** | shared-ip-addresses (2026-12-10), Nov 10 changelog |
| Dedicated IPs | Up to **5 per account** | settings, shared-ip page, Nov 10 changelog |
| Global unsubscribe bulk add (Console) | 500 addresses at a time | suppressions |
| Insights retention | 13 months (designed). History from Aug 20 2026. Shown in UTC | insights |
| Audience `${…}` expressions | ≤500 chars each, ≤25 distinct per recipient, ≤1 per `variables` value | bulk-messaging/audiences (preview) |
| Retry window for deferrals and over-capacity | 72 h (exponential backoff). Over capacity: "quick retries, then approximately every 15 minutes" | deferrals, warm-up |
| **API rate limits** | **[GAP]** No numbers anywhere. You only get `429` with `Retry-After` | errors page, spec |
| Tags combined length 10,000 bytes | Stated only in the twilio-email-send plugin skill, **not in Twilio docs** | **[FLAG]** unverified |

---

## 4. Console: which Console, and the navigation paths

- **Which Console:** the **new Twilio Console**, `https://1console.twilio.com`. Every Twilio Email Console page links "[Twilio Console]: https://1console.twilio.com". The new Console has been GA since May 5 2026 and is opt-in for existing accounts. The plugin skill still says `console.twilio.com`. **[FLAG]** Treat `1console` as correct.
- **New Console layout (docs/usage/new-twilio-console, 2026-08-31):** a left navigation rail. "Each product's navigation structure is consistent and contains settings, insights, and logs in one central place." Workbench sits at the bottom and has the Overview tab (Account SID, Auth Tokens), Debugger and Alarms. Twilio Console Assistant is in public beta. There is a Product Switcher to jump to SendGrid, Segment or the Legacy Console.

### Documented navigation paths (exact as written)

| Task | Path | Source |
|---|---|---|
| Domains | Left navigation rail > **Communications** > **Email** > **Domains** | security/domains |
| Domains, from home | Console home > click **Email** > click **Try out Email** (the **Try out Email** panel opens) > **Set up domain authentication** (the **Domains** page opens) | security/domains |
| Settings | **Communications** > **Email** > **Settings** (the **Email Settings** page has 3 tabs: **Event**, **IP Addresses**, **Address Allow List**) | settings |
| Logs | **Monitor** > **Logs** > **Email** (the **Email Logs** page) | logs |
| Insights | **Monitor** > **Insights** > **Email** | insights |
| Suppressions | **[GAP]** The page describes the Blocks / Bounces / Global Unsubscribes / Invalid Emails / Spam Reports lists but gives **no navigation path**. It is presumably Communications > Email > Suppressions. | suppressions |
| Senders | **[GAP]** No "Senders" page is documented for Email. Getting started requires a "Verified Sender: An approved domain identity in the Twilio Console that matches the domain of the `from` address". In practice, the authenticated domain is the sender. | getting-started |
| Trial send | Home > **Try it out** > **Communications** tab > **Send an email** | try-out-email |
| GA entry point | "the Email section in the Twilio Console under products and services" | GA changelog |
| Subaccounts | **Settings** > **Account settings** > **Subaccount management** > **Create new subaccount** | usage/how-do-i |
| Accounts (org) | **Settings** > **Organization settings** > **Accounts** (**Create new account** / **Add existing account**) | iam/organizations/managed-accounts |
| Users | **Settings** > **Account settings** > **User management** (**User access**; **Invite users**) | managed-accounts |
| Account details | **Settings** > **Account settings** > **Account details & security** | managed-accounts |
| Usage | **Billing & Usage** > **Account usage** | usage/how-do-i |
| Debugger / Alarms | **Monitor** > **Debugger**; **Monitor** > **Alerts** > **Alarms** | usage/how-do-i |

**[CONFLICT]** The brief expected "Communications → Email → Logs". The docs actually put Logs and Insights under **Monitor**. Domains and Settings sit under **Communications → Email**.

### Email Logs (Console), every UI step
- **Search by recipient:** Type the address (or a prefix such as `jane@`) in **Recipient email address**, then press **Enter**.
- **Add filters:** Click **Add Filters** and tick any of: **Date Range, Timezone, Subject, Status, Response, From Email, Message ID, Outbound IP, Category, Event, API Key ID**. Each one adds a dropdown.
  - **Subject:** Operator **Starts with** (case-sensitive) or **Contains** (every word, any order, case-insensitive), then text, then **Apply**.
  - **Date Range:** Last 3 Days / Last 7 Days / Last 30 Days / Custom Range (Start date / End date), then **Apply**.
  - **Category:** Pick one or more, then **Apply**. (Categories are a SendGrid concept. **[GAP]** There is no `categories` field in the comms Emails API. Tags are probably not the same thing.)
  - **Status:** Delivered / Processed / Deferred / Bounced / Dropped / Blocked.
  - **Response:** Starts with (for example `550`) or Contains. Periods don't split words, so search for a full IP or domain.
  - **Message ID:** exact match.
  - **From Email:** address or prefix.
  - **Outbound IP:** IP or prefix (matches a range).
  - **Event:** Processed, Deferred, Delivered, Bounce, Dropped, Open, Click, Spam Report, Unsubscribe, Group Unsubscribe, Group Resubscribe.
  - **API Key ID:** the key's ID, not the secret.
  - **Timezone:** tz database identifiers.
- **Clearing filters:**
  - **Clear** empties one dropdown.
  - **Remove Filter** removes the filter parameter.
  - Click **X** to turn off one filter.
  - **+ Add Filters** > **Clear all** removes everything.
- **[CONFLICT]** Console log statuses (Processed/Deferred/Bounced/Dropped/Blocked) don't match API Email statuses (SCHEDULED/QUEUED/SENT/DELIVERED/UNDELIVERED/OPENED/FAILED/CANCELED/INBOUND). There is no documented mapping. **[GAP]**
- **[GAP]** Console Email Logs retention isn't stated. Insights only says "If the messages are within the Email Logs retention period…". The API keeps 7 days.

### Email Insights (Console)
- There are three tabs: **Overview**, **Delivery Errors**, **Audience Health**. It is "near real-time" and "included at no additional cost".
- **Overview:**
  - KPI cards: Processed, Delivered, Open Rate (opens ÷ delivered), Click Rate (clicks ÷ delivered).
  - Email event funnel: dropped, processed, delivered, bounced, blocked, opened, clicked, not opened, not clicked.
  - Events over time (click legend items to toggle).
  - Top devices by opens.
  - Events are grouped by **send date**, not event date, so recent days' counts rise as opens and clicks arrive.
- **Delivery Errors:**
  - KPIs: Processed, Bounced, Blocked, Deferred.
  - Bounced over time and Blocked over time, by 7 classifications: Invalid Address, Technical, Content, Reputation, Frequency/Volume Too High, Mailbox Unavailable, Unclassified. The category a given response falls into can change as providers change their codes.
  - Delivery issues by domain and by IP: hard bounces, deferral rate, average delivery time, blocks.
  - Event definitions:
    - Bounce: permanent rejection; Twilio won't retry that recipient on future mailings.
    - Block: temporary rejection; that message isn't retried, but future mailings can go to the recipient.
    - Deferred: retried within the retry window.
    - Drop: not attempted because the address is on a suppression list.
  - Diagnose flow: find the pattern (for example Reputation bounces at gmail.com), click **View Logs**, then read the SMTP codes.
- **Audience Health:**
  - KPIs: Open Rate, Click Rate, Spam Report Rate, Unsubscribe Rate.
  - Charts: opens and clicks over time, opens by country, engagement by domain, engaged recipients over time, frequency distribution, time since last open.
  - Apple MPP machine opens are included by default. Use the **Exclude machine opens** filter to drop them.
- **Filters:**
  - All tabs: Date range, Recipient domain, Category, Template.
  - Exclude machine opens: Overview and Audience Health.
  - Single send: Overview and Delivery Errors.
  - Marketing campaign and Unsubscribe group: Delivery Errors and Audience Health.
  - IP pool: Delivery Errors.
  - Device type, Email client, Country, State / Region: Audience Health.
  - Filters are ANDed. Comma-separated values are ORed.
  - *Frequency distribution* and *Time since last open* ignore filters.
  - **[FLAG]** "Template", "Single send", "Marketing campaign" and "Unsubscribe group" are SendGrid constructs with no equivalent in the Twilio Email API. The UI is shared with SendGrid.
- **View Logs** opens Email Logs with the same date range and filters already applied, as long as the messages are within logs retention.
- History starts on **Aug 20 2026**. Retention is designed for 13 months. Everything is shown in UTC. If metrics look stale, refresh the page.

### Suppressions (Console)
The page lists five list types: **Blocks** (temporary), **Bounces** (permanent), **Global Unsubscribes**, **Invalid Emails** (fail IETF syntax), and **Spam Reports**.
- Every list has a **Search** box (press Enter) and **Add Filters** > **Date Range** (Last 3/7/30 Days, Custom Range) > **Apply**.
- Every list has **Delete all** and **Export all**. For Global Unsubscribes, **Delete all** sits under the **︙** menu.
- Global Unsubscribes also has **Add global unsubscribes** (a panel). Enter up to 500 addresses separated by commas or new lines, then **Add** or **Cancel**.
- Columns:
  - Blocks, Bounces and Invalid: Email, Date, Reason.
  - Global Unsubscribes and Spam Reports: Email, Date.
- Empty states: "No blocks yet", "No bounces yet", "No global unsubscribes yet", "No invalid emails yet", "No spam reports yet".
- **[GAP]** There is no per-row delete or search-then-delete-one step documented. There is no suppressions API on comms.twilio.com. Group unsubscribes are mentioned in the concepts pages but there is no Console list or API for them.

### Email Settings (Console)
**Communications > Email > Settings.** The page says "two email settings" but has three tabs: **Event**, **IP Addresses**, **Address Allow List**. **[CONFLICT]** (minor wording)

- **Event tab:**
  - **Forward Bounce Messages:** Toggle **Enable forward bounce messages** On. Choose **Email address to forward to** or **Use the From address of the outgoing email**. Type the address in **Specify an email address**, then **Save**. Toggle Off to disable.
  - **Forward Spam Messages:** Toggle **Enable forward spam reports** On, enter the **Email address**, then **Save**.
- **IP Addresses tab:** "add and group up to five IP addresses per account". Three sections:
  - **Dedicated IP addresses:**
    - The list shows IPs with pools and regions. "Twilio Email includes one Dedicated IP address called `default`". **[CONFLICT]** This looks like a copy/paste of the pool sentence; elsewhere `default` is an IP *pool*.
    - Filters: IP Addresses, Region, IP Pool, Date Range. Click **Remove filter** to remove an option, or **X** to clear a value.
    - **Purchase:** **Purchase** > **Purchase a dedicated IP address** panel > pick from the **Add IP address** dropdown > **Purchase** > **Dedicated IP Address** page > **Subscribe** > **Order complete** > **View your dedicated IP address**.
    - **Edit:** Click the edit button to open the `<IP Address>` page. The **General** tab lets you choose the region, toggle warm up, and toggle permission to send. The **Subaccounts enabled** tab has **Add** > **Assign subaccounts** modal > pick from the **Subaccounts** dropdown > **Assign**.
    - **Remove:** edit > **Cancel IP address** > confirm **Cancel IP address**.
  - **IP pools:**
    - There is a `default` pool.
    - Filters: IP Pool, IP Addresses, Region.
    - **Create** > **Create an IP pool** panel > **IP pool name** > pick from **Add IP address** > **Save**.
    - **Delete:** action menu > **Delete** > confirm.
    - The API uses the pool name via `ipPoolName`.
  - **Overflow behavior:** what happens while warming up when an IP hits capacity.
    - **Routing settings:** "**Default pool, then shared IPs**" or "**Shared IPs only**".
    - **Permissions:** **Allow subaccount override**.
    - (The page has a broken link: "\[shared IP addresses]\[]".)
- **Address Allow List tab:** Ignores bounce **and unsubscribe** notifications for the listed addresses or domains, so Twilio always sends to them.
  - Toggle **Enable address allow list** On.
  - Enter addresses or domains (no `@` for domains), separated by commas or new lines.
  - **Save Changes**.
  - The page warns against adding gmail.com, live.com and similar. Ignoring unsubscribes there can hurt reputation and break privacy law.
- **Regions:** You choose a region per dedicated IP, and the lists show regions. **[GAP]** The docs don't say which regions exist. They mention no EU data residency for Twilio Email and no `comms.eu` host. SendGrid's EU residency (`api.eu.sendgrid.com`, EU subusers) is a separate product.

---

## 5. Getting started end to end

### 5.1 Prerequisites (getting-started, 2026-08-20)
- A Twilio account (free sign-up at twilio.com/try-twilio).
- **A Verified Sender**: "An approved domain identity in the Twilio Console that matches the domain of the `from` address."
- Compliance: CAN-SPAM, GDPR and similar.

### 5.2 Credentials
- **Docs (getting-started, overview, index, mail-send):** "The API uses HTTP Basic authentication… using your **API key SID and API key secret**." All curl examples use `-u $TWILIO_API_KEY:$TWILIO_API_SECRET`.
- **API reference pages and SDK samples:** `-u $TWILIO_ACCOUNT_SID:$TWILIO_AUTH_TOKEN`. SDK constructors take `accountId` and `authToken`.
- **OpenAPI spec:** both are valid. The security schemes are `accountIdAuthToken` ("Basic <account_id:auth_token>") **or** `apiKeyApiKeySecret` ("Basic <api_key:api_key_secret>").
- **[CONFLICT]** The guides say API key. The reference and SDK samples say Account SID + Auth Token. The spec confirms both work. For production, use an API key; Twilio's general guidance treats the Auth Token as test-only.
- **[GAP]** No doc says which API key type works: Standard, Main or Restricted. The Restricted API keys page (modified 2026-12-11) lists permission sets for Messaging, Voice, Verify and others but **not Email/Comms**. Assume Restricted keys can't yet scope to Email.
- **Credentials that won't work:** SendGrid `SG.` keys (the plugin skill says so; implied by the docs).
- **[GAP]** The spec defines no 401/403 responses. The skill lists 401. Twilio error 70051 (Authorization Failed) is the generic auth error for Restricted keys and OAuth.
- **Where credentials live in the Console:** Workbench > Overview shows the Account SID and Auth Tokens (new-twilio-console doc). The Audiences guide says "Your API key and secret, available from the Twilio Console." **[GAP]** There is no exact path for creating API keys in the new Console within the Email docs.
- **Subaccount sends:** **[GAP]** No doc says how to target a subaccount on comms.twilio.com. There is no `/Accounts/{sid}` path segment. Presumably you use the subaccount's own credentials, or an API key created in the subaccount.

### 5.3 Domain authentication: every step (security/domains, modified 2026-09-25)
1. Go to **Communications** > **Email** > **Domains**, then click **Create authenticated domain** (the **Set up your domain** page opens).
2. Type the domain in **Domain**.
3. Optionally click **Advanced Settings**:
   1. **Use custom return path**, then type the subdomain in **Return path**.
   2. **Use custom DKIM selector**, then type the selector subdomain in **DKIM selector**.
   3. **Enable Valimail monitoring**.
   4. **Auto provision SSL Certificate**.
   5. Click **Next**. The **Install DNS Records** page offers **Automated setup** or **Manual setup**. "Once you select an option, you can't go back and try to select the other option. Twilio Email removes the option from the Console." **[FLAG]** The choice is one-way.

**Automated setup (Entri / Domain Connect):**
1. Click **Automated Setup**. The **Analyzing your domain** modal detects your DNS provider.
2. If the provider is found, you see one button and four links. If it matches, click **Authorize with \<Provider>**. A new window opens the provider's login. Click **Authorize with \<Provider>** again. On the provider's permissions page, click **Give Entri authorization to connect \<your-domain>.**
   - Success shows "**\<your-domain> is now configured!**". Click **Done** to return to **Domains**.
   - Failure shows "**Flow closed**". Click **Try again**.
   - If Domain Connect doesn't work with the provider, the flow falls back to manual setup. The back arrow takes you to **Select your domain provider**.
3. If the wrong provider was detected (the page calls this rare), click **Change provider** and pick from **Select your domain provider**. Or click **Go to our manual setup**.
4. **Supported providers (55):**
   - 123-Reg, Alibaba, All-Inkl, Amazon Route 53, Arsys, Aruba IT, Bluehost, Cloudflare, DigitalOcean, DNSimple, Domain.com
   - DreamHost, Dynadot, Enom, Fasthosts, Gandi, GoDaddy, Greengeeks, Hetzner, Home Pl, HostGator, Hostgator BR
   - Hosting.com, Hostinger, Hostpoint, Hover, Inmotion Hosting, IONOS, iwantmyname, Locaweb, Mijndomein, Name.com, NameBright
   - Namecheap, NameSilo, Netlify, Network Solutions, One.com, Openprovider, OpenSrs, OVH Global, Papaki, Porkbun, Register.com
   - Register.it, Registro, Simply, Spaceship, Squarespace, Strato, TransIP, United Domains DE, Vercel, Web.com, Wix, WordPress, Xneelo
   - Notably missing: Google Cloud DNS and Azure DNS.
5. Mixed naming: the steps say "Entri authorization" and "Domain Connect". Entri is the vendor; Domain Connect is the protocol.

**Manual setup:** The **Configure your domain manually by adding these records** modal shows **4 records** and a dimmed button reading **I have copied 0/4 records**.

| Type | Host | Value |
|---|---|---|
| `CNAME` | `<custom-return-path>` | `<subdomain>.sendgrid.net` |
| `CNAME` | `<dkim-selector>._domainkey` | `<dkim-selector>.domainkey.<subdomain>.sendgrid.net` |
| `CNAME` | `<dkim-selector>2._domainkey` | `<dkim-selector>2.domainkey.<subdomain>.sendgrid.net` |
| `TXT` | `_dmarc.<your-domain>` | `v=DMARC1; p=none;` |

Steps:
1. Click **Log in into your domain provider to manage these settings.**
2. Create a CNAME. In the Console, click **Copy** for the host and paste it, then **Copy** for the value and paste it. The counter goes up.
3. Repeat for all 3 CNAMEs.
4. Create the TXT the same way. The counter reaches 4 and the button becomes clickable.
5. Click **I have added 4/4 records above to my domain's provider**, then **Complete**.

**What the record set tells you** (my reading, beyond the doc):
- Return path (bounce domain / SPF alignment) is a CNAME to sendgrid.net. That implies SPF is handled through the return-path CNAME, with no separate SPF TXT on the root.
- DKIM uses two rotating CNAME selectors (`s` and `s2` style), hosted by SendGrid.
- A starter DMARC record at `p=none` is created.
- **No MX record** and **no link-branding CNAMEs** are listed.
- **[GAP]** Link branding / click-tracking domains aren't documented. "Auto provision SSL Certificate" hints at a branded tracking domain but no record is shown.
- **[GAP]** There are no default return-path or DKIM selector values. SendGrid's defaults are `em####` and `s1`/`s2`; the Twilio Email docs don't confirm that.
- The DKIM selector default isn't stated, and the doc's template uses `<dkim-selector>` / `<dkim-selector>2`.

**Status and editing:**
- The **Domain Authentication** table shows **Verified**, **Pending** (click **Verify** to recheck) or **Failed**.
- Click the Eye icon to open the `<your-domain>` page: **Verify Status**, **Enable Valimail**, **Delete** (confirmation modal: **Delete** / **Cancel**). The doc says "four settings" but lists three. **[CONFLICT]** (minor)
- **[GAP]** No DNS propagation time, no SLA for automated verification, and no limit on the number of domains is documented.
- **Valimail:** a toggle at creation time and later ("Enable Valimail monitoring" / "Enable Valimail"). **[GAP]** Nothing explains what Valimail does here, what it costs, or whether it changes the DMARC record.

### 5.4 First send (getting-started)
```bash
curl -X POST 'https://comms.twilio.com/v1/Emails' \
-H 'Content-Type: application/json' \
-d '{
  "from": {"address": "support@example.com", "name": "Support Team"},
  "to": [{"address": "john.doe@example.com", "name": "John Doe"}],
  "content": {
    "subject": "Your subject line",
    "html": "<p>Your message content in HTML format.</p>",
    "text": "Your message content in plain text."
  }
}' \
-u $TWILIO_API_KEY:$TWILIO_API_SECRET
```
Response `202 Accepted`:
```json
{"operationId": "comms_operation_01h9krwprkeee8fzqspvwy6nq8",
 "operationLocation": "https://comms.twilio.com/v1/Emails/Operations/comms_operation_01h9krwprkeee8fzqspvwy6nq8"}
```
The spec also returns a `Location` header containing the Operation URI.

---

## 6. API surface (comms.twilio.com)

**Base URLs:** `https://comms.twilio.com/v1` (GA) and `https://comms.twilio.com/preview` (preview).

**Source of truth:** `github.com/twilio/comms-oai`, spec files `twilio_comms_v1.json` / `_preview.json`. Title: "Twilio Communications API". The repo was created 2025-07-16 and last pushed 2026-05-11. **[FLAG]** The spec predates the Oct–Dec features (Audience snapshots, for example).

The same API host carries Messages (Bulk Messaging), PushNotifications, Senders and SenderPools. Email is one channel of a unified comms API.

### 6.1 Email operations

| Method | Path | operationId | v1 | preview | Documented in /docs/email |
|---|---|---|---|---|---|
| POST | `/Emails` | SendEmails | yes | yes | yes |
| GET | `/Emails` | ListEmails | yes | yes | yes |
| GET | `/Emails/{emailId}` | FetchEmail | yes | yes | yes |
| GET | `/Emails/Operations` | ListEmailOperations | yes | yes | yes |
| GET | `/Emails/Operations/{operationId}` | FetchEmailOperation | yes | yes | yes |
| POST | `/Emails/Search` | SearchEmails | no | **yes** | no **[GAP]** |
| GET | `/Emails/{emailId}/Receipts` | — | referenced in a description only | — | no **[GAP]** |
| GET | `/Emails/Operations/{operationId}/Errors` | — | referenced in a description only | — | no **[GAP]** |

The stats description in the Operation schema says: "For `Emails` with multiple recipients, use `Receipts` e.g. `GET /Emails/{emailId}/Receipts`" and "Get `Errors` with `GET /Emails/Operations/{operationId}/Errors`". Neither endpoint exists in the spec. The description also has a typo: `GET /Email/{emailId}`.

**Not available on comms.twilio.com (no endpoints in v1 or preview):**
- Domains / domain authentication, Suppressions, IP addresses / IP pools, Settings, Templates, API keys
- Webhooks / event callbacks, Email Logs, Stats / Insights
- **Cancel** for scheduled sends: statuses include `CANCELED` ("canceled through an API request") but there is no cancel or delete endpoint. **[GAP] [CONFLICT]**
- **[GAP]** No status callback or webhook for Twilio Email is documented, and no Event Streams email event types. You track sends only by polling the Operation and Email resources, or in the Console (Logs/Insights). The deferrals page mentions an "Event Webhook", which is SendGrid's.

### 6.2 Senders (shared comms resource)
`GET /Senders?channel=EMAIL` (channel enum: SMS, RCS, **EMAIL**, WHATSAPP, PUSH; status: ACTIVATED/DEACTIVATED).
- Sender fields: `id` (`comms_sender_…`), `displayName` ("might be visible to recipients in certain communications, such as Email"), `address`, `channel`, `status`, `tags`, `createdAt`, `updatedAt`.
- Spec examples show `"channel": "EMAIL", "address": "support@example.com", "displayName": "Cool Support"`.
- Other endpoints: `GET /Senders/{senderId}`, `POST /Senders/Search`, `POST /Senders/Resolve`, plus SenderPools CRUD.
- Senders can return `409` with `Retry-After`.
- **[GAP]** The Email docs never mention Senders or SenderPools, or how a verified email sender appears as a `comms_sender`. `SendEmails.from` takes an address and name, not a sender ID.

### 6.3 ID formats (spec patterns)
- Email: `comms_email_[0-7][a-hjkmnpqrstv-z0-9]{25,34}` (ULID-style, Crockford base32)
- Operation: `comms_operation_…`
- Profile: `mem_profile_…`
- Memory Store: `mem_store_…`
- Audience: `aud_audience_…`
- Snapshot: `aud_snapshot_…` (docs only)
- Session: `comms_session_…`
- Sender: `comms_sender_…`

---

## 7. Send Email: `POST /v1/Emails` full request schema

Fully parsed from the reference page's embedded schema and cross-checked against the OpenAPI spec. Content type is `application/json`. Required top-level fields: `from`, `to`, `content`.

### 7.1 `from` (required), EmailAddressSender
- `address` (required, `format: email`)
- `name` (**required**: "The name is required for senders.")
- **[CONFLICT]** Docs examples always include `name`, but nothing in the prose says it's mandatory. The response-side `EmailAddress` makes `name` optional. Unicode isn't supported in `from`.

### 7.2 `to` (required, array, 1–10,000 items)
Each item is one of these shapes:

| Shape | v1 | preview | Fields |
|---|---|---|---|
| SendEmailsAddressRecipient | yes | yes | `address` (req, email), `name`, `variables` {string:string} |
| SendEmailsProfileRecipient | yes | yes | `profileId` (req, `mem_profile_…`), `memoryStoreId` (req, `mem_store_…`), `variables` |
| Audience recipient | no | yes | `audienceId` (req, `aud_audience_…`), `variables` |
| Group recipient | no | yes | `group` (req, array of EmailAddress or ProfileRecipient), `variables` (one set for the group) |
| Audience Snapshot | no (not in spec) | documented in Audiences docs | `audienceSnapshotId` (`aud_snapshot_…`) |

- **Profile recipients** pull from Twilio Conversation Memory (Memory Store). The v1 schema says trait references look like `${Twilio.Profile.dateLastPurchase}`, `${Twilio.Profile.firstName}`, `${Twilio.Profile.myCustomField}`.
  - **[CONFLICT]** The Audiences docs (Dec 2026) use `${profile.trait.<Group>.<field>}` and `${profile.address.email}` (CEL). Two different expression syntaxes are documented.
- **Audience rules** (bulk-messaging/audiences, preview):
  - An `audienceId` or `audienceSnapshotId` must be the **only** entry in `to`. Mixing returns `400`.
  - The 10,000 cap applies to array length, not audience size.
  - Expressions are validated synchronously (400). Semantic re-checks happen asynchronously and fail per recipient in the Operation.
  - The documented email example posts to **`https://comms.twilio.com/preview/Emails`**. **[FLAG]** Audiences are Private Beta.
- **No `cc`, `bcc` or `replyTo` fields exist** in v1 or preview. `Reply-To`, `CC` and `BCC` are also on the list of headers you can't override, so you can't set them via `content.headers` either. **[GAP]** The docs never explain how to set Reply-To. It is a significant functional gap compared with SendGrid.

### 7.3 `content` (required), one of: EmailHtmlContent
- `subject` (**required**). Liquid-templatable.
- `html` (**required**). Liquid-templatable.
- `text` (optional). If omitted, "Twilio will auto-create one from your HTML email body." Liquid-templatable.
- `attachments[]` (optional): `filename` (req, ≥1 char), `contentType` (req, MIME, ≥1 char), `content` (req, base64, `format: byte`), `cid` (optional, inline `<img src="cid:…">`).
- `headers` {string:string} (optional). Liquid-templatable. **Can't override:** `x-sg-id`, `x-sg-eid`, `received`, `dkim-signature`, `Content-Type`, `Content-Transfer-Encoding`, `To`, `From`, `Subject`, `Reply-To`, `CC`, `BCC`.
- **[CONFLICT]** One code sample omits `subject` (mail-send "Tags" sample has subject; the IP-pool example has subject; the scheduled sample omits text). The overview confirms "The `content` object requires the `subject` and `html` fields."
- **[GAP]** Text-only email (no html) isn't supported by the schema; html is required. AMP isn't supported. There are no stored templates: the schema mentions a "pre-stored Content template" in the `variables` description, but there is no template ID field for email.

### 7.4 Other top-level fields
- `tags` {string:string}: max 10 pairs, key ≤128, value ≤256, `^[a-zA-Z0-9._~-]+$`. **Liquid-templatable** (per-recipient tag values). Filter in List with `?tags=key1:value1;key2:value2;` (AND semantics). The query pattern allows 1–10 pairs, each followed by `;`.
- `schedule.sendAt` [string]: RFC 3339, one value, ≤7 days ahead. The overview tip: send at off-peak minutes (10:53 rather than 11:00) to lower deferrals.
- `ipPoolName` string (2–64 chars): "If not specified, all dedicated IPs associated with your account will be considered for sending. IP pools are only available to accounts with dedicated IPs." **Liquid-templatable** (per-recipient pool routing). The pool is created in Console Settings > IP Addresses > IP pools.

### 7.5 Fields that don't exist
There is no field for:
- Tracking settings (open, click or subscription tracking toggles). **[GAP]** The unsubscribes concept page says "With the Twilio subscription tracking functionality turned on, Twilio injects unsubscribe links", but there is no API field or Console toggle for it.
- Categories, `asm` / unsubscribe groups, `sendAt` cancellation, batch IDs, sandbox or test mode, `customArgs`, idempotency keys, or a status-callback URL. Idempotency isn't mentioned in the spec at all. **[GAP]**

### 7.6 Size limits: conflicting statements
- The overview and the Email resource prose say 10 MB including attachments.
- The schema description on `attachments[].content` (in both the docs page and the OpenAPI spec) says "Your full request must not exceed **5 MB** in size."
- **[CONFLICT]** Plan for 5 MB to be safe, or test it.

### 7.7 Request examples in the spec and docs
The spec includes these named examples: SendSimpleEmail, SendFromToDirectEntitiesWithPersonalization, SendAScheduledEmail, SendWithCustomHeaders, SendWithIPPool (`"ipPoolName": "transactionalPool"`), and SendTemplateWithHeadersAndIPPool (`"ipPoolName": "marketingPool"` plus tags). The Mail Send guide adds single recipient, multiple recipients, Liquid variables, schedule, custom headers (`X-Campaign-ID`, `X-Customer-Segment`, `X-Priority`) and tags (`campaign`, `edition`).

---

## 8. Responses, statuses, errors

### 8.1 202 body
`operationId` (`comms_operation_…`) and `operationLocation` (URI), plus a `Location` header.

### 8.2 Operation resource: `GET /v1/Emails/Operations/{operationId}`
- **Properties:**
  - `id`
  - `status`: `SCHEDULED | PROCESSING | COMPLETED | CANCELED`
  - `stats`: `total`, `recipients`, `attempts`, `queued`, `sent`, `scheduled`, `delivered`, `opened`, `undelivered`, `failed`, `canceled`
  - `createdAt`, `updatedAt`
- **Stats semantics (spec):**
  - `total` is the Email resources created.
  - `recipients` is the recipients targeted.
  - `attempts` is the sending attempts.
  - `opened` counts unique recipients.
  - `failed` means failed during processing; it points at the undocumented `/Errors` endpoint.
- **List Operations:** `GET /v1/Emails/Operations?startDate&endDate&status&pageToken&pageSize`.
- **Retention:** "Data retention is limited to 7 days after creation."
- **[GAP]** No operation `FAILED` status is defined. The docs don't say what COMPLETED means when every email failed.

### 8.3 Email resource
- **Fetch:** `GET /v1/Emails/{emailId}` returns EmailBase plus `content` (resolved):
  - `subject`, `text` (**required** in the response), `html`
  - `attachments[]` as Media: `fileName`, `fileSize`, `mimeType` (default `text/plain`), `contentReference.temporaryUrl` + `expiresAt`, `createdAt`, `updatedAt`, `deletedAt`
  - You can retrieve the rendered content per email.
- **EmailBase fields:** `id`, `from` {address, name}, `to[]` {address, name}, `status`, `related[]` {name, id, uri}, `tags`, `scheduledFor` (nullable), `createdAt`, `updatedAt`, `deletedAt` (nullable).
  - `related[].name` enum: EMAIL, MESSAGE, PUSH_NOTIFICATION, SESSION, MEDIA, SENDER, SENDER_POOL, OPERATION, ENGAGEMENT, CREDENTIAL, PUSH_NOTIFICATION_APP, PUSH_NOTIFICATION_USER, DEVICE_REGISTRATION.
- **List:** `GET /v1/Emails` returns `emails[]` (EmailMetadata, no content) plus `pagination` {`next` (nullable token), `self`}. Pass the token as `pageToken`.
  - Query parameters: `operationId`, `startDate`, `endDate` (date-time), `status`, `tags` (`k:v;k:v;`), `pageToken`, `pageSize` (1–1000, default 50).
  - Example: `GET /Emails?operationId=…&startDate=2024-01-15&endDate=2024-01-15&status=SCHEDULED&tags=key_1:value;key_2:value;&pageToken=pageToken&pageSize=50`.
- **Search (preview only):** `POST /preview/Emails/Search?pageToken&pageSize`. Body fields: `operationId`, `sessionId`, `startDate`, `endDate`, `profile` (mem_profile ID), `address` ("sent or received from an address"), `status`, `tags`.
- **Email status enum** (overview and spec):

| Status | Meaning |
|---|---|
| `SCHEDULED` | scheduled for future delivery |
| `QUEUED` | queued for sending |
| `SENT` | sent to recipient's mail server |
| `DELIVERED` | recipient server confirmed delivery |
| `UNDELIVERED` | sent but not delivered |
| `OPENED` | recipient opened |
| `FAILED` | failed during processing in Twilio |
| `CANCELED` | canceled through an API request |
| `INBOUND` | received by Twilio from an external source |

- **[GAP]** `INBOUND` implies inbound email (and the spec says "send and receive"), but no inbound or parse feature is documented for Twilio Email. There is no MX record in the domain setup.
- **[GAP]** The docs don't say whether the status can go back (for example OPENED after DELIVERED is terminal) or whether bounces map to UNDELIVERED. Click status doesn't exist.

### 8.4 Errors (api/errors, 2026-05-06; spec)

| Code | Docs action | Spec |
|---|---|---|
| 202 | Accepted, Operation created | Location header |
| 400 | Malformed or ambiguous. Read the body for validation errors | TwilioErrors |
| 404 | Resource not found (verify the ID) | Fetch only |
| 429 | Too Many Requests. Retry after `Retry-After` | `Retry-After` header (seconds, string) |
| 500 | Server-side issue. **"Don't retry the request."** | "The request should not be retried." |
| 503 | Temporarily unavailable. Retry after `Retry-After` | `Retry-After` header |
| 409 | (Senders / SenderPools only) conflict; retry after `Retry-After` | — |

- **Error body:** `{"errors":[{"code": <int Twilio error code>, "message": "...", "infoUrl": "https://www.twilio.com/docs/api/errors/...", "context": "<JSON path to errant field or null>"}]}`.
- Validation is "strict", and Twilio "returns as many issues as possible in a single response".
- **[CONFLICT]** The docs say don't retry 500. The twilio-email-send plugin skill says "Retry with backoff". Follow the docs.
- **[GAP]** No Twilio error-code numbers are listed for Email (unlike Messaging's 21xxx and 30xxx codes). There is no 401 documentation and no rate-limit values.

---

## 9. Liquid templating

- **Engine:** "You can use **LiquidJS** templating in the `subject`, `text`, and `html` fields" (overview). The schema also marks `headers`, `tags` and `ipPoolName` as Liquid-templatable, and links to Shopify Liquid docs.
- **Variables:** For each `{{ var }}`, "include a matching key in the `variables` object for every recipient in the `to` array". Variable values are strings ({string:string}).
- **Filters and tags shown in the docs:**
  - `{{ firstName | default: 'there' }}`
  - `{{ lastName | default: '' }}`
  - `{% if favoriteColor == 'red' %}…{% endif %}`, plus `unless`, shown on the Bulk Messaging personalization page ("any Liquid filter or control flow supported in a standard Bulk Messaging send")
  - The Audiences page says to "apply Liquid filters" to format numbers and currency.
- **Shell-quoting gotcha in the samples:** the curl examples write `'\''there'\''` to embed single quotes inside a single-quoted JSON body.
- **Missing-variable behavior:**
  - **[GAP]** For direct address recipients, the docs don't say what happens when a variable is missing. They imply rendering continues and recommend `default` ("Provide a default value for every variable to ensure that the message renders correctly", Bulk Messaging personalization).
  - **[CONFLICT]** For Audience recipients:
    - `/docs/audiences/bulk-messaging-and-email` (2026-12-09) says: "If a profile doesn't have the trait key at all, the send fails for that recipient, and the failure appears in the Operation. The Liquid `default` filter doesn't cover this case." It recommends adding `has(profile.trait.X)` to the audience criteria. If the key exists but is empty, `default` works.
    - `/docs/bulk-messaging/audiences` (same date) says: "If the trait is missing, the `default` filter falls back to `Valued Customer`."
- **Two-layer templating (Audience / Profile):** Expressions like `${…}` (CEL) resolve server-side once per profile, then Liquid renders `{{ … }}`.
- **[GAP]** There is no list of supported or blocked LiquidJS tags and filters, no strict-mode setting, no escaping or auto-HTML-escape policy, and no limit on template size.
- **Not Handlebars:** `{{#if}}` / `{{#each}}` is SendGrid syntax.

---

## 10. SDKs and code samples

- **The docs guides (index, getting-started, mail-send) show curl only**, with API key auth.
- **The API reference pages show samples in 8 languages** for every operation, using new "Twilio Comms" SDKs. These are **not** the classic `twilio` helper libraries.

| Lang | Import / client | Send call |
|---|---|---|
| TypeScript/Node | `import { TwilioClient } from "twilio-comms"`; `new TwilioClient({ accountId: "TWILIO_ACCOUNT_SID", authToken: "TWILIO_AUTH_TOKEN" })` | `await client.emails.send({ from, to, content })`. Also `client.emails.list({...})` and `client.emails.fetchOperation("comms_operation_…")` |
| Python | `from twilio_comms import TwilioComms`; `TwilioComms(account_id=..., auth_token=...)` | `client.emails.send(from_={...}, to=[...], content={... "attachments":[{"filename","content_type","content"}]})`. Note the `from_` keyword and snake_case `content_type` |
| C# | `using Twilio.Comms;` `new TwilioComms(accountId:, authToken:)` | `EmailsSendRequest { From = new EmailAddressSender{...}, To = List<OneOf<EmailsSendRequestToItemAddress, EmailsSendRequestToItemMemoryStoreId>>, Content = new EmailHtmlContent{...} }` |
| Java | `com.twilio.sdk.TwilioComms`, `resources.emails.requests.EmailsSendRequest`, `types.EmailAddressSender`, `EmailHtmlContent`, `EmailStatus`, `CommunicationOperationStatus` | `client.emails().list(...)` |
| Go | package `twiliocomms` (`twiliocomms.String(...)`, `CommunicationOperationStatusScheduled.Ptr()`) | — |
| PHP | `new TwilioComms(accountId:, authToken:)`, `Twilio\Comms\Types\CommunicationOperationStatus` | `new EmailsSendRequest([...])` |
| Ruby | `require "twiliocomms"`; `TwilioComms::Client.new(account_id:, auth_token:)` | — |
| curl | `-u $TWILIO_ACCOUNT_SID:$TWILIO_AUTH_TOKEN` | — |

- **[FLAG] [GAP]** On 2026-12-11, `twilio-comms` returned **Not Found** on npm, and `twilio-comms` / `twilio_comms` returned **Not Found** on PyPI. I found no public GitHub SDK repo; only the `twilio/comms-oai` spec repo exists. The SDK samples look generated (Fern-style naming: `EmailsSendRequestToItemMemoryStoreId`) for SDKs that aren't publicly released, or are published under other names. **For the booklet, plain HTTP (curl, fetch, requests) is the only verifiable path.**
- **[GAP]** Classic `twilio-node` and `twilio-python` have no documented Email support. The Twilio CLI's `twilio email:send` uses **SendGrid** (`SENDGRID_API_KEY`), not Twilio Email.
- The sample SDK snippets use 2024 dates (`startDate: new Date("2024-01-15T09:30:00Z")`) and placeholder values (`content: "content"`). They are illustrative only.
- **Minimal Node (plain fetch) pattern** consistent with the docs (my construction, not a Twilio sample):
  ```js
  const auth = Buffer.from(`${process.env.TWILIO_API_KEY}:${process.env.TWILIO_API_SECRET}`).toString('base64');
  const r = await fetch('https://comms.twilio.com/v1/Emails', {method:'POST',
    headers:{'Authorization':`Basic ${auth}`,'Content-Type':'application/json'},
    body: JSON.stringify({from:{address:'support@example.com',name:'Support'},
      to:[{address:'jane@example.com',variables:{firstName:'Jane'}}],
      content:{subject:'Hi {{ firstName }}',html:'<p>Hi {{ firstName | default: "there" }}</p>'}})});
  // 202 -> {operationId, operationLocation}; poll operationLocation
  ```
- **Python (requests) equivalent:** `requests.post(url, json=payload, auth=(API_KEY, API_SECRET))`.

---

## 11. Accounts, subaccounts, IAM, Organizations

- **Account model:** Twilio Email uses standard Twilio accounts and subaccounts. The GA changelog includes "Subaccount management for segmenting email traffic".
- **Subaccount touchpoints in the docs:**
  - Dedicated IP → **Subaccounts enabled** tab → **Assign subaccounts**.
  - Overflow behavior **Allow subaccount override**.
  - Nov 10 changelog: fallback configurable "both on the account and the subaccount level".
  - Aug 6 changelog: "assigning specific IPs directly to sub-accounts".
- **Trial and free units** are pooled at the parent account.
- **Creating subaccounts in the new Console:** **Settings > Account settings > Subaccount management > Create new subaccount**, enter a name, then **Create subaccount**. Twilio recommends one subaccount per customer for ISVs.
- **Organizations:** **Settings > Organization settings > Accounts**. Roles (Owner/Admin/Standard), managed users, SSO and SCIM (the SCIM API went GA on Mar 29 2026).
- **[GAP]** There are no Email-specific roles or permissions (for example, who can buy IPs or edit DNS). It isn't documented whether domains, suppressions, settings and IP pools are per account, per subaccount, or inherited. Suppression scope across subaccounts is undocumented.
- **Security guidance (secure-account, 2026-07-17):**
  - Store keys in a vault or `.env`, never in GitHub, and never run production in `debug` mode.
  - If a key is exposed for any length of time, rotate it and delete the old one.
  - Rotate keys **at least once a quarter** and delete unused keys.
  - **IPAM (IP Access Management)** rejects Console logins from IPs that aren't allowlisted.
  - Turn on **2FA** and **SSO** (Okta, Microsoft AD).
  - Keep CMS plugins patched (WordPress, Joomla, Drupal).
- **Restricted API keys:** Email/Comms isn't in the permission catalog (page modified 2026-12-11). **[GAP]**
- **Unified login:** The Twilio Login also covers SendGrid and Segment. The Product Switcher jumps between Consoles. With linked credentials you're signed in automatically.

---

## 12. Dedicated IPs, pools, warm-up (Console-managed; API = `ipPoolName`)

- **Shared pools (default):**
  - Max **1,000,000 emails/month per account**.
  - No warm-up needed.
  - Twilio routes accounts across shared pools of varying quality based on their sending practices.
  - Possible delays. The docs call shared pools "poorly suited to transactional messages" in general, but say that if transactional volume is low or sporadic, a shared pool "typically delivers stronger inbox placement".
- **Dedicated:**
  - Up to **5 per account**, at extra monthly cost.
  - Gives reputation isolation, lower latency, and lets you segment traffic with pools.
  - Needs warm-up and consistent volume over rolling 30-day windows.
  - Reputation repair can take 4+ weeks.
- **Automated warm-up:**
  - An IP that hasn't sent in more than 30 days needs warming again.
  - The hourly limit by warm-up day starts at day 0: 20/h, day 5: 108, day 10: 579, day 12: 1,000.
  - Then day 13: 1,587, day 20: 16,734, day 25: 89,998, day 30: 484,029.
  - Then day 35: 2,603,222, day 39: 10,000,539, day 41: 19,601,056.
  - "Upon completion of day 41… automated warmup removes these IP addresses" (from warm-up). That matches the Aug 6 changelog's "41-day warm-up".
- **Overflow during warm-up:** traffic goes first to other available IPs, then to shared pools (with volume limits), then retries for 72 h ("quick retries, then approximately every 15 minutes").
  - **[CONFLICT]** vs SendGrid: SendGrid's May 2025 changelog says automated warmup **no longer** overflows to shared IPs. Twilio Email does overflow to shared pools if configured ("Default pool, then shared IPs"). This is a genuine product difference worth calling out.
- **Manual warm-up:** follow the Twilio IP Warmup Schedule PDF (`docs-resources.prod.twilio.com/documents/Generic_IP_Warmup_Schedule.pdf`).
- **[GAP]** The docs don't cover reverse DNS or linking a domain to an IP, IP region choices, or how many IPs a purchase adds at a time.

---

## 13. Docs tree inventory (twilio.com/docs/email)

Every page found. The sitemap omits the `/email/api/*` pages, which I found via in-page links.

| Path | dateModified | Content |
|---|---|---|
| /docs/email | 2026-08-20 | Landing page. curl tutorial. Links. (Doesn't link Insights.) |
| /docs/email/api/getting-started | 2026-08-20 | Prerequisites, Basic auth with API key, first send |
| /docs/email/api/overview | 2026-07-17 | Async ops, statuses, Liquid, schedule, attachments, pagination, tags, limits, validation |
| /docs/email/api/mail-send | 2026-08-20 | Single, multiple, variables, schedule, headers, tags |
| /docs/email/api/errors | 2026-05-06 | Status codes |
| /docs/email/api/reference/mail-send-resource | 2026-06-05 | Email resource: Send, Fetch, List (8-language samples) |
| /docs/email/api/reference/email-operation-resource | 2026-05-06 | Operation resource: Fetch, List |
| /docs/email/security/domains | 2026-09-25 | Domain authentication (automated or manual) |
| /docs/email/logs | 2026-11-05 | Email Logs Console |
| /docs/email/insights | 2026-11-05 | Email Insights Console |
| /docs/email/suppressions | 2026-07-17 | Suppression lists Console |
| /docs/email/settings | **2026-12-10** | Event, IP Addresses, Address Allow List |
| /docs/email/concepts | 2026-05-06 | Security → reputation → deliverability |
| …/concepts/security/email-authentication | 2026-07-17 | SPF / DKIM / DMARC |
| …/concepts/security/secure-account | 2026-07-17 | Keys, IPAM, 2FA, SSO |
| …/concepts/security/tls | 2026-05-06 | TLS |
| …/concepts/security/abuse-awareness | 2026-07-17 | Phishing, snowshoeing, DKIM replay, subscription bombing |
| …/concepts/reputation/establish-maintain-reputation | 2026-07-17 | Reputation |
| …/concepts/reputation/shared-ip-addresses | **2026-12-10** | Shared vs dedicated (1M/month, 5 IPs) |
| …/concepts/reputation/warm-up-ip-addresses | 2026-08-07 | Warm-up schedule |
| …/concepts/reputation/spam-reports-and-fbls | 2026-07-17 | Feedback loops |
| …/concepts/deliverability/deferrals | 2026-05-06 | Deferral types, 72 h retry |
| …/concepts/deliverability/blocklists | 2026-07-17 | Blocklists (uses SendGrid plan names) |
| …/concepts/deliverability/blocklist-provider-insights | 2026-10-08 | Common blocklists |
| …/concepts/deliverability/unsubscribes | 2026-05-06 | Global and group unsubscribes |
| …/concepts/inbox-provider-insights (+ /apple, /comcast, /google, /microsoft, /orange, /yahoo) | 2026-05-06 (comcast 07-17) | Provider requirements |
| …/concepts/industry-changelog | 2026-05-06 | Industry changes |

**Related pages outside the tree:**
- /docs/usage/trials/try-out-email (2026-10-20)
- /docs/usage/trials (2026-12-03)
- /docs/audiences/bulk-messaging-and-email (2026-12-09, Private Beta)
- /docs/bulk-messaging/audiences (2026-12-09)
- /docs/bulk-messaging/personalization (2026-08-20; Bulk Messaging is **Public Beta**)
- /docs/iam/api-keys/restricted-api-keys (2026-12-11)
- /docs/usage/new-twilio-console (2026-08-31)
- /docs/usage/how-do-i (2026-09-25)

Pages I probed that **don't exist (404)**: /docs/email/ip-addresses, /dedicated-ips, /ip-pools, /senders, /cohorts, /api/liquid, /api/templates, /pricing, /faq, /api/rate-limits, /subaccounts, /changelog. Deliverability and insights topics are covered in passes 2–3.

---

## 14. Conflicts (consolidated)

1. **Auth:** The guides say API key SID:secret. The reference and SDK samples say Account SID:Auth Token. The spec accepts both.
2. **Request size:** 10 MB (overview, reference prose) vs 5 MB (schema `attachments.content` description, OpenAPI).
3. **GA date:** May 5 2026 (changelog) vs May 6 2026 (press release).
4. **Trial:** "100 free emails per day" for 30 days (pricing FAQ) vs 3,000 free email units (trial docs). Post-upgrade adds another 3,000.
5. **Trial API:** uses a `body` parameter (a template choice). The v1 schema has `content`, not `body`.
6. **Cohorts vs Audiences:** the Oct 14 changelog says "Twilio Cohorts… CohortID". The Dec 2026 docs say "Twilio Audiences… `audienceId`" (Private Beta, `/preview/Emails`).
7. **Missing-trait behavior:** "send fails for that recipient; default doesn't cover it" (audiences/bulk-messaging-and-email) vs "default filter falls back" (bulk-messaging/audiences).
8. **Profile trait syntax:** `${Twilio.Profile.firstName}` (v1 schema) vs `${profile.trait.Contact.firstName}` (Audiences docs).
9. **500 retry:** docs and spec say don't retry. The plugin skill says retry with backoff.
10. **Console navigation:** Logs and Insights are under **Monitor**, not Communications > Email (the brief assumed otherwise). The Suppressions path is undocumented.
11. **Statuses:** API Email statuses (QUEUED/SENT/DELIVERED/…) vs Console Log statuses (Processed/Deferred/Bounced/Dropped/Blocked). No mapping is documented.
12. **"No plans" (pricing) vs "Trial and Essentials / Pro and Premier plans"** (blocklists concept page).
13. **Transactional only** (pricing FAQ features answer) vs "transactional and marketing" (docs).
14. **`CANCELED` status** says "canceled through an API request", but no cancel endpoint exists.
15. **Settings page:** "two email settings" but three tabs. "one Dedicated IP address called `default`" is probably a pool. Domain edit page: "four settings" lists three.
16. **`from.name`** is required in the schema but presented as optional nowhere and required nowhere in the prose. The response-side name is optional.
17. **Warm-up overflow:** Twilio Email can overflow to shared pools. SendGrid automated warmup stopped shared-pool overflow on Jun 23 2025.
18. **Console host:** docs say `1console.twilio.com`. The plugin skill says `console.twilio.com`.

## 15. Gaps (consolidated)

- No numeric API rate limits.
- No Email-specific Twilio error codes.
- No 401/403 documentation.
- No idempotency mechanism.
- No `cc`, `bcc` or `replyTo`, and those headers can't be set via `headers` either.
- No tracking-settings controls (open, click, subscription) in the API or the documented Console.
- No webhooks, status callbacks or Event Streams for email events. Tracking is polling or Console only.
- No REST APIs for domains, suppressions, IPs/pools, settings, logs or stats on comms.twilio.com.
- No cancel endpoint for scheduled sends.
- No stored templates or template ID for email.
- `/Emails/{id}/Receipts` and `/Emails/Operations/{id}/Errors` are referenced but undocumented.
- `POST /preview/Emails/Search` is in the spec only.
- SDKs `twilio-comms` / `twilio_comms` aren't on npm or PyPI. No classic helper-library support.
- Restricted API keys don't list Email/Comms permissions.
- How to target a subaccount via the API, and the scope of domains and suppressions across subaccounts, are undocumented.
- Console log retention is undocumented. API retention is 7 days.
- Dedicated IP price and region list are unpublished.
- No link branding / tracking-domain records, no MX or inbound parse despite the `INBOUND` status, and no default return-path or DKIM selector values.
- Valimail feature details and cost are undocumented.
- The Suppressions Console path and a Senders Console page are undocumented. How a verified email sender appears in `/v1/Senders` (channel `EMAIL`) isn't explained.
- No supported LiquidJS tag/filter list. No missing-variable behavior for direct recipients.
- No EU or data-residency statement for Twilio Email.

---

## Sources

Dates shown are dateModified from page front-matter, or the entry date for changelog pages. All retrieved 2026-12-11.

- https://www.twilio.com/docs/email (2026-08-20)
- https://www.twilio.com/docs/email/api/getting-started (2026-08-20)
- https://www.twilio.com/docs/email/api/overview (2026-07-17)
- https://www.twilio.com/docs/email/api/mail-send (2026-08-20)
- https://www.twilio.com/docs/email/api/errors (2026-05-06)
- https://www.twilio.com/docs/email/api/reference/mail-send-resource (2026-06-05)
- https://www.twilio.com/docs/email/api/reference/email-operation-resource (2026-05-06)
- https://www.twilio.com/docs/email/security/domains (2026-09-25)
- https://www.twilio.com/docs/email/logs (2026-11-05)
- https://www.twilio.com/docs/email/insights (2026-11-05)
- https://www.twilio.com/docs/email/suppressions (2026-07-17)
- https://www.twilio.com/docs/email/settings (2026-12-10)
- https://www.twilio.com/docs/email/concepts (2026-05-06)
- https://www.twilio.com/docs/email/concepts/security/email-authentication (2026-07-17)
- https://www.twilio.com/docs/email/concepts/security/secure-account (2026-07-17)
- https://www.twilio.com/docs/email/concepts/security/tls (2026-05-06)
- https://www.twilio.com/docs/email/concepts/security/abuse-awareness (2026-07-17)
- https://www.twilio.com/docs/email/concepts/reputation/establish-maintain-reputation (2026-07-17)
- https://www.twilio.com/docs/email/concepts/reputation/shared-ip-addresses (2026-12-10)
- https://www.twilio.com/docs/email/concepts/reputation/warm-up-ip-addresses (2026-08-07)
- https://www.twilio.com/docs/email/concepts/reputation/spam-reports-and-fbls (2026-07-17)
- https://www.twilio.com/docs/email/concepts/deliverability/deferrals (2026-05-06)
- https://www.twilio.com/docs/email/concepts/deliverability/blocklists (2026-07-17)
- https://www.twilio.com/docs/email/concepts/deliverability/blocklist-provider-insights (2026-10-08)
- https://www.twilio.com/docs/email/concepts/deliverability/unsubscribes (2026-05-06)
- https://www.twilio.com/docs/email/concepts/inbox-provider-insights (2026-05-06), plus /apple, /google, /microsoft, /orange, /yahoo (2026-05-06) and /comcast (2026-07-17)
- https://www.twilio.com/docs/email/concepts/industry-changelog (2026-05-06)
- https://www.twilio.com/docs/usage/trials/try-out-email (2026-10-20)
- https://www.twilio.com/docs/usage/trials (2026-12-03)
- https://www.twilio.com/docs/usage/new-twilio-console (2026-08-31)
- https://www.twilio.com/docs/usage/how-do-i (2026-09-25)
- https://www.twilio.com/docs/iam/organizations/managed-accounts
- https://www.twilio.com/docs/iam/api-keys/restricted-api-keys (2026-12-11)
- https://www.twilio.com/docs/audiences (2026-12-09)
- https://www.twilio.com/docs/audiences/bulk-messaging-and-email (2026-12-09)
- https://www.twilio.com/docs/bulk-messaging (2026-09-17)
- https://www.twilio.com/docs/bulk-messaging/audiences (2026-12-09)
- https://www.twilio.com/docs/bulk-messaging/personalization (2026-08-20)
- https://www.twilio.com/docs/bulk-messaging/operations-and-message-tracking (2026-08-20)
- https://www.twilio.com/docs/sitemap.xml
- https://github.com/twilio/comms-oai (spec/json/twilio_comms_v1.json, twilio_comms_preview.json; repo pushed 2026-05-11)
- https://www.twilio.com/en-us/products/email-api/twilio-pricing ("Pricing current as of October 2026")
- https://www.twilio.com/en-us/pricing and https://www.twilio.com/en-us/pricing/current-rates
- https://www.twilio.com/en-us/changelog/twilio-email-ga (May 5 2026)
- https://www.twilio.com/en-us/changelog/new-twilio-console-is-now-generally-available (May 5 2026)
- https://www.twilio.com/en-us/press/releases/twilio-s-next-generation-platform--an-infrastructure-layer-for-e (May 6 2026)
- https://www.twilio.com/en-us/changelog/push-notifications-api---private-beta (May 6 2026)
- https://www.twilio.com/en-us/changelog/dedicated-ips (Aug 6 2026)
- https://www.twilio.com/en-us/changelog/twilio-cohorts-for-native-list-building-and-bulk-messaging (Oct 14 2026)
- https://www.twilio.com/en-us/changelog/email-insights-is-now-generally-available (Nov 5 2026)
- https://www.twilio.com/en-us/changelog/multiple-ip-purchase-and-ip-overflow-logic (Nov 10 2026)
- https://www.twilio.com/en-us/changelog/email-logs-new-filters-and-text-search (Nov 12 2026)
- https://www.twilio.com/en-us/changelog/changes-to-automated-ip-warmup (May 16 2025, SendGrid, for contrast)
- https://www.twilio.com/en-us/changelog.feed.xml
- https://registry.npmjs.org/twilio-comms and https://pypi.org/pypi/twilio-comms/json (both Not Found, 2026-12-11)
- Local reference, not a Twilio doc: ~/.claude/plugins/marketplaces/twilio/skills/twilio/twilio-email-send/SKILL.md
