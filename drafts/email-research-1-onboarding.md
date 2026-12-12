# Report: SendGrid Email API onboarding guide

Research date: 2026-12-11. Method: raw markdown of each page pulled from twilio.com/docs (append `.md` to any docs URL), with `dateModified` read from each page's front matter. Milestone pages are covered in full. Every page a milestone links to directly was also read, plus a few adjacent pages the brief asked about (tracking, mail settings, sandbox mode, Single Sender, IP Pools, EU data residency, the warmup PDF).

Conventions: "FLAG:" means dated, deprecated, internally inconsistent, or likely wrong. "CONFLICT:" means two Twilio docs disagree. "GAP:" means the brief asked about it but the guide does not cover it.

---

## 0. Guide structure (hub page)

Source: https://www.twilio.com/docs/sendgrid/onboarding/email-api (modified 2026-07-23). Author: "Twilio Developer Education Team".

- The guide is built for a **direct brand**, meaning a company that sends email to its own customers. The Foundations and Strategy pages repeat a note that the architecture "is not ideal for an ISV." They point to an ISV architecture on the SendGrid blog (sendgrid.com/blog/preparing-to-onboard-twilio-sendgrid-email-application).
- Stated goals: understand email at its foundation; architect a program that scales; build and integrate with SendGrid; monitor performance and strategy; and "to improve your deliverability, meet Affirmative Consent requirements." That last item links to the glossary page /docs/sendgrid/glossary/affirmative-consent.
  - GAP: none of the four milestone pages discusses Affirmative Consent. It appears only on the hub page and in the glossary entry (see section 9.6).
- The four milestones run in order, but the guide says teams can "choose your ideal starting place and skip around."
  1. Email Foundations
  2. Evaluate and Plan Your Strategy
  3. Build and Test Your Application. The tagline is "you will have sent your first email and be ready to send your next million."
  4. Monitor and Optimize
- All four milestone pages carry the same modified date, **2026-07-23T16:57:51Z**. That looks like a bulk re-publish, so it does not prove the content was reviewed then. Several of the linked pages are older (see the source list).
- Requirement tags: milestone 3 marks each action **required**, **recommended**, or **optional**. Milestone 4 uses a "Necessity" column instead.

Overall process checklist, from Foundations Step 3:
- Foundations: learn how email works; review sending options (Web API, SMTP, Marketing Campaigns); understand onboarding.
- Strategy: align the team on development strategy; develop the target account architecture.
- Build: set up the account → manage Subusers → complete authentication → configure settings → integrate and test Mail Send → warm up IPs.
- Monitor: monitor the program; hone content strategy; optimize deliverability.
- "Many of these steps can be completed by non-technical team members." The guide flags the steps where a developer helps.

The parent page https://www.twilio.com/docs/sendgrid/onboarding is marketing copy: "billions of transactional and marketing emails for over 100,000 paying customers", built on a "cloud-based mail transfer agent".

---

## 1. Milestone 1: Email Foundations

Source: https://www.twilio.com/docs/sendgrid/onboarding/email-api/email-foundations (modified 2026-07-23)

Outcomes: recognize the key concepts of how email works; know the options for sending through SendGrid; know the steps for building an email application.

### Step 1: Review the basics of email flow (recommended)
- High-level flow: the sender assembles the content → SendGrid sends the message to the right domain → the recipient's **mailbox provider** decides whether it goes to the inbox. A diagram shows user → application → SendGrid API with HTTP request details.
- "Factors that affect the deliverability of email":
  - **DNS**: "the phone book for the Internet." DNS resolves domain names to IP addresses, and DNS records hold information about the sending domain. "The receiving server checks this 'phone book' to see if it can determine who the sender is and if they are trusted."
  - **Authentication**: protocols that "ISPs use to verify the trustworthiness" of mail. The mailbox provider then decides between **inbox, spam folder, or not at all**. The receiving server checks for:
    - **SPF**: mail comes from an IP address that the domain's administrators authorized.
    - **DKIM**: the message was not tampered with in transit.
    - **DMARC**: tells the receiving server where to place mail based on the SPF and DKIM results.
    - SendGrid's sender authentication feature "assists with setting up both SPF and DKIM."
  - **Reputation**: ISPs collect data on your sending practices, so both the **domain** ("what appears after the @") and the **IPs** ("unique sending identifiers") build a reputation. The receiving server weighs:
    - how its other recipients reacted to mail from the same IP and domain (for example, spam marks)
    - where it previously placed mail from that IP and domain.
  - Ways to build a good reputation: solid program infrastructure, a methodical **IP warm-up**, **list hygiene** ("sending to people who want your email"), and good content.
- GAP: the brief asked about the **MTA** and **MX**. Foundations never uses the terms MTA or MX record. The only nearby mentions are "cloud-based mail transfer agent" on the onboarding parent page and the MX record in the domain authentication docs (section 3). The guide uses "ISP," "mailbox provider," and "ESP" loosely and interchangeably (see FLAG 13).

### Step 2: How you can send email with SendGrid (recommended)
There are two ways to interact with SendGrid: as an endpoint for an application, or through the UI.
- **Web API (v3)**: "the fastest, most flexible, and most secure option we offer." You get quick delivery, highly configurable settings and data capabilities, and account security through **API keys**. It needs a technical resource for parts of onboarding. Link: /docs/sendgrid/for-developers/sending-email/api-getting-started.
- **Marketing Campaigns**: a ready-made UI tool for teams with limited technical resources. It includes audience segmentation and automated drip campaigns.
- **SMTP**: supported, "but it is not a recommended option for new customers setting up their programs. SMTP has more potential failure points and is less secure than the Web API." It links to a sendgrid.com blog post on API vs SMTP.
- The milestones focus on Web API implementations, though parts are useful for Marketing Campaigns users.

### Why the Web API is recommended (supporting page)
Source: https://www.twilio.com/docs/sendgrid/for-developers/sending-email/web-api-vs-smtp (modified 2026-07-23)
- Web API flow: you POST JSON to SendGrid → SendGrid accepts the message for processing → SendGrid delivers to the recipients' providers → status comes back **via webhook** (an SMTP 250 means accepted; 4xx or 5xx means a problem). Delivery status is viewable at app.sendgrid.com/email_activity.
- Warning: "A 250 message does not guarantee that the email will reach the recipient's inbox." The provider still chooses between inbox, junk, spam, or deferral.
- SMTP: "used since 1982." It involves four actors: the sender's mail client, SendGrid SMTP, the recipient's server, and the recipient's client. It needs more back-and-forth than HTTP. Customers often use it as a "set it and forget it" mail forwarder. SMTP still supports open, click, and subscription tracking.
- Three advantages of the Web API:
  1. Faster, because HTTP needs fewer back-and-forth commands to authenticate.
  2. Features unavailable over SMTP, such as email validation APIs, IP warmup, and account information.
  3. Easier for SendGrid to ship new functionality.
  - The Web API suits developers building web or mobile apps. SMTP suits integration with existing mail clients, CRMs, or Outlook.
- More SMTP chatter means "more potential failure points" and added latency.

### Step 3: Review the onboarding process
See the checklist in section 0.

---

## 2. Milestone 2: Evaluate and Plan Your Strategy

Source: https://www.twilio.com/docs/sendgrid/onboarding/email-api/evaluate-and-plan-your-strategy (modified 2026-07-23)

Goals: understand SendGrid features and how to combine them into an architecture; gather the inputs for the build milestone; pick a package.

### Step 1: Recommended architecture (recommended)
- Direct brands should "divide their marketing and transactional mailstreams between Subusers."
- Diagram: **Parent account** at the top with **two Subusers**, Marketing and Transactional. Each Subuser has its own resources and settings.
- **Mailstreams**:
  - Transactional email completes a transaction the recipient started, such as an order confirmation, password reset, or shipping notification.
  - Marketing email aims to prompt a behavior, such as an event signup, a purchase, or reading an article.
  - Operationally, transactional mail is automated and event-driven, while marketing mail is a campaign sent to a chosen audience at a chosen time.
  - "Transactional messages should always be handled by automated API calls." Marketing can use Marketing Campaigns or the API.
- **Subusers**: available on **Pro and Premier**, and best thought of as subaccounts. Each Subuser can have its own sending domains, IP addresses, and reporting. Setting up one initial Subuser helps plan for the future even if you only send one stream today.
- **Sending domains**:
  - SendGrid **requires** domain authentication.
  - Decide your domains and make sure you can edit their DNS.
  - Best practice is a unique subdomain per stream, for example **`t.example.com`** for transactional and **`m.example.com`** for marketing.
  - Domain authentication, link branding, and rDNS happen in the next milestone.
- **Email volume**:
  - Estimate your volume. For new programs, consider the size of your customer base and target "a high send mark for the customer growth you expect in the next **3 months**."
  - The volume estimate drives how many IPs you need.
  - "Free Twilio SendGrid accounts send email through our shared IP addresses. We monitor our shared IPs for suspicious sending activity." The best way to control your reputation is **dedicated IPs**.
  - It links the Generic IP Warmup Schedule PDF (see section 6.3) for IP allocation by volume.

### Step 2: Package selection (required)
- Packages are based on email volume, contact count, and features. You can change packages later. Pricing is at sendgrid.com/pricing.
- Some architecture features are **Pro and Premier only**. "You can still get started for free."

Definition of Done: you understand mailstreams and Subusers, you have estimated volume, you have identified domains, and you have selected a package.

- FLAG 1 (free plan): this page says "Free Twilio SendGrid accounts" and "get started for free." The IP warmup page says "SendGrid Free and Essentials customers leverage our shared pools." The SEQ page says SEQ is available "including the free tier." The Categories page cites a "free plan" limit of 100 categories per day. The Teammates page refers to "Free and Essentials plans."
  - But the Upgrade page (https://www.twilio.com/docs/sendgrid/ui/account-and-settings/upgrading-your-plan, modified 2025-09-25) describes a **60-day free trial**. The trial allows 100 emails per day through the API, plus 100 marketing emails per day and 100 contacts through Marketing Campaigns. After 60 days "you'll need to upgrade your plans to continue sending." The trial "is only available once."
  - The Dedicated IP page says "Trial and Essentials customers" use shared IPs.
  - CONFLICT: is there a permanent free plan or only a 60-day trial? The booklet should say "60-day free trial" and treat "Free plan" references as dated. Confirm against current pricing.

---

## 3. Milestone 3: Build and Test Your Application

Source: https://www.twilio.com/docs/sendgrid/onboarding/email-api/build-and-test-your-application (modified 2026-07-23)

Goals: set up the parent account and optional Subusers; authenticate the domain and configure settings; build and test the Email API or SMTP integration; complete an IP warm-up. Much of this happens in the UI. The guide notes where a developer helps.

### Step 1: Account set-up (required)
Three paid plans: **Essentials, Pro, Premier**. Subusers and dedicated IPs need Pro or Premier.

| Action | Level |
|---|---|
| Create account or log in (signup.sendgrid.com) | Required |
| Enable Two-Factor Authentication | Required |
| Upgrade plan to the volume you need | Required |
| Assign Teammates and permissions | Recommended |
| Add additional IP addresses | Optional |

#### 2FA
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/two-factor-authentication (modified 2026-07-23)
- Users on Twilio **Unified Login** manage 2FA in the Twilio Console. The SendGrid page applies only to users who have not moved.
- Methods: an SMS code or an authenticator app. Path: **Settings → Two-Factor Authentication → Add Two-Factor Authentication**. Tokens are **7 digits**.
- Caution: once 2FA is on, SendGrid **no longer accepts Basic auth (username and password) for API calls**. You must use an API key.
- Subusers and Teammates each set up their own 2FA. If you are locked out, contact support.
- FLAG: the setup steps say "Select text messages (SMS)" even though an authenticator app is also offered. The steps cover SMS only.

#### Plan upgrade and account verification
Source: upgrading-your-plan (modified 2025-09-25)
- Accounts created after **2020-09-17** must first unlock the account. The steps are: (1) set up 2FA, (2) set up domain authentication, (3) add a payment method (not charged yet).
- Domain authentication has a **"Send to a Coworker"** option for people who lack DNS access.
- Upgrade path: **Settings → Account Details → Your Products tab → Change Plan** under Email API or Marketing Campaigns. The two plans upgrade independently.

#### Teammates
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/teammates (modified 2026-07-23)
- Limits: **Free and Essentials get 1 Teammate and no SSO. Pro and higher get up to 1,000 Teammates plus SSO.**
- Path: **Settings → Teammates → Add Teammate**. Pro and up see two options, **Add password Teammate** and **Add SSO Teammate**.
- SSO Teammates can be added "to this parent account" or "to specific subuser accounts." Invitations are **valid for 7 days**.
- Permission levels:
  - **Restricted Access**: presets are **Developer Access, Marketer Access, Accountant Access**, or **Custom Access**.
  - **Read-only Access**.
  - **Admin**.
  - An admin can create other admins, and those admins get access to billing. The page says to be "very careful."
- **Only admin Teammates can impersonate Subusers.**
- Request access: a Teammate clicks "Request Access" and the request appears under **Settings → Teammates → Pending Requests**. **Approve grants full access to that feature.** Narrow it afterward if needed.
- Deleting a Teammate is permanent, but their templates, campaigns, contacts, and API keys stay.
- **Multi-account access**: Twilio Login users can access several SendGrid accounts with one credential, and an account selection page shows the friendly name and user ID. "All Twilio SendGrid signups and teammate invitations use Twilio Login." Users who signed up before **mid-2024** may need to link their account.
- Teammates and API keys restrict the same features in two different ways. A Teammate cannot raise their own UI permissions through an API key.
- The full scope list is at /docs/sendgrid/ui/account-and-settings/teammate-permissions (modified 2026-07-23; not reproduced here).

#### Dedicated IPs (and how many)
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/dedicated-ip-addresses (modified 2026-07-23)
- Shared IPs: "Trial and Essentials customers" send from groups of shared IPs. SendGrid groups you with senders of similar reputation, and the groups "can change without notice." Other senders on a shared IP affect your reputation. Your **daily message limits are set from your Reputation Score** (help.twilio.com article 10301756860571).
- On a dedicated IP, your own practices set the Reputation Score.
- **EU**: sending from EU-pinned Subusers requires EU-based dedicated IPs.
- **How many** (concrete):
  - At **250,000 messages per month**, use at least **2 dedicated IPs**, one for marketing and one for transactional.
  - Use **1 dedicated IP per 3–4 million messages per day**.
  - You can group IPs into **IP Pools**, which requires linking a domain (rDNS).
  - The IP Warmup PDF has a finer allocation table (section 6.3).
- Included IP: **one dedicated IP comes with Pro Email API and Advanced Marketing Campaigns plans.** View IPs at app.sendgrid.com/settings/ip_addresses.
- Buying more IPs:
  - needs **Billing or Admin** permission
  - each IP is a monthly charge
  - **the Console allows adding 1 IP per month**; for more, contact support.
- Allocate: **Settings → IP Addresses → Add an IP Address**. Choose the region (**EU** for EU Subusers; EU IPs can only go to EU Subusers). Options:
  - **Use automated IP warmup**. This needs **at least one other warm IP** to absorb overflow.
  - **Allow my parent account to send mail using these IP addresses**. Clear it to restrict the IP to a Subuser.
  - **Allow my subusers to send mail using these IP addresses**.
- Assign to a Subuser: only parent users can do this. Do it at Subuser creation, or later via **Settings → IP Addresses → Edit (pencil) → Choose the Subusers**.
- Reputation monitoring: "Twilio SendGrid doesn't offer dedicated IP address reputation monitoring as a service." The page suggests the SEQ score plus Google Postmaster Tools, Microsoft SNDS, and MX Toolbox.
- Expert Services (Pro and Premier) offers reputation help, content review, IP configuration, and custom warmup plans.
- CONFLICT 2 (when the included IP arrives): the Subusers page says "Twilio assigns you a dedicated IP address when you create a **Pro 100k plan or higher**." The Dedicated IP page says one IP comes with Pro Email API, with no tier named.
- CONFLICT 3 (reputation monitoring vendors): the Monitor milestone lists **250ok, Return Path, Sender Score, Google Postmaster**. The Dedicated IP page lists **Google Postmaster Tools, Microsoft SNDS, MX Toolbox**.
  - FLAG: 250ok was acquired by Validity, and the guide's Return Path link already points to validity.com/everest, so that vendor list is dated.

#### IP Pools
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/ip-pools (modified 2026-07-23)
- Pools group dedicated IPs, for example a transactional pool and a marketing pool. Available on Pro, Premier, and Advanced Marketing Campaigns.
- Prerequisites: each IP has **rDNS** and is active ("Allow my account to send mail using this IP address").
- Path: **Settings → IP Addresses → IP Pools → Create an IP Pool**. You can also use the IP Pools API.
- In Mail Send, the pool is chosen with `"ip_pool_name": "transactional email"`, as in the suppressions-page example.
- The SEQ page suggests grouping Subusers into pools by sending habits and reputation.

### Step 2: Managing Subusers (recommended)
Guide text:
- Subusers segregate sending and statistics. You can assign permissions and **credit limits**. Each Subuser gets separate stats and a **separate reputation**.
- Most customers should create one Subuser per email type. "The Subuser can be thought of less as a user and more as a type of email." ISVs should create one Subuser per client.
- **Subusers vs Teammates**: Teammates are people with access to the parent, a Subuser, or both. Subusers are child accounts.
- "Each Subuser account is its own email ecosystem with **isolated contacts, templates, suppressions, and data**."
- Subusers "feed off their parent account email credits, and **all billing rolls up to the parent**." Subusers can have their own Teammates.
- Action: create one or more Subusers (recommended).

Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/subusers (modified 2025-09-25)
- Limit: **up to 15 Subusers** on Pro or Premier API plans or the **Advanced Marketing Campaigns** plan. For more, open a support ticket.
- Create: log in at app.sendgrid.com → **Settings → Subuser Management** (app.sendgrid.com/settings/subusers) → **Create New Subuser**. Enter a username, a contact email, and a password, then assign an IP.
  - The contact email "must be an active email account." Twilio may contact the Subuser, and always CCs the parent when it does.
  - Best practice at high volume: "purchase a separate IP for each sending type."
- Optional profile fields: name, company, address, phone, website. Filling them in "improves deliverability" when they differ from the parent's.
- Credits: on the Subuser profile, **Change Credit Rules** sets recurring or non-recurring allocations.
- Disable (temporary) or Delete (irreversible, with immediate loss of access).
- Link a Subuser to an IP: **Subuser Management → [subuser] → Change Sending → IP Addresses → Save**.
- **Impersonate**:
  - Twilio Login users click the account name in the top nav → **View subusers** → the Subuser. A yellow "Subuser" badge appears. Return through **View all accounts**.
  - SendGrid Login users click their name → **Change Account** → the Subuser, and return through **Back to Parent Account**.
- **Export Data** downloads a CSV with each Subuser's **reputation** and request counts for the current and last month.
- API: Subusers API. On parent API calls, the `on-behalf-of` header takes a Subuser username (from the API reference).
- **EU / regional Subusers** (from https://www.twilio.com/docs/sendgrid/data-residency/faq and /data-residency/migrate-subusers, modified 2026-10-07):
  - Create one with **Create a new subuser → Assign Region → EU User**. The region is **locked once created**.
  - EU sending needs an EU Subuser, an **EU dedicated IP** (global IPs cannot be linked to EU Subusers), and the **`https://api.eu.sendgrid.com`** endpoint.
  - Sending through the parent or a global Subuser goes through api.sendgrid.com even with an EU IP, so the data is not EU-resident.
  - EU Subusers **cannot use Marketing, Activity, Validation, or Geostats**. Marketing Campaigns is not supported in the EU.
  - The same domain can be authenticated for both regions. Do it twice and tick **Make domain EU-pinned**; EU-pinned CNAMEs contain `eu`.
  - Existing Subusers cannot be migrated automatically.
  - The misconfiguration error is "User is not authorized to send mail based on their regional attribute."
  - Shared-IP customers must upgrade to Pro or Premier.
  - The SEQ page says scores "can't calculate accurately for regional (EU) subusers."
  - The Email Activity page notes Twilio stores all Email Activity data in the US.
- Automating Subusers (https://www.twilio.com/docs/sendgrid/for-developers/sending-email/automating-subusers, modified 2026-07-17) creates them with `"credit_allocation": {"type": "unlimited"}`. It authenticates the parent domain with `POST /v3/whitelabel/domains` and then associates it with `/v3/whitelabel/domains/{id}/subuser`. Reverse DNS uses `/v3/whitelabel/ips`.
  - CONFLICT 4: every curl example on the Automating Subusers page uses `Authorization: Basic XXXX` (15 occurrences). The API Getting Started page says "Basic Authentication is no longer accepted; you must use an API key." The 2FA page says Basic auth is rejected once 2FA is on, and 2FA is mandatory. Treat the Basic auth samples as dated.
- Recommended structures by use case:
  - Direct brand: parent → Transactional Subuser plus Marketing Subuser, with separate subdomains and, at volume, separate IPs or pools.
  - ISV: one Subuser per client (Build page). The guide defers to the blog for the full ISV architecture.
  - GAP: there is no explicit "per-brand" structure. Extrapolating from the ISV pattern, one Subuser per brand would follow.

### Step 3: Complete sender authentication (required)
There are three parts: domain authentication, link branding, and reverse DNS. Each needs the ability to add DNS records.

| Action | Level |
|---|---|
| Set up domain authentication | Required |
| Assign Subusers to an authenticated domain | Required when using Subusers |
| Set up link branding | Recommended |
| Enable reverse DNS | Required when using dedicated IPs |

Guide text:
- Domain authentication means adding SendGrid-provided **SPF and DKIM** records at your DNS host (GoDaddy, Rackspace, Cloudflare, Route53, and so on).
- Link branding means click-tracked links and open-tracked images "appear as though they come from your domain rather than sendgrid.net." It uses CNAMEs that point back to SendGrid, and the data still routes to SendGrid.
- rDNS associates dedicated IPs with your domain through an **A record**. It is a "circular check": the A record resolves to the IP, and the IP's rDNS matches the A record. The guide says this check reassures ESPs and recipients. **It applies only to dedicated IPs.**

#### Domain authentication detail
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-domain-authentication (modified 2026-08-28)
- What it asserts: you own the domain; you permitted the sending server; you verified the sender identity; the message was not tampered with.
- Benefits:
  - It removes the **"via sendgrid.net"** tagline (or "via eu.sendgrid.net").
  - It improves trust and inbox placement.
- Limit: **3,000 authenticated domains and 3,000 link brandings per user**, and each Subuser gets its own 3,000 of each.
- EU-pinned domains and link branding require Email API **Pro+** or Marketing Campaigns **Advanced+**.
- Path: **Settings → Sender Authentication** (app.sendgrid.com/settings/sender_auth) → **Domain Authentication → Get Started**.
  - Pick your DNS host ("I'm not sure" and "Other Host" are options).
  - Choose whether to brand links too.
  - Enter the **Domain You Send From** as the root domain only, for example `example.com` for `orders@example.com`. "Subdomains don't inherit authentication permissions from their parent domain."
  - Open **Advanced Settings**, then **Next** → **Install DNS Records** → **Verify**.
- **Automated Setup** (Domain Connect) works only when (1) **GoDaddy** hosts DNS, (2) automated security is ON, and (3) you are not using link branding. Otherwise you use **Manual Setup**.
- DNS propagation and verification take **up to 48 hours**. If it is still not verified after 48 hours, contact support. If only half the records verify, wait or check for typos.
- **Automated security** is **ON by default**. Turn it off if your DNS provider does not accept underscores in CNAMEs.
  - ON produces 4 records:

    | Type | Host | Value | Purpose |
    |---|---|---|---|
    | CNAME | `em[0000].example.com` | `[u00000000].[wl000].sendgrid.net` | SPF (return path) |
    | CNAME | `s1._domainkey.example.com` | `s1.domainkey.[u00000000].[wl000].sendgrid.net` | DKIM |
    | CNAME | `s2._domainkey.example.com` | `s2.domainkey.[u00000000].[wl000].sendgrid.net` | DKIM |
    | TXT | `_dmarc.example.com` | `v=DMARC1; p=none;` | DMARC |

    With automated security ON, SendGrid maintains SPF and DKIM for you. For example, when you buy a dedicated IP, SendGrid adds it to SPF automatically.
  - OFF produces 4 records: MX `em[0000]` → `mx.sendgrid.net.`; TXT SPF `v=spf1 include:sendgrid.net ~all`; TXT DKIM `m1._domainkey` `k=rsa; t=s; p=MIG...`; TXT DMARC `v=DMARC1; p=none;`. You must update the records yourself whenever the configuration changes, such as adding an IP.
- **Custom return path**: by default SendGrid creates a return-path subdomain of **4 random alphanumeric characters**, which receives bounces and unsubscribes. You can set your own label, which becomes a CNAME to sendgrid.net. Warning: it overwrites any existing CNAME with the same name.
- **Custom link subdomain**: for link branding.
- **Custom DKIM selector**: **3 letters or numbers**, for example `org` or `001`. Use it to authenticate one domain more than once, or when another service already uses SendGrid's selector `s`.
- **Use TLS / Auto provision SSL Certificate** for branded links.
- **Make domain EU-pinned**: regional users must pin.
- **Assign to a subuser**: required when using Subusers.
- Warning about DNS providers that append the domain (GoDaddy, Route 53, Namecheap): `em123.example.com` can become `em123.example.com.example.com` and fail. Enter only the host part, for example `em123`.
- Domains authenticated **before 2015** cannot be edited. Delete and recreate them.
- CONFLICT 5 (record descriptions on one page):
  - The automated-security-ON bullets say "One CNAME... supports SPF and DKIM" and "**Two CNAME records** that point servers that support **link branding**." The example table on the same page shows that the two extra CNAMEs are the **DKIM** selectors s1 and s2. The bullet text is wrong; use the table.
  - The page also says that with automated security ON "Twilio creates and maintains SPF, DKIM, and **DMARC** records." In fact the DMARC record is a plain TXT record (`p=none`) that the customer adds and SendGrid does not manage.
- CONFLICT 6 (how many CNAMEs): the DKIM page (dkim-records, modified 2026-07-23) says automated security creates "**three** CNAME records." The domain authentication page says four records (three CNAMEs plus one DMARC TXT). These agree on three CNAMEs, but the booklet should state "3 CNAME + 1 TXT."
- CONFLICT 7 (subdomain strategy): Strategy recommends separate subdomains (`t.example.com`, `m.example.com`). The domain authentication UI says to "Type only your root domain" and "Omit any subdomains," and says subdomains do not inherit authentication. The rDNS page says reputation follows the root domain ("both `billing.example.com` and `marketing.example.com` will share the reputation of `example.com`"). That undercuts the reputation-separation rationale for subdomains.
  - In practice, each sending subdomain must be authenticated as its own domain. The API uses `domain` plus an optional `subdomain` field.
  - Booklet note: separate subdomains give separate authentication and reporting, but the root domain's reputation is shared.
- FLAG: the "Use automated security" section contains a garbled sentence, "You can add a dedicated IP address or update your account updating your DNS records." The intended meaning is "without updating."

#### SPF
Source: https://www.twilio.com/docs/sendgrid/ui/sending-email/verify-sender-with-spf (modified 2026-07-21); glossary https://www.twilio.com/docs/sendgrid/glossary/spf (modified 2026-10-22)
- SPF is a DNS TXT record listing authorized sending IPs. It verifies **sender identity** only, not content, integrity, or routing.
- The receiver checks the **return-path** domain's SPF against the connecting IP. On failure, the receiver applies DMARC.
- Format: `v=spf1 <mechanisms> ~all`. The record must be **512 bytes or less** and follow RFC 1035 3.3.14.
- Mechanisms: all, ip4, ip6, a, aaaa, mx, ptr, exists, include. Modifiers: redirect=, exp=.
- Qualifiers: `+` pass, `~` softfail, `-` fail, `?` neutral.
- Typical SendGrid record: `v=spf1 include:sendgrid.net -all`.
- **10 DNS-lookup limit** (RFC 7208 §4.6.4). Exceeding it returns permerror.
- Best practices: minimize `include`, prefer `ip4` and `ip6`, review regularly, and check with the MxToolbox SPF check.
- CONFLICT 8 (`-all` vs `~all`): the SPF page's "typical" example ends **`-all`**. The automated-security-OFF record on the domain authentication and DKIM pages ends **`~all`**. The SPF format section also says every SPF record "ends with `~all`," which contradicts its own qualifier table.
- FLAG: the page lists `ptr` with no caveat. RFC 7208 says "ptr" SHOULD NOT be used.
- FLAG: the rDNS page says "if you have **more than 10 IP addresses**, they will not fit in the record" and calls it a "character limit." That confuses the 10-lookup limit and the 512-byte limit with an IP count. The page says SendGrid then gives you the generic SendGrid SPF include.

#### DKIM
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/dkim-records (modified 2026-07-23)
- DKIM verifies **message integrity** with public-key cryptography. The record lives at `<selector>._domainkey.<domain>`, is a TXT record of at most 512 bytes, and the key size is **1024 or 2048** bits.
- Canonicalization:
  - The default is `simple/simple`.
  - **SendGrid uses `relaxed/simple`.**
  - If you give only one value, it applies to the header and the body defaults to simple.
- Record tags: `v` (DKIM1), `h` (sha1 or sha256), `k` (rsa), `n`, `p` (required; empty means the key is revoked), `s`, `t` (`y` for testing, `s` to deny subdomains).
- With automated security, SendGrid manages DKIM and SPF. It "uses multiple selectors (**s1 and s2**) interchangeably and **rotates them** when necessary; only one is active at a time." It updates DNS and the signature on changes such as adding an IP.
- FLAG: the automated-security-OFF example on the DKIM page shows host `m1._example.com`, which is missing `_domainkey`. The domain authentication page has it right: `m1._domainkey.example.com`.
- FLAG: the "Use a custom DKIM selector" text says SendGrid's selector is `s`, while the CNAMEs use `s1` and `s2`. This is minor wording.

#### DMARC
Source: https://www.twilio.com/docs/sendgrid/ui/sending-email/dmarc (modified 2026-03-16)
- DMARC tells receivers what to do on SPF or DKIM failure, and how to report.
- Header From vs Envelope From:
  - **Header From** is visible and has no authentication of its own.
  - **Envelope From** is `MAIL FROM` / `Return-Path`, is hidden, and is used for NDRs.
- Format: `v=DMARC1; p=(none|quarantine|reject); rua=mailto:...`. Only **v** and **p** are required.
- Tags:
  - `p`: policy.
  - `rua`: aggregate reports, **sent daily by default**.
  - `ruf`: forensic reports. The address must be on the DMARC record's domain.
  - `sp`: subdomain policy.
  - `pct`: percentage.
  - `adkim` / `aspf`: `r` relaxed (the default) or `s` strict.
  - `rf=afrf`: report format.
  - `fo`: `0` (the default; report when both fail), `1` (either fails), `d` (DKIM), `s` (SPF).
  - `ri`: report interval, default **86400 s**.
- Policy effects:
  - none: delivered.
  - quarantine: spam folder, "recoverable."
  - reject: deleted, bounced, or both.
- Providers listed as enforcing DMARC: AOL, Gmail, Microsoft (Hotmail, MSN), Outlook, Yahoo.
  - Example rejection: `521 5.2.1 : (DMARC) This message failed DMARC Evaluation and is being refused due to provided DMARC Policy`.
  - SendGrid logs these rejections as **Blocks**.
- Freemail From addresses: the page explains why sending as `@yahoo.com` through SendGrid fails DMARC. Authenticate a domain you control. Single Sender Verification shows a warning for large-provider addresses.
- Monitoring partner: **Valimail**. Add `rua=mailto:dmarc_agg@vali.email` to the record.
- CONFLICT 9 (`pct` range): the tag table gives "Integer from `0` to `100`." The `pct` section says "possible values are `1` through `100`."
- FLAG: the page says "DKIM only validates the email address in the Envelope From." That is technically wrong: DKIM validates the signing domain (`d=`), and SPF uses the Envelope From.
- GAP or FLAG: the guide gives no staged DMARC rollout (none → quarantine → reject). It does not mention Gmail and Yahoo's Feb-2024 bulk-sender requirements (DMARC required for more than 5,000 messages per day, one-click unsubscribe, spam rate below 0.3%). None of the guide pages cite those rules. The only spam-rate figure is 0.1% (section 7).
- GAP: **BIMI** appears nowhere in the onboarding guide or its linked pages. A docs search for BIMI returned no SendGrid page.

#### Link branding
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-link-branding (modified 2026-08-28)
- Link branding replaces `sendgrid.net` (or `eu.sendgrid.net`) in tracked links, open pixels, and images. Filters judge links by the root domain's reputation.
- Prerequisites: DNS access, plus a TLS certificate or **Auto provision SSL Certificate**. EU-pinned links need Pro+ or Advanced MC+.
- Path: **Settings → Sender Authentication → Link Branding → Brand Your Links**.
  - Pick the DNS host, then enter the domain you send from. It "must match the domain of your from address."
  - Advanced options: custom link subdomain, **Assign to a subuser**, **Make link EU-pinned**, Auto provision SSL.
  - Add the CNAMEs, tick **I've added these records**, then **Verify**.
  - The table has **two CNAME records** (shown as "two pairs" of host and points-to). Auto SSL adds **one CNAME plus one TXT** for certificate issue and renewal.
  - SSL is on by default for new branded links. For existing links, re-run setup.
- GoDaddy: enter `url1234`, not `url1234.example.com`. **Cloudflare**: set **CNAME Flattening → "Flatten CNAME at root."**
- Branded links created before 2015 cannot be edited.
- FLAG: the steps say "Click Use a custom link subdomain. The **Return Path** box appears." That is copy-paste text from domain authentication.

#### Reverse DNS
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-reverse-dns (modified 2026-08-10)
- rDNS needs a dedicated IP.
- Path: **Settings → Sender Authentication → Reverse DNS → Get Started**. "Get Started" only appears once you have a dedicated IP.
  - Pick the DNS host and the IP (you can filter by Subuser).
  - Enter the root domain, which must match the From domain. You can set a custom subdomain.
  - Add the **A records**, then Verify. Verification takes up to 48 hours. The listing is at app.sendgrid.com/settings/sender_auth/reverse_dns.
- **One rDNS per IP.** If you send from multiple domains, set up rDNS for at least one IP per domain.
- The subdomain must be unique per IP and contain **no underscores**. Name it for the mail type, for example "marketing" or "billing."
- Only the **parent** can set up rDNS. It buys the IP, configures rDNS, and then assigns the IP to the Subuser.
- You only need to update rDNS when you add IPs.
- FLAG: the GoDaddy example mixes "o1" and "01" (`01.test...` vs `O1.test`).

#### Sender identity / Single Sender Verification
Source: https://www.twilio.com/docs/sendgrid/ui/sending-email/sender-verification (modified 2026-08-12)
- Twilio requires customers to authenticate a domain or verify a sender identity.
- Path: **Settings → Sender Authentication → Single Sender Verification → Verify a Single Sender**.
  - Fields: From Name, From Email (the verification email goes here), Reply To, Company Address, City, State, Zip, Country, Nickname (not visible to recipients).
  - Click **Create**, then click the link in the inbox.
  - If no email arrives within **an hour**, check the address. You can **Resend Verification** from the ⋮ menu.
- If the sender's domain exactly matches an authenticated domain, the sender is verified automatically.
- Large-provider addresses trigger a DMARC warning.
- GAP: the onboarding guide never mentions Single Sender Verification. It goes straight to domain authentication. The SMTP tutorial's prerequisite ("Verify your Sender Identity") is the only path to it from the guide.

### Step 4: Configure settings (required; developer helpful)
Guide text: "API keys allow you to quickly control who has access to what." The Event Webhook "provides the data necessary to understand how users are engaging." Proactively managing global and group unsubscribes improves reputation.

| Action | Level |
|---|---|
| Manage API keys | Required |
| Set up Event Webhook | Recommended |
| Configure signed Event Webhook | Optional |
| Review Event Webhook reference | Optional |
| Review suppressions and unsubscribe concepts | Recommended |
| Enable global unsubscribes | Optional |
| Enable group unsubscribes | Optional |
| Review Design & Code Editor substitution tags | Optional |

- CONFLICT 10 (signed webhook importance): the Build milestone rates "Configure the signed Event Webhook" as **Optional**. The Monitor milestone rates "Configure the Event Webhook Security Features" as **Recommended**. The Event reference warns that you should secure the webhook.

#### API keys
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/api-keys (modified 2026-08-14)
- Warnings:
  - **Accounts are limited to 100 API keys.**
  - A key cannot have more permission than its creator.
  - The key is shown **once**. SendGrid cannot retrieve or restore a lost or deleted key.
  - "Twilio supports a key longer than 69 characters. No exceptions can be made for third-party infrastructure."
  - FLAG: that last sentence reads oddly. It means a SendGrid key is about 69 characters and third-party systems must accept it. The permissions page has the same sentence with a typo ("Twilio support").
- API keys are preferred over username and password because you can revoke them without changing credentials.
- Path: **Settings → API Keys** (app.sendgrid.com/settings/api_keys) → **Create API Key** → name → permission → **Create & View**.
- Permission types:
  - **Full Access**: all endpoints.
  - **Custom Access** (shown as "Restricted Access" in some UIs and docs): pick the access level per endpoint. The categories are API Keys, Alerts, Category Management, Deliverability Insights, Design Library, Email Activity, Email Testing, IP Management, Inbound Parse, Mail Send (Mail Send, Scheduled Sends), Mail Settings (Address Allow List, BCC, Bounce Purge, Event Notification, Footer, Forward Bounce, Forward Spam, Legacy Email Template, Plain Content, Spam Checker), Marketing (Automation, Marketing), Marketing Campaigns, Partners, Recipients Data Erasure, SSO Settings, Security, Sender Authentication, Stats (Browser, Category, Email Clients and Devices, Geographical, Global, Mailbox Provider, Parse Webhook, Stats Overview, Subuser), Subusers, Suppressions (Suppressions, Unsubscribe Groups), Teammates (SSO Teammates, Teammates), Template Engine, Tracking (Click, Google Analytics, Open, Subscription, Tracking Settings), and User Account (Account Profile, Enforced TLS, Timezone, User Profile).
  - **Billing Access**: billing endpoints only. Billing calls need "a separate API key."
  - **Email Address Validation Access**: read access to reporting plus full access to validation.
- Store the key in the `SENDGRID_API_KEY` environment variable and never commit it. Samples:
  - macOS `export SENDGRID_API_KEY=YOUR_API_KEY`
  - Windows `setx SENDGRID_API_KEY=YOUR_API_KEY`. FLAG: correct `setx` syntax is `setx SENDGRID_API_KEY "YOUR_API_KEY"`, with no `=`.
  - PowerShell `[System.Environment]::SetEnvironmentVariable("SENDGRID_API_KEY","YOUR_API_KEY","User")`.
  - Readers in Python (`os.environ.get`), Node (`process.env`), PHP (`getenv`), C#, Java, Ruby, Go.
- Edit, Delete, and Replace (replace = delete, create, and swap in code).
- FLAG: the "Delete your API key" section opens with the edit text ("To change the human-readable name...").
- Test a key:
  ```bash
  curl -i --request POST --url https://api.sendgrid.com/v3/mail/send \
    --header 'Authorization: Bearer YOUR_API_KEY_HERE' --header 'Content-Type: application/json' \
    --data '{"personalizations":[{"to":[{"email":"recipient@example.com"}]}],"from":{"email":"sender@example.com"},"subject":"Hello, World!","content":[{"type":"text/plain","value":"Howdy!"}]}'
  ```
  Look for **202 Accepted**.
- Scopes (https://www.twilio.com/docs/sendgrid/api-reference/api-key-permissions, modified 2026-06-26):
  - Scope groups: Admin, Alerts, API Keys, ASM Groups, Billing, Categories, Clients, Credentials, Domain Authentication, Email Marketing, IPs, Mail Settings, Mail, Marketing Campaigns Legacy, Newsletter, Partner-Settings, Reverse DNS, Scheduled Sends, Stats, Subusers, Suppressions, Teammates, Templates, Tracking, User Settings, Webhook.
  - Example scopes: `mail.send`, `asm.groups.read`, `ips.pools.create`, `ips.warmup.update`, `email_activity.read`, `alerts.create`.
  - **A key can hold Billing permissions or any other permissions, but not both.**
  - The `marketing.read` scope "provides the user with both read and write access to the Email Marketing API." FLAG: this is a counter-intuitive quirk worth calling out.
  - When updating a key that has a `user` scope, use HTTP basic auth. FLAG: this sits awkwardly next to "Basic auth no longer accepted."

#### Event Webhook setup
Source: https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/getting-started-event-webhook (modified 2026-07-23)
- You need a URL that accepts POSTs.
  - For local development, use **ngrok**.
  - For quick checks, use test sites such as **Webhook.site** or **Beeceptor**, with sample data only.
  - Code samples exist for Node.js and PHP.
- Path: **Settings → Mail Settings → Webhook Settings → Event Webhooks → Create new webhook**.
  - Fields: Enabled; Friendly Name; **Post URL** (required); **Actions to be posted** (required); Security features (Signature Verification and/or OAuth); **Test Your Integration** (sends sample events); **Save**.
  - Multiple webhooks are supported, and you can manage them with the Webhooks API.
- **Retry**: on any non-2xx response, SendGrid retries at increasing intervals **for up to 24 hours after the event**. This is a rolling window per event.
- PII warning: **categories and unique args are stored as "Not PII,"** cannot be redacted, and may be retained after you leave. Never put PII in them.

#### Event Webhook security
Source: https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/getting-started-event-webhook-security-features (modified 2026-07-23)
- The two methods are independent and can be combined: **Signed Event Webhook (ECDSA)** and **OAuth 2.0 client credentials**.
- The page says your API key must have **Full Access**.
- Signed webhook:
  - Toggle **Enable Signed Event Webhook**, then **Save**. The key pair is generated only on save, so testing before you save will not exercise the signature.
  - Reopen the dialog (cog → Edit) to copy the public key.
  - Headers: `X-Twilio-Email-Event-Webhook-Signature` and `X-Twilio-Email-Event-Webhook-Timestamp`.
  - Verification: base64-decode the signature, ASN.1-unmarshal it to (r, s), compute sha256(timestamp + **raw** payload bytes), and run `ecdsa.Verify`. Do not re-serialize the JSON.
  - Go samples are on the page, and there are helpers in all 7 SDKs (`helpers/eventwebhook`).
  - Disabling and saving deletes the key pair.
- OAuth:
  - Enter **Client ID, Client Secret, Token URL** (your authorization server, for example Okta). SendGrid stores the secret and caches the token.
  - The token arrives in the `Authorization` header, and you are responsible for verifying it.
  - On an expired or invalid token, return 4xx (400, 401, or 403) with `invalid_request`, `invalid_token`, or `insufficient_scope` (RFC 6750). SendGrid then gets a new token and retries.
- FLAG: the page warns that the **v2 Web API `eventnotify` call overwrites** webhook settings, including OAuth. It also links to `sendgrid.api-docs.io`, which is the retired legacy API docs host.

#### Event types (reference)
Source: https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/event (modified 2026-11-05)
- **Delivery**: processed, delivered, deferred, bounce (type `bounce` or `blocked`), dropped.
- **Engagement**: open, click, spam report, unsubscribe, group unsubscribe, group resubscribe.
- **Account status change**: compliance actions such as phishing or elevated spam.
- Bounce classifications: Invalid Address, Technical, Content, Reputation, Frequency/Volume, Mailbox Unavailable, Unclassified.
- Dropped reasons: Invalid SMTPAPI header, Unsubscribed Address, Bounced Address, Spam Reporting Address, Invalid, Group Unsubscribe, Invalid Template, Template Render Failure, Domain is not allowed, Expired.
- Key fields:
  - `sg_event_id` (at most 100 characters; use it for **deduplication**)
  - `sg_message_id`
  - `sg_machine_open` (true when **Apple Mail Privacy Protection** generated the open)
  - `custom_args` (v3 Mail Send) vs `unique_args` (SMTP API and v2)
  - `pool`, `ip`, `tls`, `attempt`, `asm_group_id`, `category`, `marketing_campaign_id/name`.

#### Suppressions and unsubscribes
Source: https://www.twilio.com/docs/sendgrid/ui/sending-email/index-suppressions (modified 2026-08-26)
- Caution: **each send attempt to a suppressed address consumes one credit.**
- Two mechanisms:
  - **Advanced Suppression Management (ASM)**: preferred and more granular. It covers Unsubscribe Groups (group unsubscribes), Global Unsubscribe, and a hosted **Recipient Subscription Preferences** page.
  - **Subscription Tracking**: all-or-nothing. It adds a footer link and the **`List-Unsubscribe` header**, and clicks add the recipient to **Global Unsubscribe**. Warning: it blocks *all* mail to that recipient, including password resets.
- Suppression table:

| Type | Rejected by | Reason | Keep suppressing? |
|---|---|---|---|
| Block | recipient server | IP or content | **No** |
| Bounce | recipient server | recipient address problem | Yes |
| Invalid Email | recipient server | address not found | Yes |
| Spam Report | recipient | marked as spam | Yes |
| Global Unsubscribe | recipient | opted out of everything | Yes |
| Group Unsubscribe | recipient | opted out of one group | Yes |

- **Bypass filters** (use only when regulation requires delivery):
  - all lists: v3 `mail_settings.bypass_list_management.enable: true`; X-SMTPAPI `filters.bypass_list_management.settings.enable: 1`.
  - granular, v3 only: `bypass_spam_management`, `bypass_bounce_management`, `bypass_unsubscribe_management`. These can be combined with each other but **not** with `bypass_list_management`.
  - FLAG: the comparison table on this page looks wrong. It shows `bounce` and `unsubscribe` both ignoring the bounce list **and** global unsubscribes, and neither ignoring group unsubscribes. Verify against the Mail Send reference before reproducing it. Also typo "X-STMPAPI."
- The large v3 example payload on this page shows personalizations (to, cc, bcc), a per-personalization `from`, `reply_to`, `attachments` (base64), `categories`, `send_at`, `batch_id`, `asm.group_id` plus `groups_to_display`, `ip_pool_name`, `mail_settings` (bypass_list_management, footer, sandbox_mode), and `tracking_settings` (click_tracking.enable_text, open_tracking.substitution_tag `%open-track%`, subscription_tracking).
- Global Unsubscribes (modified 2026-07-21): tags `<%asm_global_unsubscribe_url%>` (link text "Unsubscribe From All Emails") and `<%asm_global_unsubscribe_raw_url%>`. Filter by date, remove entries, **Download as CSV**. Global Suppressions API.
- Group Unsubscribes (modified 2026-07-21): tags `<%asm_group_unsubscribe_url%>` ("Unsubscribe From This List") and `<%asm_group_unsubscribe_raw_url%>`. **ASM tags only render if the request passes an unsubscribe group.**
- Unsubscribe Groups management (https://www.twilio.com/docs/sendgrid/ui/sending-email/create-and-manage-unsubscribe-groups, modified 2026-10-08):
  - Path: **Marketing → Unsubscribe Groups → Create New Group** (name, description, "Display this group on your unsubscribe preferences page").
  - Preview the Unsubscribe and Preferences pages.
  - In the Design Editor, drag the Unsubscribe module and choose a group, Create, Use Global, or a custom link (`{{{unsubscribe}}}`). Code Editor templates include a default block with `{{{unsubscribe}}}` and `{{{unsubscribe_preferences}}}` plus the sender address tags `{{Sender_Name}}` etc.
  - Add recipients by CSV upload, manually, or by API. Export emails a download link.
  - GAP: no group-count limit is stated in the guide pages.
- Design & Code Editor reserved tags (https://www.twilio.com/docs/sendgrid/ui/sending-email/editor, modified 2026-11-13): `{{first_name}}`, `{{last_name}}`, `{{email}}`, address fields, `{{phone_number}}`, `{{whatsapp}}`, `{{{unsubscribe}}}`, and more. These are Marketing Campaigns contact fields.
  - FLAG: the table shows `{{alternate_emails}` with a missing brace.

#### Tracking settings (not linked from the guide; covered for the brief)
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/tracking (modified 2026-03-12)
- Privacy: tracking pixels count as behavioral tracking under many privacy laws. Marketing Campaigns turns open tracking **on by default**, so get consent.
- Path: **Settings → Tracking**, then:
  - **Open Tracking**: a 1-pixel image. Logs *unique opens* and *opens*. It is served from your branded link domain if one is set up.
  - **Click Tracking**: rewrites links and tracks **up to 1,000 links per email**. There is an option "Also enable click tracking in plain text emails."
  - **Subscription Tracking**: Replacement Tag (for example `[unsubscribe]`), HTML and plain-text content with the link text wrapped in `<% %>`, and a landing page HTML.
  - **Google Analytics**: utm Campaign Source, Medium, Term, Content, Name.
- SEQ requires open tracking (section 8).

#### Mail settings (not linked from the guide; covered for the brief)
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/mail (modified 2026-07-23). Path: **Settings → Mail Settings**.
- **Address Allow List**: an email address or domain that is never suppressed. Bounces, blocks, and unsubscribes are ignored for it. This setting is the "bypass list."
- **Bounce Purge**: auto-deletes soft or hard bounces after **1–3650 days**.
- **Event Notification**: the legacy single-webhook view. It is now Event Webhooks.
- **Footer**: HTML and text footer. Not available in the Marketing Campaigns editor.
- **Forward Bounce**: forwards **Bounce** events only, not Blocks. Not charged. (Also in bounces doc: Settings → Mail Settings → Forward Bounce Messages.)
- **Forward Spam**: not charged. It also receives mail to abuse@ and postmaster@ on your return-path subdomain when the domain is authenticated.
- **Legacy Email Template**: superseded by dynamic templates.
- FLAG (deprecated): **BCC, Plain Content, and Spam Checker were removed "due to low usage"** (see retired-mail-settings). Spam Checker used a SpamAssassin threshold (default 5.0, range 1–10). The API key permission list still shows BCC, Plain Content, and Spam Checker scopes.
- **Sandbox mode** (https://www.twilio.com/docs/sendgrid/for-developers/sending-email/sandbox-mode, modified 2026-07-17):
  - Set `mail_settings.sandbox_mode.enable: true` (a boolean, unquoted).
  - It validates the request without delivering, generates no events, and **consumes no credits**.
  - Valid requests return **200 OK** instead of **202**. With `template_id`, the template content is not validated.
  - The error for a quoted boolean is "The sandbox mode enable param should be a boolean value."
  - GAP: the onboarding guide never mentions sandbox mode, although it is the natural API test step.

### Step 5: Integrate and test your mail send (required; developer helpful)
- You can use the Email API (HTTP) or SMTP. There are SDKs for **C#, Go, Java, Node.js, PHP, Python, Ruby** (github.com/sendgrid/sendgrid-*). The OpenAPI spec is at github.com/twilio/sendgrid-oai. Dynamic Templates are available for designs.

| Action | Level |
|---|---|
| Email API Quickstart in your language (/docs/sendgrid/for-developers) | Recommended |
| Prepare to send with SMTP | Optional |
| Design a test email (editor reserved substitution tags) | Required |
| Send a test email (Email Testing) | Required |

#### API getting started
Source: https://www.twilio.com/docs/sendgrid/for-developers/sending-email/api-getting-started (modified 2026-07-17)
- Host: always `https://api.sendgrid.com/v3/`. Use the hostname, not SendGrid IPs, which "occasionally change without notice."
- Auth uses an `Authorization: Bearer` API key. "**Basic Authentication is no longer accepted.**" The body is JSON.
- First send:
  ```bash
  curl --request POST --url https://api.sendgrid.com/v3/mail/send \
  --header 'Authorization: Bearer <<YOUR_API_KEY>>' --header 'Content-Type: application/json' \
  --data '{"personalizations":[{"to":[{"email":"john.doe@example.com","name":"John Doe"}],"subject":"Hello, World!"}],"content":[{"type":"text/plain","value":"Heya!"}],"from":{"email":"sam.smith@example.com","name":"Sam Smith"},"reply_to":{"email":"sam.smith@example.com","name":"Sam Smith"}}'
  ```
  Without sender authentication, check the spam folder.
- CONFLICT 11 (message size): this page says "The total message size should not exceed **20MB**." The Mail Send overview (https://www.twilio.com/docs/sendgrid/api-reference/mail-send, modified 2026-08-14) says the total size "must be less than **30MB**." The Mail Send overview is the canonical one.

#### Mail Send limits
Source: Mail Send overview (modified 2026-08-14) and reference https://www.twilio.com/docs/sendgrid/api-reference/mail-send/mail-send (modified 2025-09-25)
- Total size less than **30MB** including attachments.
- **At most 1,000 recipients per request**, counting to, cc, and bcc across all personalizations.
- `custom_args` total less than **10,000 bytes**.
- `reply_to_list` at most **1,000**.
- `send_at` can be **at most 72 hours ahead**.
- Gzip body compression (`Content-Encoding: gzip`, at most 30MB) is available to some high-volume accounts.
- Tip: schedule off-peak (for example 10:53, not 11:00) to reduce deferrals.
- Dynamic templates:
  - Path: **Email API → Dynamic Templates**. Templates have versions, and one version is "Make Active."
  - Mail Send passes `template_id` and `personalizations[].dynamic_template_data`. Handlebars helpers include if/else, unless, greaterThan, lessThan, equals, notEquals, and, formatDate, insert, and each (using-handlebars, modified 2025-09-25).
  - FLAG: the dynamic templates page says a template ID is "`d-` followed by **62** hexadecimal characters." Actual IDs are `d-` plus 32 hex characters. Verify.

#### SMTP tutorial
Source: https://www.twilio.com/docs/sendgrid/for-developers/sending-email/getting-started-smtp (modified 2026-11-13)
- Host and port: `smtp.sendgrid.net` **port 587**, which "should avoid rate limiting or connection blocking from ISPs."
- Username: the literal `apikey` (base64 `YXBpa2V5`). Password: the base64-encoded API key (`echo -n '<KEY>' | openssl base64`). Never encode the key on a website, and watch for line-wrap newlines.
- Flow: `AUTH LOGIN` → 235 → `MAIL FROM` → 250 → `RCPT TO` → 250 → `DATA` → 354 → headers (To, **From is required**, or the message is blocked per RFC 5322), Subject, body → `.` → `250 Ok: queued as …` → `quit`.
- The key needs Mail Send permission. Verify your Sender Identity first.
- X-SMTPAPI header for custom handling (categories, unique_args, filters).
- FLAG: the page says the server replies `{PASSWORD}` to request the *username*. Real servers send `334 VXNlcm5hbWU6` and then `334 UGFzc3dvcmQ6`.

#### Email Testing
Source: https://www.twilio.com/docs/sendgrid/ui/sending-email/email-testing (modified 2026-11-13)
- Three tests:
  - **Inbox Rendering Test**: about 100 client and device combinations, for example Apple Mail 16, Outlook 2016–2021 and 365, Gmail on Pixel 6–10, iPhone 13–17 on iOS 15–26, and webmail (AOL, Gmail, Outlook.com, Yahoo, GMX, Web.de, T-Online, Libero, Free.fr).
  - **Spam Test**: B2C and B2B filters.
  - **Link Validation Test**: free, and included with rendering. It checks the link title attribute, a valid http(s) target (tel and mailto fail), the redirect count, and deny-list reputation.
- Credits come with your plan and **expire monthly**. Add-on packs renew monthly.
- Basic test: **Marketing → Single Sends → [send] → Test Your Email → Send Test Message**. The subject is prefixed "Test - ".
- You need a Sender and a subject. If the subject uses Handlebars, add Preview → Test Data.
- CONFLICT 12 (what the test step covers): the guide's "Send a test email (Required)" links to Email Testing. That page describes testing **Marketing Campaigns Single Sends and Dynamic Templates**, not raw Mail Send API payloads. An API-first team would test with sandbox mode plus live sends to seed inboxes. The guide does not say this.

### Step 6: IP warm-up (recommended)
Guide text:
- A new IP is "cold." ISPs scrutinize cold IPs, and sending large volume too fast gets mail filtered and drops reputation, which costs time to rebuild.
- "We strongly recommend that you plan and execute a steady IP warm-up." You will "reach peak performance faster" than if you skip it.
- Actions: review how warm-up works (recommended); use the guidelines PDF to create a schedule and start sending (recommended).

Definition of Done (Build): a parent account; Subusers for each use case or customer; Teammates for each parent and Subuser; an authenticated domain; API keys; an API or SMTP integration; **at least one warm IP**. Optionally: global and group unsubscribe settings and link branding enabled.
- FLAG: the DoD requires "at least one warm IP," but Step 6 is only "recommended" and shared-IP (Essentials) accounts have no dedicated IP to warm.

---

## 6. IP warmup detail

### 6.1 Warm up an IP address
Source: https://www.twilio.com/docs/sendgrid/concepts/reputation/warm-up-ip-addresses (modified 2026-07-17)
- Warm up any new dedicated IP. **Re-warm it if it has not sent in more than 30 days.** Volume is the main spam signal, so start low to moderate.
- "Establishing a positive reputation as a sender takes less effort than repairing an existing reputation."
- **Manual warmup**: follow the IP Warmup Schedule PDF.
- **Automated warmup**:
  - SendGrid caps the **hourly** volume on the warming IP. Overflow goes to other available IPs, including other warming IPs that still have capacity.
  - With no other IP, SendGrid makes quick retries, then retries **about every 15 minutes**, until messages **expire after 72 hours** (deferrals).
- Transactional senders: "don't focus on a strict IP warmup schedule. You can't control the rate at which transactional emails trigger." Marketing senders should warm, and "the slower you can warm up the better."
- **Automated warmup hourly limits** (day: emails per hour):
  0: 20 · 1: 28 · 2: 39 · 3: 55 · 4: 77 · 5: 108 · 6: 151 · 7: 211 · 8: 295 · 9: 413 · 10: 579 · 11: 810 · 12: 1,000 · 13: 1,587 · 14: 2,222 · 15: 3,111 · 16: 4,356 · 17: 6,098 · 18: 8,583 · 19: 11,953 · 20: 16,734 · 21: 23,427 · 22: 32,798 · 23: 45,917 · 24: 64,284 · 25: 89,998 · 26: 125,997 · 27: 176,395 · 28: 246,953 · 29: 345,735 · 30: 484,029 · 31: 677,640 · 32: 948,696 · 33: 1,328,175 · 34: 1,859,444 · 35: 2,603,222 · 36: 3,644,511 · 37: 5,102,316 · 38: 7,143,242 · 39: 10,000,539 · 40: 14,000,754 · 41: 19,601,056.
  - After day 41, the IP leaves automated warmup.
  - The growth is about ×1.4 per day.
  - FLAG: day 12 (1,000) breaks the curve. ×1.4 from 810 would be about 1,134, and day 13 jumps ×1.59. It may be a rounded or capped entry.
- Console path: **Settings → IP Addresses → action menu → Edit Your Dedicated IP Address → Use Automated IP warmup → Save**. There is also an **IP Warmup API** (scopes `ips.warmup.*`).
- "Why don't other ESPs require warmup?" Many put everyone on shared IPs. "SendGrid Free and Essentials customers leverage our shared pools and therefore don't require a warm up strategy." (See FLAG 1 on "Free.")

### 6.2 Comparing manual and automated warmup
- CONFLICT 13 (how long warmup takes): the manual PDF reaches **1M per day by day 21**. On the automated schedule, day 21 allows 23,427 per hour (about 562k per day at a flat rate), and 1M per hour is not reached until day 33. The automated program runs **41 days**. These are different models (daily vs hourly caps), but the booklet should not quote a single "warmup length."

### 6.3 Generic IP Warmup Schedule PDF
Source: https://docs-resources.prod.twilio.com/documents/Generic_IP_Warmup_Schedule.pdf (SendGrid-branded, undated)
- Page 1, "*Based on 1M/day sending volume*". Day: total recommended daily volume:
  1: 50 · 2: 100 · 3: 500 · 4: 1,000 · 5: 2,000 · 6: 4,000 · 7: 8,000 · 8: 16,000 · 9: 25,000 · 10: 35,000 · 11: 50,000 · 12: 75,000 · 13: 100,000 · 14: 150,000 · 15: 200,000 · 16: 275,000 · 17: 375,000 · 18: 500,000 · 19: 650,000 · 20: 825,000 · 21: 1,000,000.
  - Pro tips: (1) send to your most engaged segments first, and don't expand to less-engaged audiences until performance is healthy. (2) Schedules vary with list age, hygiene, spam reports, engagement, content, and domain distribution, and following one is no guarantee.
- Page 2, **IP Allocation** (IPs: total daily volume):
  1–2: 25k, 50k, 100k, 200k, 400k, 800k, 1.5M, 2M, 3M · 2–3: 5M, 8M · 3–4: 10M, 12M · 4–5: 14M, 16M · 5–6: 18M, 20M · 6–7: 22M · 7–8: 25M · 8–10: 30M · 10–12: 35M.
  - Tips: (1) avoid using more IPs than your volume dictates. Spammers "snowshoe" across many IPs, so extra IPs look suspicious. (2) Some ISPs have strict traffic limits, so know your database composition.
- Consistency check: the Dedicated IP page's "1 IP per 3–4M per day" roughly matches the PDF (for example 10M per day needs 3–4 IPs). Its "2 IPs at 250k per month" is driven by stream separation, not capacity.

---

## 7. Milestone 4: Monitor and Optimize

Source: https://www.twilio.com/docs/sendgrid/onboarding/email-api/monitor-and-optimize (modified 2026-07-23)

Goals: assess performance, maximize email quality, and plan deliverability improvements.

### Step 1: Monitor your email program (recommended)
- **Event Webhook**: "strongly recommend[ed]." It sends raw delivery and engagement events to a destination you own, which gives "maximum flexibility." Also track global stats and bounces through the API.
- **Email Activity Feed**: a recent-activity snapshot to drill into individual messages. The guide says: "by default Twilio SendGrid will only store this data for **30 days** unless you purchase additional activity history."
- **Analytics and reporting**: Statistics dashboards. **Deliverability Insights** gives a higher-level view.
- **Categories and Unique Arguments**: categories track a campaign, event, or launch. The guide says "Unique Arguments are **unlimited**" and let you track granular per-message data.
- **Alerts**: usage limits, click or spam reports, sent on a cadence you choose.

| Action | Necessity |
|---|---|
| Integrate with Event Webhook | Recommended |
| Configure Event Webhook Security Features | Recommended |
| Understand email events and data (links to stats-overview) | Recommended |
| Enable global email statistics in the API | Recommended |
| Start retrieving bounce rates via API | Recommended |
| Read Category Stats vs Unique Arguments (blog) | Recommended |
| Learn Categories | Recommended |
| Learn Unique Arguments | Recommended |
| Email Activity Feed | Recommended |
| Deliverability Insights dashboard | Recommended |
| Configure Alerts | Optional |

#### Email Activity Feed
Source: https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-activity-feed (modified 2026-01-22)
- Path: **Activity** in the left nav.
  - Search by To address (fuzzy matching) and date.
  - **Advanced Search**: Events is / is not one of Blocked, Bounced, Clicked, Deferred, Delivered, Dropped, Global Unsubscribe, Group Resubscribes, Group Unsubscribes, Opened, Processed, Spam Report.
  - Filterable fields: API Key ID and Name, Categories, Dates, Events, From, Message ID, number of clicks and opens, requesting and sending IP, Status, Subject, **Teammate**, To, template ID and name, unsubscribe group ID and name. Toggle any or all matching.
- **Export CSV** is emailed as a link and is limited to the **last 1 million events**.
- Reseller and extra-high-volume accounts only see Legacy Email Activity. **Data is stored in the US.** Parse events are not logged.
- Missing IP notes: a Deferred event may have no IP (paused for an MX issue). An async Bounce has no IP.
- CONFLICT 14 (Activity retention): the guide says Activity is **stored 30 days by default** unless you buy more history. The Email Activity Feed page says "If you purchase the Email Activity history add-on, the feed retains events for **up to 30 days**," which implies 30 days is the *paid* tier and the default is shorter. The default is commonly 3 days, but no page in this set states the default. Resolve before publishing. The safer statement is "30 days requires the Email Activity history add-on."

#### Statistics
Source: https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/stats-overview (modified 2026-11-05)
- **Email Insights** is now a separate analytics product with prebuilt dashboards. The Stats pages and APIs remain.
- Reports:
  - Overview, Global
  - **Category** (stats kept **13 months**) and Category Comparison (**up to 10**)
  - Subuser and Subuser Comparison (**up to 10**)
  - Geographical, Email Clients and Devices
  - Mailbox Provider and Comparison, Browser and Comparison
  - Parse Webhook
  - Top 5 Categories
- Metrics: Blocks, Bounces, Clicks, Delivered, Invalid Emails, Opens, Requests, Spam Reports, Unique Opens, Unique Clicks, Unsubscribes (**global only, excluding group**), Unsubscribe Drops.
- Filters: metric, date, and grouping (day, week, or month). The timezone comes from account settings.
- De-dupe on message ID plus event for accurate unique counts.
- API: `GET /v3/stats` (retrieve-global-email-statistics, modified 2026-07-02). Bounces API (modified 2026-03-13).
- Paid **Expert Insights** comes with a deliverability consultant.

#### Categories
Source: https://www.twilio.com/docs/sendgrid/for-developers/sending-email/categories (modified 2026-07-17)
- Categories group mail by **broad topic**. Use unique or custom args for per-message identifiers.
- Encoding: 7-bit US-ASCII. Strings only.
- Limits:
  - **10 categories per message**.
  - Recommended **about 100 total unique categories**. Many unique categories slow processing.
  - Stored category stats: **1,000 per day on paid plans, 100 on free**.
  - Beyond the limit, only the top categories by stats volume are retained (ties sorted alphabetically), and the rest are deleted on a **7-day rolling** basis: everything is kept for 7 days, then trimmed from day 8.
  - Pull the stats out via the Event Webhook or the Categories API.
- Not-PII warning applies.

#### Unique arguments / custom args
Source: https://www.twilio.com/docs/sendgrid/for-developers/sending-email/unique-arguments (modified 2025-12-04)
- `unique_args` is used by **SMTP API and v2 Mail Send only**. v3 uses **`custom_args`**. Values are strings only.
- "Unlimited number... **up to 10,000 bytes**."
- They appear flattened in webhook events.
- Caution: they are not attached to bounces that come back via `Return-Path`.
- CONFLICT 15: the guide says Unique Arguments are "**unlimited**," while the page caps them at 10,000 bytes (and the Mail Send API caps `custom_args` at 10,000 bytes). The guide also uses the SMTP/v2 term "Unique Arguments" for a Web-API-focused guide. The v3 equivalent is `custom_args`.
- FLAG: the page's own example puts `"customerAccountNumber": "{US_BANK_ACCOUNT_NUMBER}"` into unique_args, right next to the warning never to put PII there.

#### Deliverability Insights
Source: https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/deliverability-insights (modified 2026-07-23)
- Path: **Stats → Deliverability Insights**. The data can lag **up to 48 hours**. For real-time data, use the Event Webhook.
- Tabs: **Overview, Mailbox Providers, Bounced & blocked, Spam & Unsubscribes**.
  - The Overview shows Processed, Delivered, Bounce & Blocked, and Unique Opens.
  - Delivered means accepted. The provider then chooses spam, inbox, a tab (Promotions, Updates, Social, which "is the deliverability equivalent of reaching the inbox"), or accept-and-delete.
- "Big 4 / **MAGY**": Microsoft, AOL, Gmail, Yahoo.
- **Thresholds and examples**:
  - Audit address collection if your bounce rate is **consistently above 5%**.
  - Example: 2% overall but 10% at Yahoo. Investigate provider-specific collection.
  - **Aim for a block rate of 3% or less** at each primary provider.
  - **Spam report rate above 0.1% is excessive**, and 0.1% or higher at any single provider is a risk.
  - Example: Gmail and Yahoo at 99% delivered with Microsoft at 89% means Microsoft filters distrust you.
  - Open-rate swings of **5–10%** at one provider suggest one message type is going to spam.
  - Recipients who have not opened or clicked in **3 months** need a sunset policy.
- List hygiene:
  - type the address twice
  - **confirmed opt-in** (optionally only for a problem provider)
  - address validation
  - captcha
  - no purchased, scraped, or rented lists.
- Block causes:
  - suspicious links
  - hidden fields
  - same-color text
  - single-image emails
  - technical failures: unreachable server, DNS lookup failure, **full mailbox**, sending too fast.
- Unsubscribes don't directly hurt reputation. Don't hide the unsubscribe link. Offer a "**downsubscribe**" (lower-frequency) option.
- FLAG: "Mailbox Providers, most notably **Gmail, do not send back Spam Report data**." Gmail does not provide per-recipient FBL data to senders, but it does provide aggregate spam rates via Postmaster Tools. Worth nuancing.
- FLAG: the spam threshold is 0.1%. Gmail and Yahoo's 2024 bulk-sender rules use 0.3% as the hard ceiling, with 0.1% as the target. The guide does not mention 0.3%.

#### Alerts
Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/alerts (modified 2026-07-23)
- Frequencies: as needed, hourly, daily, weekly, monthly. You can change the recipient address. Add an alert with "+" or **Add Alert**.
- Types:
  - **Usage limit**, at a **90%** threshold. It is auto-created for accounts and Subusers without one as of, or created after, **May 5, 2015**, and for Subusers with credit limits, but not for unlimited ones.
  - **Statistics notifications**. Daily alerts include trailing 7-day stats.
- FLAG: the guide says alerts cover "click or spam reports," but the Alerts page only lists usage-limit and statistics alerts. The May 2015 reference is dated.

### Step 2: Email writing and design strategies (recommended)
| Action | Necessity |
|---|---|
| How to write better emails (blog: email-writing-101) | Recommended |
| What influences opens and clicks (blog) | Recommended |
| Send with dynamic transactional templates | Recommended |
| Handlebars templating | Optional |
| Cross-platform email design | Recommended |

- Cross-platform HTML design (https://www.twilio.com/docs/sendgrid/ui/sending-email/cross-platform-html-design, modified 2026-07-21) covers layout (tables, set cell widths), backgrounds, images, plain-text conversion, and video.
- FLAG: several content links point to **sendgrid.com/blog**, the legacy marketing site. The sendgrid.com docs host is retired, but blog URLs may still redirect to twilio.com/en-us/blog.

### Step 3: Optimize your deliverability (recommended)
- Deliverability means "sending emails that arrive in your recipients' inboxes as intended."
- SendGrid publishes **an annual deliverability guide** (sendgrid.com/marketing/email-deliverability-guide).
- Use Deliverability Insights to track bounce and block classifications.
- **Monitor SEQ score** through the SEQ API (section 8).
- **Reputation monitoring**: "Twilio SendGrid does not offer services that help you track the reputation of your IPs and domains." Use third parties: **250ok, Return Path, Sender Score, Google Postmaster** (see CONFLICT 3).
- **Managing suppressions**: refresh team knowledge over time, because properly managed lists improve reputation.
- Actions (all recommended): Deliverability Guide; Bounce and Block Classifications (blog); Blocks docs; Bounce docs; Suppressions; Unsubscribe Groups (two links to the same page).

#### Bounces and blocks
- Bounces (https://www.twilio.com/docs/sendgrid/ui/sending-email/bounces, modified 2026-11-13):
  - Path: **Suppressions → Bounces**. Filter by date ("All Time"), use the gear icon for Export CSV or Delete All, or select and Delete.
  - Removing an address allows sending to it again.
  - Types: **synchronous** (rejected during delivery) and **asynchronous** (accepted, then bounced).
  - Forward Bounce Messages: **Settings → Mail Settings → Forward Bounce Messages → Enabled**. Interactions with the forwarded notice are tracked against the original message.
  - "Repeat bounce": when you resend to a suppressed address, it is dropped.
- Blocks (https://www.twilio.com/docs/sendgrid/ui/sending-email/blocks, modified 2026-07-21):
  - Causes: IP on a deny list, ISP block, content filter. Check the Block Reason.
  - **A block does not add the address to a suppression list.**
  - Path: **Suppressions → Blocks**, with the same controls. There is a Blocks API.
  - FLAG: the page says a block is a rejection "for a content reason" but then lists IP and deny-list causes. The Activity Feed says "Blocks are temporary and don't suppress future sends." The Activity Feed's "Bounced" definition includes "delivery attempted to unsubscribed recipients," which conflicts with Dropped semantics. Minor.

### Definition of Done (Monitor)
- Event Webhook enabled
- Alerts on for key owners
- Email Activity reviewed for at least one campaign
- Deliverability Insights reviewed for at least one campaign
- At least one unique category created
- At least one reusable template
- Deliverability Guide read
- At least one reputation-monitoring practice.

Ongoing practices:
- regular team review of Deliverability Insights
- domain and IP reputation monitoring
- reusable templates with consistent fonts and designs
- an editorial practice
- periodic review of deliverability strategy.

Help: **Twilio Professional Services** covers reputation, content, dedicated IP configuration, and **custom IP warmup plans**. The Dedicated IP page calls this "Expert Services (Pro and Premier)."

---

## 8. SEQ (SendGrid Engagement Quality)

Source: https://www.twilio.com/docs/sendgrid/api-reference/sendgrid-engagement-quality-api (modified 2026-07-08)
- SEQ correlates with data quality and how "wanted" your mail is. A higher score means likely better inboxing.
- Endpoints: get scores; get Subuser scores. Each Subuser has its own score.
- Scores are **stored at most 90 days**. Available "across all plans, including the free tier."
- **Eligibility**: open tracking on, and **at least 1,000 messages in the previous 30 days**. Without both, no score is returned. EU Subusers cannot be scored accurately.
- Scale: overall **1–5** (5 best), with five sub-metrics each scored 1–5. Example: overall 4 = recency 4, open rate 5, bounce rate 5, bounce classification 5, spam 5.
- Metrics:
  1. **Engagement recency**: the percentage of unique addresses sent to in the **last 30 days** that engaged (opened or clicked) in the **last 90 days**. Apple machine opens are excluded.
  2. **Unique open rate**: unique opens over the **last 7 and 30 days** at your **top 5 mailbox providers**, using the lowest value. Apple machine opens, blocks, and bounces are excluded.
  3. **Bounce rate**: permanent (non-existent address) bounces over 7 and 30 days, using the highest.
  4. **Bounce classification**: bounces classed Reputation or Content (2 of the 7 classes).
  5. **Spam rate**: complaints over the short term (**7 days**).
- Advice:
  - Dynamic sunset policy: after 1 month of no engagement, send less; after 3 months, send even less; after 6 months, send a re-engagement campaign; then remove non-responders.
  - Confirmed opt-in is the "gold standard."
  - A/B testing.
  - Separate marketing and transactional streams into Subusers (it links back to the Strategy milestone).
  - Email address validation API.
  - Blocklist checks.
- Use SEQ to group Subusers into IP Pools by habits and reputation.
- FLAG: the open rate metric uses two windows (7 and 30 days) but says "the lowest rate of these **three** measures."

---

## 9. Cross-cutting topics the brief requested

### 9.1 Account architecture summary (for booklet)
- Parent account:
  - owns billing and credits
  - is the only account that buys IPs, sets up rDNS, and assigns IPs to Subusers
  - holds Teammates and SSO.
- Subusers:
  - require Pro, Premier, or Advanced Marketing Campaigns; up to 15 by default (more via support)
  - each has isolated contacts, templates, suppressions, data, stats, reputation, and SEQ
  - share the parent's credits, optionally with credit limits
  - can be global or EU, with the region locked at creation
  - parent API calls reach them through `on-behalf-of`.
- Not shared between parent and Subusers: suppressions, templates, contacts, stats, authenticated domains (unless assigned), and API keys (each account's own).
- Shared: billing and credits, IPs (when allowed), and domains assigned to a Subuser.
- Teammates: people with access to the parent, specific Subusers, or both. The Free and Essentials limit is 1 (see FLAG 1); Pro and up allow 1,000 plus SSO. Only admins impersonate Subusers.
- API keys: at most 100 per account. Full, Custom/Restricted, Billing (exclusive), or Email Address Validation. Use the least privilege needed, for example `mail.send` only for the sending app.
- Recommended structures:
  - Direct brand: two Subusers (transactional and marketing), with subdomains `t.` and `m.`, and at 250k+ per month one IP or pool each.
  - ISV: one Subuser per client.
- IP Pools group IPs per stream (rDNS required). Select one per send with `ip_pool_name`.

### 9.2 Sending options recap
- Web API v3 (recommended): Bearer key, JSON, 202 Accepted, SDKs in 7 languages, sandbox mode, scheduling (72 hours ahead), dynamic templates, `custom_args`, and the most features.
- SMTP: `smtp.sendgrid.net:587`, user `apikey`, X-SMTPAPI header, `unique_args`. More failure points, less secure, more latency. Suits legacy and CRM clients.
- Marketing Campaigns: UI. Needs five components: a verified timezone (**Settings → Account Details**), a sender, notification recipients (**up to 10 addresses**), contacts (CSV, signup forms, manual, or API), and an opt-out or unsubscribe group (https://www.twilio.com/docs/sendgrid/ui/sending-email/how-to-send-email-with-marketing-campaigns, modified 2026-10-08). Not available to EU Subusers.

### 9.3 Navigation quick reference (app.sendgrid.com)
- Settings → Subuser Management (/settings/subusers)
- Settings → Teammates
- Settings → API Keys (/settings/api_keys)
- Settings → Two-Factor Authentication
- Settings → Account Details → Your Products → Change Plan
- Settings → IP Addresses (/settings/ip_addresses) → Add an IP Address / IP Pools
- Settings → Sender Authentication (/settings/sender_auth) → Domain Authentication / Link Branding / Reverse DNS / Single Sender Verification
- Settings → Tracking (Open, Click, Subscription, Google Analytics)
- Settings → Mail Settings → Event Webhooks, Forward Bounce, Forward Spam, Footer, Address Allow List, Bounce Purge
- Suppressions → Bounces / Blocks / (Global Unsubscribes, Invalid Emails, Spam Reports)
- Marketing → Unsubscribe Groups; Marketing → Single Sends (Email Testing)
- Email API → Dynamic Templates
- Activity (Email Activity Feed, /email_activity)
- Stats → Overview / Deliverability Insights

### 9.4 Retention and timeline numbers
| Item | Value | Source |
|---|---|---|
| Email Activity | 30 days, but default vs add-on is in conflict (CONFLICT 14) | guide vs activity feed |
| Activity export | last 1M events | activity feed |
| Category stats | 13 months; top 100/1,000 per day after a 7-day rolling trim | stats, categories |
| SEQ scores | 90 days | SEQ |
| Webhook retries | up to 24 h rolling | webhook |
| Deferral retries | about every 15 min, expire at 72 h | warmup |
| DNS verification | up to 48 h | auth pages |
| Teammate invitation | 7 days | teammates |
| Deliverability Insights lag | up to 48 h | DI |
| Free trial | 60 days, 100 per day | upgrade |
| Re-warm IP | idle more than 30 days | warmup |
| Automated warmup | 41 days | warmup |
| Manual warmup to 1M per day | 21 days | PDF |
| Max schedule-ahead (`send_at`) | 72 h | Mail Send |

### 9.5 Key limits
| Limit | Value |
|---|---|
| Subusers | 15 (Pro, Premier, Adv MC); more via support |
| Teammates | 1 (Free/Essentials), 1,000 (Pro+) |
| API keys | 100 per account |
| Authenticated domains / link brandings | 3,000 each per user and per Subuser |
| Recipients per Mail Send | 1,000 (to+cc+bcc across personalizations) |
| Message size | <30MB (CONFLICT 11: 20MB on API getting started) |
| custom_args / unique_args | 10,000 bytes |
| reply_to_list | 1,000 |
| Categories | 10 per message; ~100 unique recommended |
| Click-tracked links | 1,000 per email |
| Dedicated IP self-serve adds | 1 per month |
| IPs | ≥2 at 250k per month; 1 per 3–4M per day |
| SPF | 10 DNS lookups; 512 bytes |
| DKIM / SPF TXT | 512 bytes; DKIM key 1024 or 2048 bits |
| Custom DKIM selector | 3 characters |
| Return-path default label | 4 random alphanumerics |
| SEQ eligibility | ≥1,000 messages per 30 days plus open tracking |
| Usage alert | 90% |
| Bounce Purge | 1–3650 days |
| MC notification recipients | 10 |

### 9.6 Affirmative Consent
Source: https://www.twilio.com/docs/sendgrid/glossary/affirmative-consent (modified 2025-11-07)
- Definition: "The informed, explicit acceptance that a recipient granted you to receive your email." It must be given to **each sender**, in an explicit, informed, and unambiguous manner.
- You must offer every recipient:
  1. the choice to give or withhold consent;
  2. your identity, how you will use their address, and the subject matter of the emails;
  3. how to withdraw consent at any time.
- **Renewal**: after an extended period of non-engagement, you must obtain consent again (reconfirmation). No duration is given.
- **Non-transferable**: consent covers only that subject matter and cannot be transferred to other parties.
- **Retain proof** of consent until it is withdrawn.
- **Transactional email does not require affirmative consent**: non-marketing messages about an action or transaction the recipient took, and updates about it.
- Related guide practices: confirmed opt-in (DI, SEQ), the Marketing Campaigns note that "US, Canadian, and EU regulations require specifying a sender," and the tracking-consent note.
- GAP: no milestone step operationalizes consent (no step to record proof, no reconfirmation cadence). The 3/6-month sunset cadence in SEQ is the closest proxy.

---

## 10. Consolidated FLAG / CONFLICT list

1. CONFLICT (free plan): Strategy, warmup, SEQ, categories, and teammates refer to a "Free" plan or tier. The Upgrade page describes a one-time 60-day trial (100 per day), and the Dedicated IP page says "Trial and Essentials."
2. CONFLICT (included IP): "Pro 100k or higher" (Subusers page) vs "one IP with Pro" (Dedicated IP page).
3. CONFLICT and FLAG (reputation tools): the guide lists 250ok, Return Path, Sender Score, Google Postmaster (dated vendor list). The Dedicated IP page lists Postmaster, SNDS, MX Toolbox.
4. CONFLICT (auth method): Automating Subusers uses Basic auth, but the API getting started page says Basic auth is not accepted and the 2FA page says it is blocked.
5. CONFLICT (one page): the domain authentication bullets call the two DKIM CNAMEs "link branding" records and claim SendGrid maintains DMARC. The table shows s1/s2 as DKIM, and DMARC is a static TXT record.
6. Record count: DKIM page "three CNAMEs" vs domain authentication "four records." Reconciled: 3 CNAMEs plus 1 TXT.
7. CONFLICT (subdomains): separate-subdomain advice vs "type only your root domain" and the rDNS note that the root domain's reputation is shared.
8. CONFLICT (SPF): `-all` example vs `~all` in generated records and "ends with ~all." Also `ptr` with no caveat, and the "more than 10 IPs" rDNS claim.
9. CONFLICT (DMARC `pct`): 0–100 vs 1–100. FLAG: "DKIM only validates Envelope From" is wrong.
10. CONFLICT (signed webhook): Optional (Build) vs Recommended (Monitor).
11. CONFLICT (message size): 20MB (API getting started) vs 30MB (Mail Send overview).
12. CONFLICT (test step): "Send a test email" links to Marketing Campaigns / Dynamic Template Email Testing, not API testing. Sandbox mode is never mentioned.
13. CONFLICT (warmup length): manual PDF 21 days to 1M per day vs automated 41-day hourly schedule. FLAG: day-12 anomaly in the automated table. Also, "ISP/ESP/mailbox provider" are used interchangeably, so define them in the booklet.
14. CONFLICT (Activity retention): "30 days by default" (guide) vs "30 days with the add-on" (feed page).
15. CONFLICT (unique args): "unlimited" (guide) vs 10,000 bytes. The guide also uses the SMTP/v2 term rather than v3 `custom_args`.
16. FLAG (deprecated): Mail Settings BCC, Plain Content, and Spam Checker are retired. The v2 `eventnotify` warning and the `sendgrid.api-docs.io` link are legacy. Domains and branded links from before 2015 cannot be edited. The Alerts May 5, 2015 note. Many sendgrid.com/blog links.
17. FLAG (copy errors): API key "longer than 69 characters" wording; `setx` syntax; "Delete API key" text copied from "edit"; link branding "Return Path box"; DKIM `m1._example.com`; rDNS `01` vs `o1`; editor `{{alternate_emails}`; template ID "62 hex characters"; SMTP `{PASSWORD}` prompt; "X-STMPAPI"; the bypass-filter comparison table looks wrong; SEQ "three measures"; the unique_args example uses a bank account number despite the PII warning.
18. FLAG (alerts scope): the guide mentions click and spam-report alerts, but the Alerts page lists only usage and statistics alerts.
19. GAP: MTA and MX are not explained in Foundations. No BIMI anywhere. No DMARC rollout or Gmail-Yahoo 2024 bulk-sender rules (the only spam threshold is 0.1%). No Single Sender Verification step. No sandbox mode. Affirmative Consent is only on the hub page and in the glossary. No per-brand structure. No unsubscribe-group count limit.
20. FLAG (DoD): Build requires "at least one warm IP," but Essentials has no dedicated IP and warmup is only "recommended."

---

## Source URLs (with modified dates where shown)

Guide:
- https://www.twilio.com/docs/sendgrid/onboarding (n/a)
- https://www.twilio.com/docs/sendgrid/onboarding/email-api (2026-07-23)
- https://www.twilio.com/docs/sendgrid/onboarding/email-api/email-foundations (2026-07-23)
- https://www.twilio.com/docs/sendgrid/onboarding/email-api/evaluate-and-plan-your-strategy (2026-07-23)
- https://www.twilio.com/docs/sendgrid/onboarding/email-api/build-and-test-your-application (2026-07-23)
- https://www.twilio.com/docs/sendgrid/onboarding/email-api/monitor-and-optimize (2026-07-23)

Linked from milestones:
- https://www.twilio.com/docs/sendgrid/glossary/affirmative-consent (2025-11-07)
- https://www.twilio.com/docs/sendgrid/glossary/dns (2025-11-20)
- https://www.twilio.com/docs/sendgrid/glossary/spf (2026-10-22)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/dkim-records (2026-07-23)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/dmarc (2026-03-16)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/api-getting-started (2026-07-17)
- https://www.twilio.com/docs/sendgrid/api-reference/api-key-permissions (2026-06-26)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/how-to-send-email-with-marketing-campaigns (2026-10-08)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/getting-started-smtp (2026-11-13)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/subusers (2025-09-25)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/dedicated-ip-addresses (2026-07-23)
- https://docs-resources.prod.twilio.com/documents/Generic_IP_Warmup_Schedule.pdf (undated)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/two-factor-authentication (2026-07-23)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/upgrading-your-plan (2025-09-25)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/teammates (2026-07-23)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/verify-sender-with-spf (2026-07-21)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-domain-authentication (2026-08-28)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-link-branding (2026-08-28)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-reverse-dns (2026-08-10)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/api-keys (2026-08-14)
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/getting-started-event-webhook (2026-07-23)
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/getting-started-event-webhook-security-features (2026-07-23)
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/event (2026-11-05)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/index-suppressions (2026-08-26)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/global-unsubscribes (2026-07-21)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/group-unsubscribes (2026-07-21)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/editor (2026-11-13)
- https://www.twilio.com/docs/sendgrid/api-reference/mail-send/mail-send (2025-09-25)
- https://www.twilio.com/docs/sendgrid/for-developers (2025-09-25)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/email-testing (2026-11-13)
- https://www.twilio.com/docs/sendgrid/concepts/reputation/warm-up-ip-addresses (2026-07-17)
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-activity-feed (2026-01-22)
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/stats-overview (2026-11-05)
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/deliverability-insights (2026-07-23)
- https://www.twilio.com/docs/sendgrid/api-reference/stats/retrieve-global-email-statistics (2026-07-02)
- https://www.twilio.com/docs/sendgrid/api-reference/bounces-api/retrieve-all-bounces (2026-03-13)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/categories (2026-07-17)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/unique-arguments (2025-12-04)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/alerts (2026-07-23)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/how-to-send-an-email-with-dynamic-templates (2026-05-13)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/using-handlebars (2025-09-25)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/cross-platform-html-design (2026-07-21)
- https://www.twilio.com/docs/sendgrid/api-reference/sendgrid-engagement-quality-api (2026-07-08)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/blocks (2026-07-21)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/bounces (2026-11-13)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/create-and-manage-unsubscribe-groups (2026-10-08)

Adjacent pages read for the brief (not linked directly from milestones):
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/web-api-vs-smtp (2026-07-23)
- https://www.twilio.com/docs/sendgrid/api-reference/mail-send (2026-08-14)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/tracking (2026-03-12)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/mail (2026-07-23)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/sandbox-mode (2026-07-17)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/sender-verification (2026-08-12)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/ip-pools (2026-07-23)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/automating-subusers (2026-07-17)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/teammate-permissions (2026-07-23; scope list not reproduced)
- https://www.twilio.com/docs/sendgrid/data-residency and /data-residency/faq (via docs search)
- https://www.twilio.com/docs/sendgrid/data-residency/migrate-subusers (2026-10-07)
