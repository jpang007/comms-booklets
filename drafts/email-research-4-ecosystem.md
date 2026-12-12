# Report: SendGrid ecosystem, plans and timeline

Research notes for the Twilio SendGrid email onboarding booklet. Compiled 2026-12-11.

Scope: plans and pricing, account and security, Marketing Campaigns, Twilio Email (comms.twilio.com), integrations across Twilio (Verify, Flex, Studio, Segment), regions and EU data residency, and a dated 2023–2026 timeline.

Method: Twilio docs search (sources sendgrid, sendgrid_support, segment, twilio_docs, twilio_com). WebFetch on twilio.com/docs, twilio.com/en-us pricing pages and changelog entries. I also scraped the full Twilio changelog HTML, about 140 pages back to May 2020, and filtered it for SendGrid, Twilio Email, Marketing Campaigns, Engage and Flex email entries. sendgrid.com/docs and segment.com/docs are retired. A few Segment search hits still resolve to segment.com/docs URLs. Where a twilio.com/docs/segment equivalent exists, I cite that instead.

Conventions:
- "FLAG:" means the item is dated, likely to change, unverified, or a docs oddity.
- "CONFLICT:" means two Twilio-owned sources disagree.
- Prices are USD and list ("starting at") prices from pages that say "Pricing current as of August 2026" or have no date. Re-check them before printing.

---

## 0. Executive summary (the 15 facts that matter most)

1. **The permanent free plan is gone.**
   - New accounts created from **Mar 25, 2025** get a **60-day free trial**: 100 emails/day; for Marketing Campaigns also 100 contacts.
   - Existing Free Email API and Free Marketing Campaigns plans were retired starting **May 27/28, 2025**, with a 60-day grace period. After that, sending paused and contacts above 100 were deleted.
   - CONFLICT: two changelog posts give different dates (May 27 vs May 28, 2025).
2. **Email API plans:**
   - Free Trial: $0 for 60 days.
   - Essentials: from **$19.95/mo**, 50K–100K emails/mo.
   - Pro: from **$89.95/mo**, 100K–2.5M emails/mo.
   - Premier: custom pricing.
   - Pro and Premier add a dedicated IP, subusers, SSO, 1,000 teammates, 5 event webhooks and email validation credits (2,500 on Pro, 5,000 on Premier).
3. **Marketing Campaigns plans:**
   - Free Trial: 100 contacts, 100 emails/day, 60 days.
   - Basic: from **$15/mo**, up to 100K contacts and 300K emails/mo.
   - Advanced: from **$60/mo**, up to 200K contacts and 1M emails/mo. Automation, dedicated IP, 1,000 teammates and SSO are on Advanced only.
   - Custom: 500K+ contacts.
4. **Sending cap since Jun 25, 2026.** Email API Essentials and Pro are capped at **10x the plan allotment** per month. Reseller accounts are capped at 2.5x.
5. **2FA is mandatory for every SendGrid account.**
   - Basic auth with username and password is not supported for the API or SMTP. Use API keys (username `apikey` for SMTP).
   - SAML 2.0 SSO went GA **Mar 28, 2022**. It is available on Email API Pro and Premier and on Marketing Campaigns Advanced.
6. **Twilio unified login.**
   - Mar 4, 2024: new signups go through a shared Twilio signup page.
   - May 9, 2024: teammate invites go through Twilio.
   - Jul 18, 2024: existing users can link their logins.
   - Jul 15, 2025: multi-account access.
   - Oct 16, 2026: marketplace accounts (Azure, GCP, Heroku, AWS).
7. **New-account vetting.** Accounts are reviewed for up to 24–72 hours after you confirm your email, authenticate a domain, add a card and enable 2FA. The review states are Warned, Suspended (mail queued up to 72 h), Deactivated, Banned and Billing Terminated.
8. **Twilio Email** is a separate, Twilio-native email product.
   - Endpoint `comms.twilio.com/v1/Emails`. It authenticates with Twilio API key SID and secret.
   - GA **May 5, 2026**, after a private beta that started in January 2026.
   - Price: **$0.0013/email**, pay as you go. 30-day trial at 100 emails/day.
   - Twilio says it "does not replace Twilio SendGrid".
9. **EU data residency.**
   - Timeline: Regional Email Sending EU beta on Apr 23, 2024; "Configurable Sending in the EU" GA on Sep 13, 2024; **Data Residency for Email (EU) GA on Jul 15, 2025**.
   - Requirements: Pro or higher, an EU subuser, an EU dedicated IP and the `api.eu.sendgrid.com` endpoint.
   - EU subusers can't use Marketing, Email Activity, Validation or Geostats.
10. **Engage Premier (Segment's native email/SMS) is over.** End of sale Jun 10, 2024; **end of life Dec 15, 2025**. Twilio points customers to SendGrid Marketing Campaigns for email-first needs. The Segment **SendGrid (Actions) destination** "Send Email with Dynamic Template" action went GA **May 15, 2025**.
11. **Verify email** uses your own SendGrid account.
    - Configure it as an Email Integration with a restricted API key, a dynamic template ID (`d-…`) and a verified From address.
    - Price: $0.05 per successful verification.
12. **Flex Email (GA Dec 7, 2023, Flex UI 2.5.0)** auto-provisions a SendGrid account linked to the Flex account. It is not HIPAA eligible.
13. **Observability reset in 2025–2026.**
    - Email Logs launched Nov 4, 2025 with 30-day retention and no extension.
    - Email Activity API rate limit moved to 6 req/min on Dec 9, 2025.
    - Email Insights went GA Nov 5, 2026.
    - Email Logs filters and text search arrived Nov 12, 2026.
14. **Deliverability hardening:**
    - TLS 1.0/1.1 dropped Jun 5, 2023.
    - Gmail/Yahoo bulk-sender rules took effect Feb 2024.
    - Gmail FBL header Mar 18, 2025.
    - Automated warmup stopped overflowing to shared IPs Jun 23, 2025.
    - Event Webhook must use HTTPS: new configs from Oct 14, 2025, existing ones by **Feb 11, 2026**.
    - Automatic SSL for link branding Aug 27, 2026, ahead of Gmail warnings on non-HTTPS links by end of Oct 2026.
15. **Legacy Marketing Campaigns** was upgraded in phases from **Mar 31, 2025**: a UI refresh, some API behavior changes and up to 30 min downtime per account. The docs I found contain no hard sunset date for Legacy MC. FLAG.

---

## 1. Plans and pricing

### 1.1 Email API plans (twilio.com/en-us/products/email-api/pricing)

| | Free Trial | Essentials | Pro | Premier |
|---|---|---|---|---|
| Price | $0/mo for 60 days | starting $19.95/mo | starting $89.95/mo | custom |
| Volume | 100 emails/day | 50,000–100,000/mo | 100,000–2,500,000/mo | custom / high volume |
| Dedicated IPs | – | – | 1 included (buy more) | 1 included (buy more) |
| Teammates | 1 | 1 | 1,000 | 1,000 |
| Event Webhooks | 1 | 2 | 5 | 5 |
| Email Address Validation | 0 | 0 | 2,500 free validations | 5,000 free validations |
| Dynamic templates | Editor | Editor | Editor + testing | Editor + testing |
| Email content testing | – | – | 60 credits/mo (more purchasable) | 60 credits/mo |
| Subuser management | – | – | yes | yes |
| SSO | – | – | yes | yes |
| Searchable Email Activity | 3 days | 3 days | 7 days | 7 days* |
| Additional Email Activity history (30 days) | – | purchasable | purchasable | purchasable* |
| Professional Services / Personalized Support (TAM) | – | purchasable | purchasable | purchasable |
| Expert Email Program Management | – | – | – | purchasable |

*Pricing page footnote: "Not available to Premier 100M and above."

Other details on the page:
- The volume slider has steps <3,000; 50K; 100K; 300K; 700K; 1.5M; 2.5M; 5M+. The page doesn't show a price per step.
- Pricing summary bullets:
  - "Free trial lets you send 100 emails/day for 60 days"
  - "Pro and premier plans include dedicated IPs, with option to purchase more"
  - Volume discounts apply as you scale.
- Feature rows the page lists without per-plan values: IP Access Management, 2FA, TLS, SOC 2 Type II, GDPR, Data Residency (EU), Event Webhook security (signed requests or OAuth 2.0), Deliverability Insights, SEQ, Email Logs, IP pooling, automated IP warmup, reverse DNS, link branding, universal links, Inbound Parse, bounce/block classification (7 classifications).
- Reliability claims:
  - CONFLICT: "99.999% uptime" (Email API pricing feature table) vs "99.95% uptime SLA" (SendGrid vs Mailchimp landing page).
  - FLAG: volume claims vary by page: "183B+ emails/month" (2024 figure), "190+ billion emails monthly", and "Sent 2.4T emails in 2025 and 75.1B during Cyber Week 2025" (compare page, last reviewed 6/15/26).

Historical price points (changelog, Jun 1 / Jul 1, 2022):
- Essentials 40K became **Essentials 50K** at $19.95/mo with $0.00133/email overage.
- Essentials 100K rose to **$34.95/mo** with $0.0009/email overage.
- FLAG: these are the only per-email Email API overage rates I found in Twilio sources. The current Email API pricing FAQ table didn't come through on my fetches. Verify the current rates.

Dedicated IP add-on price:
- A Twilio blog ("Shared and dedicated IPs") says the Pro 100K plan includes one dedicated IP and "just $30 per month for each additional dedicated IP".
- FLAG: the blog is undated in my capture and the price isn't on the current pricing page.
- Console self-serve: **one IP purchase per month**. More than that requires Support.
- Buying an IP requires Billing or Admin permissions.

Email validation:
- Validation API beta Aug 6, 2019; GA Oct 1, 2019. It was a Pro/Premier feature at launch.
- Today it is usage-based pay-as-you-go with automatic volume discounts. Pro includes 2,500 validations and Premier 5,000.
- A Warned account loses access to the validation endpoint.

### 1.2 Trial replaced the permanent free plan

From the support article "Overview of 60-Day Free Trial Plans for New SendGrid Accounts":
- **Beginning Mar 25, 2025**, every new account gets a 60-day timed trial, whether created in the Twilio Console or directly at SendGrid.
- Email API trial: up to 100 emails/day via the Web API or SMTP, with "most of the features related to the Essentials Email API plan". When the trial ends, API and SMTP sending stops unless you choose a plan under Settings > Account Details > Your Products.
- Marketing Campaigns trial: 100 emails/day and 100 stored contacts. When it ends, the Marketing features become inaccessible, except the Design Library.
- Email API and MC can be upgraded or downgraded independently.
- Accounts created through partners (for example Microsoft Azure) and older free accounts may differ.
- If you cancel a Free plan or downgrade a paid plan to free, the package moves to **"end of trial"** status.
- A new trial account may be inactive until compliance review finishes (see §2.1).

Retirement of the existing free plans (changelog):
- "Changes coming to SendGrid's Free Plan", dated **May 27, 2025**: Free Email API and Free MC retired "starting May 27, 2025" with 60 days of full access.
- "Changes coming to SendGrid's Free Plans", dated **May 28, 2025**: same text, "starting May 28, 2025".
- CONFLICT: May 27 vs May 28, 2025 for the same event. The grace period ended about **Jul 26–27, 2025**. That end date is calculated, not stated.
- After the grace period: sending paused for all free plans; MC templates, contacts and automation unavailable; **if more than 100 contacts were stored, all contacts were deleted with no restore**.

Earlier change:
- Changelog Jul 31, 2024: free MC accounts created after **Aug 6, 2024** were limited to 100 contacts. Older free accounts kept their limits.
- The earlier free MC tier allowed 2,000 contacts and 6,000 emails/mo (blog, Sep 5, 2019).

CONFLICT and stale copy, still live on twilio.com:
- Several product pages (signup forms, email automation, email testing) still say "Get started for free with **6,000 monthly emails**".
- The MC pricing FAQ still describes a free MC plan with "up to 2,000 contacts and send 6,000 free emails per month".
- The dynamic templates page says "free tier to send up to 100 emails per day" with no mention of the 60-day limit.
- All of these predate the trial model.

Twilio Email has its own trial: **30 days**, 100 free emails/day (Twilio Email pricing FAQ). Don't confuse it with the SendGrid 60-day trial.

### 1.3 Marketing Campaigns plans (twilio.com/en-us/products/marketing-campaigns/pricing)

| | Free Trial | Basic | Advanced | Custom |
|---|---|---|---|---|
| Price | $0 for 60 days | from $15/mo | from $60/mo | custom |
| Contacts | 100 | 5K–100K tiers | 10K–200K tiers | 500K+ |
| Emails | 100/day | 15K–300K/mo | 50K–1M/mo | 2.5M+ |
| Signup forms | 1 | 5 | 15 | 15 |
| Automation | yes during trial | **no** | yes | yes |
| Segmentation, A/B testing, design + code editors | yes | yes | yes | yes |
| Additional teammates | 1 | 1 | 1,000 | 1,000 |
| Email testing credits | 3 | 10 | 60 | 60 |
| Dedicated IPs | – | – | access included | access included |
| Support | ticket | ticket, chat, phone | guaranteed response times (ticket, chat, phone) | same |

Notes:
- The email automation product page says "upgrade to the **Advanced** plan, starting at $60 per month". The automation docs say Automation requires Advanced.
- SSO and subusers are listed for **MC Advanced** in the SSO and Subusers docs.
- The Additional Email Activity History add-on (30 days) is **not available on MC-only plans of any tier**. You need a paid Email API plan.

MC overage per extra email or contact (pricing FAQ, excluding taxes):

| Tier | Contacts | Emails | Overage |
|---|---|---|---|
| Basic 5K | 5,000 | 15,000 | $0.0040 |
| Basic 10K | 10,000 | 30,000 | $0.0030 |
| Basic 20K | 20,000 | 60,000 | $0.0030 |
| Basic 50K | 50,000 | 150,000 | $0.0028 |
| Basic 100K | 100,000 | 300,000 | $0.0023 |
| Advanced 10K | 10,000 | 50,000 | $0.0075 |
| Advanced 20K | 20,000 | 100,000 | $0.0060 |
| Advanced 50K | 50,000 | 250,000 | $0.0060 |
| Advanced 100K | 100,000 | 500,000 | $0.0050 |
| Advanced 200K | 200,000 | 1,000,000 | $0.0050 |

Email Testing credit add-ons per month:

| Credits | Price |
|---|---|
| 30 | $18 |
| 60 | $30 |
| 100 | $40 |
| 500 | $200 |
| 2,000 | $800 |

### 1.4 Overages and caps (applies to both products)

From the support article "Twilio SendGrid Overage Rates" (40779261694875):
- You pay "a small amount" for each email over the plan limit. It's billed on the **following month's** invoice.
- To keep contacts off next month's bill, delete them before midnight UTC.
- Upgrading doesn't cancel overages already incurred.
- Free Trial limits can't be exceeded.
- Accounts created through Heroku or Google Cloud **do not allow overages**.

Credit counting:
- 1 email to 1 recipient = 1 credit, even if it's deferred or lands in spam.
- MC sends and Email API sends are counted separately.
- A send to a suppressed address still consumes a credit (MC contacts doc).
- Deleting and re-adding contacts counts toward the monthly added-contacts limit.

Hard caps (support article "Maximum credits exceeded", 35466138799899):
- **From Jun 25, 2026**, Email API **Essentials and Pro** are capped at **10x** the plan allotment per month. Example: Essentials 50K allows up to 500,000 requests.
- Reseller accounts are capped at **2.5x**. Example: Pro 100K is capped at 250K.
- Azure Marketplace accounts pause at 250% of plan, credits reset on the signup anniversary, and usage carries over on a mid-cycle upgrade (support article 49807234526235).
- FLAG: the 10x cap appears only in a support article. I found no changelog entry for it.

### 1.5 Add-ons and services

- Dedicated IPs: see §1.1. Pro, Premier and MC Advanced include 1. You can add 1/month self-serve.
- 30-day Email Activity History add-on:
  - Needs an Email API plan. Purchase under Settings > Account Details > Your Products > "Extended Email Activity History".
  - Wait about 12 h after purchase before using the Email Activity API (`/v3/messages`); a 403 error means the add-on or the API key scope is missing.
  - Resellers (Azure, GCP, Heroku, KKE) can't buy it.
  - Premier "above 50M" and reseller accounts get only the **legacy feed**: the last 500 events or 7 days, with no export.
  - CONFLICT: the support article says Premier **above 50M**; the pricing footnote says Premier **100M and above**.
- Email Testing credits: §1.3.
- Expert Services / Professional Services (2019 launch press release, Apr 2, 2019):
  - Implementation: Email Bootcamp, Email Implementation, Implementation & Strategy.
  - One-time: Expert Analysis, Expert Consultation, Expert Optimization (90 days).
  - Ongoing: Expert Insights, Expert on Demand (up to 4 consults/yr), Expert Partnership, Enterprise Expert Partnership.
  - Today's pricing table lists "Access to Professional Services" and "Personalized Support (TAM)" as purchasable on Essentials and above. "Expert Email Program Management" is Premier only.
  - The compare page (reviewed 6/15/26) describes "one-time and ongoing services: onboarding, deliverability consulting, strategic management".
  - FLAG: no prices are published.

### 1.6 Twilio Email pricing (separate product)

- twilio.com/en-us/products/email-api/twilio-pricing, "Pricing current as of August 2026": **$0.0013 per email sent**.
- No monthly fee, no feature tiers, no overages. It's billed on the single Twilio invoice. Committed-use discounts are available through sales.
- Dedicated IPs for Twilio Email: GA Aug 6, 2026. Up to **5 dedicated IPs** since Nov 10, 2026. FLAG: no IP price is shown.

Sources (§1):
- https://www.twilio.com/en-us/products/email-api/pricing
- https://www.twilio.com/en-us/products/marketing-campaigns/pricing
- https://www.twilio.com/en-us/products/email-api/twilio-pricing
- https://support.sendgrid.com/hc/en-us/articles/35270136965403-Overview-of-60-Day-Free-Trial-Plans-for-New-SendGrid-Accounts
- https://www.twilio.com/en-us/changelog/sendgrid-free-plan
- https://www.twilio.com/en-us/changelog/changes-coming-to-sendgrid-s-free-plans
- https://www.twilio.com/en-us/changelog/new-free-marketing-campaigns-customers-will-have-100-contacts-pe
- https://support.sendgrid.com/hc/en-us/articles/40779261694875-Twilio-SendGrid-Overage-Rates
- https://support.sendgrid.com/hc/en-us/articles/35466138799899-Troubleshooting-Maximum-Credits-Exceeded-Errors-After-Upgrade
- https://support.sendgrid.com/hc/en-us/articles/49807234526235-Manage-Azure-Marketplace-SendGrid-Overages-and-Limits
- https://www.twilio.com/en-us/changelog/essentials-40k-and-100k-pricing-and-packaging-have-changed
- https://www.twilio.com/en-us/blog/insights/shared-and-dedicated-ips-which-should-you-choose
- https://support.sendgrid.com/hc/en-us/articles/52473980803995-Additional-Email-Activity-History-Missing-on-Marketing-Plans
- https://support.sendgrid.com/hc/en-us/articles/31240221874971-Error-403-Access-Forbidden-When-Accessing-the-Email-Activity-API
- https://support.sendgrid.com/hc/en-us/articles/1260802641289-Legacy-Email-Activity-Feed-Twilio-SendGrid-Reseller-Partners-Email-API-Premier-plans-above-50m
- https://www.twilio.com/en-us/press/releases/twilio-sendgrid-introduces-new-expert-service-offerings-developers-and-marketers
- https://www.twilio.com/en-us/sendgrid/email-api/compare
- https://www.twilio.com/en-us/lp/email-brand-signup-sendgrid-vs-mailchimp
- https://www.twilio.com/en-us/changelog/email-validation-api-generally-available

---

## 2. Account and security

### 2.1 Signup and account review (compliance vetting)

Signup path:
- Since **Mar 4, 2024**, new SendGrid signups go through a shared **Twilio signup page**. Users share one identity, managed in the Twilio Console.
- Since **Dec 12, 2023**, Twilio Console users can sign up for SendGrid and Segment with their Twilio login.

Before you can select a paid plan (support article 1260802642689, "Unable to Upgrade"):
1. Confirm the account email address.
2. Authenticate a sending domain.
3. Add a credit card.
4. Enable 2FA.

After that, the account enters **vetting for up to 24–72 hours**. The compliance team may email questions; answer them from the account email. Accounts that fail vetting are suspended.

The review-states article says:
- New accounts are "directly placed in a vetting process … until our team can vet the user's using purposes". A new account should expect a questionnaire email "up to a few hours" after signup.
- Long-inactive accounts can also be flagged for review.
- FLAG: the article's wording ("accounts are being banned until further evaluation") is awkward. Paraphrase it as "held".

Review states (support article 360041790293):

| State | Behavior | Can send? | Billing continues? |
|---|---|---|---|
| Warned | Most functions work, but the Email Address Validation endpoint is blocked. Subuser creation and plan downgrade are blocked. Suspension follows if you don't respond. | Yes | Yes |
| Suspended | New mail is queued **up to 72 hours**, then expires. Already-delivered mail keeps tracking and redirects. Auto-renewal and MC contact-storage billing continue. | No | Yes |
| Deactivated | Queued mail is deleted. Tracking and redirects on delivered mail are disabled. Dedicated IPs are unassigned. Auto-renewal stops, but current-month overages and MC storage are still charged. Deactivated subusers can still log in directly but not via "log in as". | No | No |
| Banned | Account closed (see the "Account Closure Notice" support article). | No | No |
| Billing Terminated | Caused by failed payment. MC contacts are removed. The contact log can't be retrieved after 30 days. Accounts terminated more than 6 months ago can't be reactivated, so you must create a new account. | No | No |

How to resolve:
- **Reply directly to the suspension or closure notice** from the Onboarding and Compliance Support team.
- The main Support team **cannot** reactivate warned, suspended, deactivated or banned accounts.
- Teammates see "You are not authorized to access this account" until the admin resolves the compliance status (support article 51690974182811).

Documented suspension reasons:
- Phishing, elevated spam or unusual activity. These trigger the **Account Status Change webhook**, launched Jul 29, 2024, which notifies you of suspensions or bans on the user or a subuser.
- A domain in your content listed on **SURBL** (support article 41053477783835).
- Exposed or compromised API keys and account takeover. Common causes cited: leaked keys, Laravel apps in debug mode, insecure credential sharing, outdated WordPress or cPanel integrations.
- Non-payment.
- Terms of Service or acceptable-use violations.
- Inactivity can trigger a review.

### 2.2 Two-factor authentication (mandatory)

- Twilio SendGrid "requires enabling two-factor authentication (2FA) for all users".
- 2FA is "a mandatory requirement for every Twilio SendGrid account". Teammates must enroll before first access.
- History:
  - A Twilio blog says SendGrid enforced 2FA for all accounts "as of Q4 of 2020". From then on, SMTP and API requests using basic auth (username and password) are rejected; you must use API keys.
  - Twilio Console began mandatory 2FA for paid accounts on **Oct 12, 2020** (blog, Dec 3, 2020).
- Methods: SMS code or authenticator app, with a **7-digit** token. Authy is used for non-unified teammate resets; a phone change takes 2–4 business days.
- Unified Login users manage 2FA in the Twilio Console, not in SendGrid.
- SSO teammates carry a `2fa_exempt` scope because the identity provider handles MFA.
- Basic auth today works **only with an API key as the password**, with username `apikey`, for SMTP and some services.

### 2.3 Single Sign-On (SAML 2.0)

- Public beta **May 19, 2021**: Okta, Duo and Azure. During the beta each SSO user could access only one account or subuser.
- GA **Mar 28, 2022**: just-in-time (JIT) provisioning, access to multiple subusers per SSO teammate, and Okta and Azure AD guides.
- Supported: SP-initiated SSO, IdP-initiated SSO, JIT provisioning.
- Plans: **Email API Pro, Premier and Marketing Campaigns Advanced only**.
- Setup:
  - SendGrid provides the Single Sign-On URL, which is also the Audience / SP Entity ID.
  - Your IdP provides the SAML Issuer ID, the login URL and an X.509 certificate.
- SSO Teammates API: `POST /v3/sso/teammates`.
  - Permissions are set with `is_admin`, a `persona` or explicit `scopes`.
  - Subuser access uses `has_restricted_subuser_access` and `subuser_access`.
  - The email address is the username and can't be changed.
- Login routing: from **Sep 25, 2023**, login sends SSO users to their IdP and password users to the password prompt.

### 2.4 Teammates

Limits:
- **Free/Trial and Essentials: 1 Teammate** (password type only, because there's no SSO).
- **Pro and Premier: up to 1,000.**
- MC: Basic 1, Advanced and Custom 1,000 (MC pricing).

Types:
- Password Teammates: Twilio login plus 2FA.
- SSO Teammates: require SSO configured. They can be restricted to specific subusers with per-subuser permissions.

Permission levels in the UI:
- **Admin** (all scopes; can manage teammates and see billing).
- **Read-only**.
- **Restricted** (no access by default). When inviting with Restricted Access you choose:
  - Developer Access
  - Marketer Access
  - Accountant Access
  - Custom Access
- In the scope editor these appear as No Access / Read Access / Full Access per feature.

Rules:
- Teammate-management scopes (`teammates.*`) aren't shown in the UI. You have to make someone an admin to give them these permissions.
- Only admins can impersonate subusers.
- Invites expire after **7 days**.
- Deleted teammates can't be restored, but their templates, campaigns, contacts and API keys remain.
- The "Request Access" flow lets admins Approve or Deny. Approval grants **full** access to that feature.
- Some scopes are auto-added: `2fa_required`, `2fa_exempt` (SSO), `sender_verification_eligible`, and so on.

Unified Login and multi-account:
- All new signups and teammate invites use Twilio Login.
- Users from before mid-2024 may need to link their SendGrid account to Twilio.
- Multi-account access (Jul 15, 2025) adds an account selection page.
- Account friendly name: added Jan 15, 2025. The default is "My SendGrid account".

### 2.5 IP Access Management (IPAM)

- Once you add the first allowed IP, the allow list restricts **UI, API and SMTP relay** to those IPs.
- Maximum **1,000** allowed IPs. CIDR and `x.x.x.*` wildcards are supported.
- Your current IP is **not** added automatically, so you can lock yourself out. Recovery needs "thorough proof of your identity". Avoid IPAM without static IPs.
- Disabling it deletes the allow list.
- The "Recent Access Attempts" list shows the method and timestamps.
- Geolocation in IPAM was removed **May 27, 2025** (temporarily) and restored **Sep 2, 2025** in the UI and the IPAM logs API.
- FLAG: plan availability isn't stated on the IPAM doc. The pricing table lists IPAM as a feature but its per-plan checkmarks didn't render.

### 2.6 API keys and rotation

Types:
- Full Access
- Custom (Restricted) Access
- Billing Access (billing needs a separate key)
- Email Address Validation Access

Rules:
- Maximum **100 API keys per account**.
- A key is shown **once** and can't be retrieved later. A key can't have more permissions than its creator.
- The "SG." prefix and 69-character format are referenced in the Verify docs. The API keys doc says "Twilio supports a key longer than 69 characters". FLAG: be careful with third-party fields that limit length.

Rotation:
- The SendGrid docs describe it as create new key, deploy it, delete the old one. No schedule is given.
- The Twilio blog "SMTP security" recommends rotating every **30–90 days**. FLAG: that's guidance, not policy.

Leaked keys:
- SendGrid monitors GitHub. On exposure it emails "Action Required - Twilio SendGrid API Credentials Found Exposed" and **may automatically delete the key**. Later calls with that key return 401.

Takeover response (support article 37988342265243):
1. Delete or rotate all keys.
2. Change all passwords (Unified Login reset at twilio.com/login).
3. Check Email Logs or Email Activity for unknown API keys and senders.

Audit logs (support article 43145805642651):
- Audit-event logs (account changes, key creation and deletion) "typically require higher-tier plans or enterprise".
- They aren't in Email Activity, Email Logs or the Event Webhook.
- FLAG: this is vague support text.

### 2.7 Other security and compliance items

- TLS 1.0 and 1.1 are not supported for mail send from **Jun 5, 2023**.
- Enforced TLS is available. SOC 2 Type II and GDPR are listed on the pricing page.
- Event Webhook security: signed requests (ECDSA) or OAuth 2.0. **HTTPS is required** for new Event Webhooks from Oct 14, 2025; existing HTTP webhooks had to move by **Feb 11, 2026**.
- DKIM key rotation incident (blog "misconfigured Kubernetes NodePorts"):
  - Exposed private DKIM keys were rotated automatically for "automated security" domains.
  - Manual-security domains had to rotate themselves using a new selector.
  - FLAG: I didn't capture the exact date. Look it up before citing.

Sources (§2):
- https://support.sendgrid.com/hc/en-us/articles/360041790293-Understanding-Twilio-SendGrid-Account-Review-and-Deactivation-States
- https://support.sendgrid.com/hc/en-us/articles/1260802642689-Unable-to-Upgrade-a-SendGrid-Account
- https://support.sendgrid.com/hc/en-us/articles/51690974182811-Twilio-Unified-users-unable-to-access-the-SendGrid-UI-from-the-Twilio-Console
- https://support.sendgrid.com/hc/en-us/articles/41053477783835-Why-was-my-SendGrid-Account-Suspended-Due-to-a-SURBL-Domain-Listing
- https://www.twilio.com/en-us/changelog/new-sendgrid-webhook--account-status-change
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/authentication
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/two-factor-authentication
- https://support.sendgrid.com/hc/en-us/articles/5162145104539-How-to-Reset-Two-Factor-Authentication-2FA-for-Non-Unified-Twilio-SendGrid-Teammate-Accounts
- https://www.twilio.com/en-us/blog/insights/smtp-security-and-authentication
- https://www.twilio.com/en-us/blog/mandatory-2fa-account-login
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/sso
- https://www.twilio.com/docs/sendgrid/api-reference/single-sign-on-teammates/create-sso-teammate
- https://www.twilio.com/en-us/changelog/saml-2-0-single-sign-on--sso-
- https://www.twilio.com/en-us/changelog/saml-single-sign-on--sso--for-twilio-sendgrid-is-generally-avail
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/teammates
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/teammate-permissions
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/ip-access-management
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/api-keys
- https://support.sendgrid.com/hc/en-us/articles/14641611190939-Exposed-API-Key-Deletion
- https://support.sendgrid.com/hc/en-us/articles/37988342265243-Proactive-Steps-for-Customers-Experiencing-Account-Takeover-on-SendGrid-Accounts
- https://support.sendgrid.com/hc/en-us/articles/43145805642651-How-to-Identify-and-Investigate-SendGrid-API-Key-Misuse-and-Unauthorized-Email-Activity
- https://www.twilio.com/en-us/blog/company/communications/details-on-misconfigured-kubernetes-nodeports

### 2.8 Subusers (account structure)

- Plans: Email API **Pro or Premier**, or **MC Advanced**. Paid only.
- **Up to 15 subusers**. More requires a Support ticket. The doc doesn't say Premier gets more. FLAG: big Premier and ISV customers usually have higher limits by contract.
- Only the parent can create subusers.
- Each subuser gets:
  - Its own credit limits (recurring or non-recurring).
  - IP assignment.
  - An active contact email. Twilio contacts the parent at the same time.
- Disabling is reversible. Deleting is permanent and immediate.
- The parent can impersonate a subuser.
- You can export a CSV of subuser reputation and requests.
- A dedicated IP "is included with Pro 100k plans and higher".
- Best practice: put marketing and transactional mail on separate subusers.
- EU subusers: see §6.
- Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/subusers

---

## 3. Marketing Campaigns (MC)

### 3.1 Contacts

Identifiers:
- Since **Apr 22, 2024**, up to **four unique identifiers** per contact: `email`, `phone_number_id`, `external_id`, `anonymous_id`.
- At least one is required and must be unique in the account.
- CONFLICT, partial: the Apr 2024 changelog says "an email address is no longer mandatory to store a contact". The current Manage Contacts doc says email is the default identifier and is **mandatory in the console**. Reconcile it as: email is optional via the API, required in the console.

Limits:
- A contact can be on at most **250 lists**. A contact over the limit fails individually during upload.
- The Contacts API accepts at most **10 `list_ids` per request**.
- CSV upload maximum: **1,000,000 contacts or 5 GB**, whichever is smaller.
- Exports are emailed. Download links expire **12 hours** after you start the export.
- Contacts are billed by stored count. Delete them before month-end at midnight UTC to avoid next month's charge.

Custom fields:
- Up to **500**.
- Types: Text (max 1,000 chars), Number, Date.
- Names: A–Z, 0–9 and underscore; must start with a letter or underscore.
- Deleting a field wipes its values, breaks Single Sends and Automations that use the tag, and breaks segments that use it.

Reserved fields (all text):
- `first_name`, `last_name`, `email`, `phone_number_id`, `external_id`, `anonymous_id`, `alternate_emails`
- `address_line_1`, `address_line_2`, `city`, `state_province_region`, `postal_code`, `country`, `phone_number`
- `whatsapp`, `line`, `facebook`, `unique_name`. These four are deprecated.

System-populated fields: `lists`, `created_at`, `updated_at`, `last_emailed`, `last_clicked`, `last_opened`.

### 3.2 Lists vs segments

- **Lists** are static. You add contacts by CSV, API, signup form or manually.
- **Segments** are dynamic. They build on All Contacts or on one list.
- Limit: **200 segments per user**.
- Conditions combine with AND or OR across custom fields, reserved fields, Email Activity, Single Send and Automation conditions.
- Engagement-based segments ("was sent", "clicked") take about **30 minutes** to start populating. Matching existing contacts usually appear within **15 minutes**.
- Each segment shows a count and a 50-contact sample. Use Export CSV for the full list.

Refresh:
- The automatic sample/count refresh runs every 1–24 hours.
- **Hourly** for segments used by active automations or as exclusions on scheduled Single Sends.
- Up to **24 h** for unused segments.
- Single Sends and CSV exports pull membership at send or export time (near real time).

Manual refresh (MC Basic and Advanced only):
- 1 per hour per segment.
- 2 per segment per day (resets at midnight in the user's time zone).
- 10 per day across all segments (resets at midnight UTC).

Segmentation API history:
- The Segmentation **v1 API was deprecated Dec 31, 2022**. After that, POST and PATCH were removed, GET and DELETE kept, and unmigrated v1 segments stopped updating.
- The doc says segments created before **Oct 2021** used v1 and allow only one engagement condition. Duplicate them to upgrade.
- FLAG: the two dates differ but don't conflict. Oct 2021 is when the UI moved to v2; Dec 2022 is when v1 was deprecated.

### 3.3 Single Sends

- One-off campaigns to lists and segments, with exclusion lists, scheduling, an unsubscribe group, categories and an IP pool.
- A/B testing: up to **6 variations** of subject or content. The winner is picked by open rate or click rate (since Sep 4, 2019).
- Send Test: up to **10 addresses** (since Sep 23, 2019).
- Engagement-based segments can be targeted (since Sep 10, 2019).
- The Single Sends API has needed only a name to create since May 6, 2020.
- FLAG: these feature-launch dates are pre-2023 background.

### 3.4 Automations

- Requires **MC Advanced** (plus the trial).
- Types: **Welcome** (a template with 3 placeholder emails) and **Custom**. Date-based automation isn't mentioned in current docs.
- Entry criteria: a list or segment. Don't leave the default "All Contacts". Only contacts added **after** activation enter.
- Exit criteria, three options:
  1. Received the whole series.
  2. No longer meets the entry criteria (checked before each send).
  3. A custom exit condition, applied "within 24 hours". Maximum **15 custom exit conditions** per parent or subuser.
- Delays are set in days or hours.
- Guidance: keep workflows to about **10 messages**. Longer ones risk timeouts and save failures. No hard maximum on active automations is stated.
- Live edits need "Save and Apply".
- Disabling stops entry. After re-enabling, contacts continue only if their interval hasn't elapsed.
- Category names are treated as non-PII. They're visible to Twilio staff and kept long-term.

### 3.5 Signup forms

- Plan counts: Trial 1, Basic 5, Advanced/Custom 15. The contacts doc says "up to 15 signup forms".
- A form feeds a chosen list, which can trigger a Welcome automation.
- Branding and styles tabs, plus consent checkboxes and privacy links for GDPR and CAN-SPAM.
- Embed code or hosted landing page. Product page claims A/B testing of forms.

### 3.6 Design Library, editors, templates

- Design and Code editors are on every MC plan.
- MC "email designs" (Design Library) share the editor with Email API **dynamic templates**. Dynamic templates use Handlebars and IDs like `d-<uuid>`.
- The Design Library remains reachable on a free or ended MC trial. Other Marketing tabs lock.
- Legacy (non-dynamic) transactional templates:
  - Dynamic templates launched Jul 24, 2018. Earlier templates moved to a "Legacy" tab.
  - FLAG: I found no EOL announcement for legacy templates in 2023–2026 sources. Don't claim one.

### 3.7 Unsubscribe groups in MC

- Created under Marketing > Unsubscribe Groups with a name and description, and an option to "Display this group on your unsubscribe preferences page".
- Every MC design has a default unsubscribe block with `{{{unsubscribe}}}` and `{{{unsubscribe_preferences}}}`. You can choose "Use Global Unsubscribe" or a custom link.
- In API sends:
  - `asm.group_id` is required for group unsubscribe links to work.
  - `asm.groups_to_display` lists the groups shown on the preferences page.
  - Turn subscription tracking **off** when using Single Sends or Automations.
- Suppression addresses are stored in lowercase.
- FLAG: the commonly cited limits (200 groups, 25 `groups_to_display`) were **not confirmed** in the pages I fetched. Check the API reference before printing them.

### 3.8 Marketing Campaigns API and Legacy MC

- MC API (v3 `/v3/marketing/...`): contacts, lists, segments (v2), custom fields, Single Sends, senders, designs, stats, and the integrations API (Segment).
- API keys need the "Marketing" scope.
- Legacy Marketing Campaigns (the pre-2019 "campaigns/recipients" model) was upgraded in phases from **Mar 31, 2025**:
  - Up to **30 minutes** of "System Unavailable" during the customer's upgrade week. Scheduled campaigns pause, then resume.
  - Afterwards the UI matches new MC, and some endpoint behaviors and fields change.
  - FLAG: no published hard EOL date for Legacy MC.
- The Segment SendGrid source still separates **Legacy MC objects** (lists, segments, recipients, campaigns) from **New MC objects** (mc_contacts, mc_lists, mc_single_sends).

### 3.9 Native integrations in MC

- **Jun 20, 2024**: MC Integrations GA, starting with **Segment**.
  - MC > Integrations > Explore Apps > Segment.
  - Paste the write key, choose the region (US or EU, matching the Segment workspace) and pick which email events to sync.
- The new "SendGrid Marketing Campaigns" event source is in the Segment catalog. It's available on Segment Free, Team and Business plans.

Sources (§3):
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/create-and-manage-contacts
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/custom-fields
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/segmenting-your-contacts
- https://www.twilio.com/docs/sendgrid/ui/sending-email/getting-started-with-automation
- https://www.twilio.com/docs/sendgrid/ui/sending-email/create-and-manage-unsubscribe-groups
- https://support.sendgrid.com/hc/en-us/articles/9521401569691-Activate-Global-Group-Unsubscribe-Links
- https://www.twilio.com/en-us/changelog/sendgrid-marketing-campaigns-contacts-feature-enhancement
- https://www.twilio.com/en-us/changelog/segmentation-v1-api-deprecation
- https://www.twilio.com/en-us/changelog/upcoming-improvements-to-your-twilio-sendgrid-legacy-marketing-c
- https://www.twilio.com/en-us/changelog/sendgrid-marketing-campaigns-integrations-and-segment-event-sour
- https://www.twilio.com/en-us/changelog/a-b-testing-for-single-sends
- https://www.twilio.com/en-us/changelog/send-test-for-single-sends-and-marketing-templates
- https://www.twilio.com/en-us/products/marketing-campaigns/signup-forms
- https://www.twilio.com/en-us/products/marketing-campaigns/email-automation
- https://www.twilio.com/en-us/blog/insights/how-to-use-sendgrids-dynamic-templates-for-your-transactional-emails

---

## 4. Twilio Email (comms.twilio.com)

What it is:
- "Email is now available as a native channel in the Twilio platform", using your **existing Twilio account structure, API keys, procurement and billing**.
- It's built on SendGrid infrastructure but is a **separate product** inside the **new Twilio Console**.

How Twilio positions it (pricing FAQ and May 2026 press release):
- Twilio Email is "designed for teams that are adding email to existing cross-channel workflows".
- "Twilio Email does not replace Twilio SendGrid, which remains as a leading email platform for high-volume transactional and marketing emails."
- The docs home lists SendGrid as a related product: "Full-featured email platform with templates, analytics, and SMTP relay".

Status:
- Private beta from **Jan 2026** (the press release says the new-platform capabilities were in private beta since January 2026).
- **GA May 5, 2026**, alongside GA of the new Twilio Console.
- GA scope: Mail Send API, automated domain authentication, suppression management, Email Logs, subaccount management.
- Twilio docs pages carry no beta label.

API facts:
- `POST https://comms.twilio.com/v1/Emails` with JSON. It returns **202** plus an `operationId` and an `operationLocation` you poll with GET.
- Authentication: HTTP Basic with **API Key SID and API Key Secret** (`-u $TWILIO_API_KEY:$TWILIO_API_SECRET`). The docs don't mention Account SID / Auth Token. Not SendGrid `SG.` keys.
- Limits:
  - Up to **10,000 recipients** per request.
  - **10 MB** total payload.
  - Up to 10 tags (key ≤128 chars, value ≤256).
  - Scheduling up to **7 days** ahead with `schedule.sendAt`.
  - Personalization uses **LiquidJS**, not Handlebars.
  - `from` can't be Unicode.
  - `text` is auto-generated if omitted.
- Operation statuses: SCHEDULED, PROCESSING, COMPLETED, CANCELED.
- Per-email statuses: SCHEDULED, QUEUED, SENT, DELIVERED, UNDELIVERED, OPENED, FAILED, CANCELED, INBOUND.
- Prerequisite: a Verified Sender (a domain identity in the Twilio Console matching the `from` domain).

Later additions:
- Aug 6, 2026: Dedicated IPs with an automatic **41-day warmup**, shared-pool overflow, custom pools, per-subaccount IPs and fallback.
- Oct 14, 2026: Twilio Cohorts private beta (pass a CohortID to the Email API).
- Nov 5, 2026: Email Insights.
- Nov 10, 2026: up to 5 dedicated IPs, fallback to the shared pool (limit 1M/month).
- Nov 12, 2026: Email Logs filters.

Pricing: $0.0013/email; 30-day trial at 100 emails/day (see §1.6).

Contrast with SendGrid:

| | SendGrid | Twilio Email |
|---|---|---|
| Base URL | api.sendgrid.com (or api.eu.sendgrid.com) | comms.twilio.com |
| Credentials | `SG.` key (Bearer) | Twilio API key SID + secret |
| Templating | Handlebars | Liquid |
| Batch | 1,000 personalizations per Mail Send | 10,000 recipients |
| Async model | Synchronous 202 | Async operations |
| Pricing | Plans | Per email |
| Features | MC, SMTP, Inbound Parse, Event Webhook etc. | Not documented for Twilio Email |

FLAG: the Twilio Email docs I fetched don't mention SMTP, Inbound Parse, Event Webhooks, EU region or rate limits. "Not documented" is not the same as "not supported".

Sources (§4):
- https://www.twilio.com/docs/email
- https://www.twilio.com/docs/email/api/overview
- https://www.twilio.com/docs/email/api/getting-started
- https://www.twilio.com/en-us/changelog/twilio-email-ga
- https://www.twilio.com/en-us/press/releases/twilio-s-next-generation-platform--an-infrastructure-layer-for-e
- https://www.twilio.com/en-us/products/email-api/twilio-pricing
- https://www.twilio.com/en-us/changelog/dedicated-ips
- https://www.twilio.com/en-us/changelog/multiple-ip-purchase-and-ip-overflow-logic
- https://www.twilio.com/en-us/changelog/twilio-cohorts-for-native-list-building-and-bulk-messaging

---

## 5. Integrations across Twilio

### 5.1 Verify email channel (uses your SendGrid account)

Prerequisites:
1. A SendGrid account.
2. A **Restricted** API key with these scopes:
   - Mail Send > Mail Send: **Full**
   - Mail Send > Scheduled Send: **No Access**
   - Template Engine: **Read**
3. Domain authentication, so mail doesn't show "via sendgrid.net".
4. A **Dynamic Template**. The ID looks like `d-<uuid>`; the docs describe it as "64 characters with one dash", which is FLAG: odd wording.

Template variables (the template must include at least one of the first three):
- `{{twilio_code}}`: only the 4–10 digit code.
- `{{twilio_message}}`: localized text plus the code. It follows the Locale parameter.
- `{{twilio_message_without_code}}`
- `{{twilio_service_name}}`: optional.

Setup:
- **Legacy Twilio Console** > Settings > **Email Integration** > Create new email integration.
- Fields:
  - Integration name.
  - From email, which must be verified in SendGrid.
  - From name.
  - SendGrid API key (69 chars, `SG.xxx.yyy`).
  - Template ID.
- One integration can serve many Verify Services. Each Service has only one integration (Service > Email tab).

Sending:
- `channel: "email"`.
- `channelConfiguration` can override `template_id`, `from`, `from_name`, and accepts custom `substitutions`.
- Checking a code works the same as for SMS.
- "Magic link" style: put `{{twilio_code}}` in a URL.

Pricing: **$0.05 per successful verification**. Email delivery runs on your own SendGrid plan. Verify pricing is "current as of August/October 2026".

FLAG: I found no option for Verify to use Twilio Email (comms) instead of SendGrid.

### 5.2 Flex email channel

- Email in Flex **GA Dec 7, 2023** (Flex UI **2.5.0**; release notes mark it GA Dec 5, 2023).
- Setup steps:
  1. Prepare the account.
  2. Enable email (Channels > Email > Enable email). This **auto-provisions a SendGrid account**.
  3. Authenticate domains in SendGrid.
  4. Create addresses.
  5. Warm up an IP.
  6. Set up outbound.
  7. Configure the Leave option.
- Rules:
  - One auto-provisioned SendGrid account per Flex account. Don't use it for other production mail.
  - Unlinking requires Support.
  - Deleting the Flex account deletes the SendGrid account.
- Pricing: Flex may include an email quota under Named User and Active User Hours pricing. Overage is charged per message. No prices are published on the page.
- **Not HIPAA eligible.**
- Later updates:
  - May 8, 2025: leave/pause existed for email tasks and was extended to all channels.
  - Jun 16, 2025 (Flex UI 2.13.0): email spell-check.
  - Sep 10, 2025 (2.14.0): RTL and alignment in email.
  - Jul 1, 2025: messaging transfers GA "on Flex Conversations channels **except email**".
- Inbound uses SendGrid Inbound Parse (MX to `mx.sendgrid.net`, priority 10).
  - Inbound Parse: 30 MB message limit. Retries on 5xx; mail is dropped after **3 days**. Redirects aren't followed. Only authenticated domains can be used.
  - FLAG: the Flex email page I fetched doesn't spell out its inbound mechanics. The Inbound Parse facts come from SendGrid docs.

### 5.3 Studio

- **No native email widget.**
  - Messaging widgets: Send Message, Send & Wait For Reply.
  - Tools: Run Function, HTTP Request, TwiML Redirect.
- Email from Studio means a **Run Function** (Twilio Functions with `@sendgrid/mail` and a `SENDGRID_API_KEY` env var) or an **HTTP Request** to `/v3/mail/send` or `comms.twilio.com/v1/Emails`.
- FLAG: this is inferred from the current widget library list (page modified Oct 5, 2026).

### 5.4 Segment

**Twilio Engage (Premier) email channel**:
- Engage Premier ran campaigns, Broadcasts and Journeys on SendGrid email and Twilio SMS.
- Broadcasts public beta Jun 12, 2023; GA Sep 26, 2023.
- Subscription Groups GA Aug 2, 2023.
- HTML Editor GA Jul 24, 2023.
- Engage Premier on EU infrastructure Jun 2, 2023.
- Engage settings > **Channels** tab shows the SendGrid and Twilio credentials used.
- **End of sale Jun 10, 2024. EOL Dec 15, 2025.** After EOL, multichannel campaign delivery (Email/SMS/Push/WhatsApp), marketing engagement analytics and subscription management are gone.
- Engage **Foundations** remains: Audiences, Connections, Journeys, ID Resolution, Predictions.
- Recommended paths: SendGrid MC for email-first needs, or ISV partners (Airship, Attentive, Bloomreach, Braze, Customer.io, Insider, Iterable, Klaviyo).
- FLAG: the old Engage SendGrid onboarding requirements (subuser, full-access API key, IP pool, Event Webhook into Engage) couldn't be fetched; the twilio.com/docs/segment/engage onboarding URLs 404. Treat them as historical and omit them from the booklet, or mark them "pre-Dec 2025".

**SendGrid (Actions) destination** (`actions-sendgrid`):
- Settings:
  - Regional Processing Endpoint, for EU sending.
  - API Key, ideally dedicated to Segment.
- Actions:
  - **Upsert Contact**
    - Optional batching through the Contacts PUT API, up to 30K records per request.
    - Identifiers: Email, Phone Number ID, External ID, Anonymous ID.
    - Profile fields plus custom fields, which must already exist in SendGrid.
    - Key scope: **Marketing: Full**.
  - **Send Email with Dynamic Template**
    - Requires From, To and a Dynamic Template.
    - Optional: validated domain, CC/BCC, headers, custom args, **IP Pool**, **Group ID** (ASM), categories, Send At.
    - Send At can't be more than **72 h ahead**.
    - Key scopes: **Category Management full, IP Management full, Template Engine full**. Use a **subuser** key with the domain authenticated on that same subuser.
- Maximum 5 mappings per instance.
- userId isn't auto-mapped; send it as a trait.
- Timeline: Send Email public beta Dec 17, 2024; **GA May 15, 2025**.

**SendGrid Marketing Campaigns (Actions) destination**:
- Contact Upsert. The key needs Custom Access with full "Marketing" scopes.

**SendGrid Lists (Actions) destination** (`actions-sendgrid-audiences`):
- For **Engage Audiences only**; it can't take Connections sources.
- Syncs an Audience to a SendGrid List. It auto-creates the list (named, or using the audience key) and creates missing contacts.
- Key: Full Access.

**SendGrid source** (Object Cloud source, warehouse-only):
- API key with read access to Email Activity and Marketing Activity, plus an **Event Webhook URL** generated by Segment.
- Syncs every **3 h**.
- Events are append-only: activity, open, click, bounce, delivered, processed, dropped, deferred, unsubscribe, spam_report.
- Objects: New MC (`mc_contacts` holds only the 50 latest, `mc_lists`, `mc_single_sends`) and Legacy MC (`lists`, `segments`, `recipients`, `campaigns`).
- No backfill.
- FLAG: the page says "SendGrid has a single Event URL", but SendGrid has supported **multiple Event Webhooks since May 3, 2023** (up to 5 on Pro/Premier). CONFLICT, stale Segment doc.

**SendGrid Marketing Campaigns source** (event source, GA Jun 20, 2024):
- Configured from inside SendGrid MC > Integrations with the Segment write key.
- The region must match the workspace.
- Available on Segment Free, Team and Business.

**Event Webhook into Segment**:
- The documented native routes are the two sources above.
- DIY pattern (Segment recipes): point the SendGrid Event Webhook at a Segment **Source Function** URL to map events such as "Notification Engaged".
- With multiple webhooks (2 on Essentials, 5 on Pro/Premier) you can feed both Segment and your own pipeline.

Sources (§5):
- https://www.twilio.com/docs/verify/email
- https://www.twilio.com/en-us/verify/pricing
- https://www.twilio.com/docs/flex/admin-guide/setup/email
- https://www.twilio.com/docs/flex/admin-guide/setup/email/enable-email-in-flex
- https://www.twilio.com/en-us/changelog/email-in-flex-now-ga
- https://www.twilio.com/docs/flex/release-notes/flex-ui-release-notes-for-v2xx
- https://www.twilio.com/en-us/changelog/messaging-transfers-ga
- https://www.twilio.com/docs/sendgrid/for-developers/parsing-email/inbound-email
- https://www.twilio.com/docs/studio/widget-library
- https://www.twilio.com/docs/studio/widget-library/run-function
- https://www.twilio.com/docs/segment/connections/destinations/catalog/actions-sendgrid
- https://www.twilio.com/docs/segment/connections/destinations/catalog/actions-sendgrid-audiences
- https://www.twilio.com/docs/segment/connections/sources/catalog/cloud-apps/sendgrid
- https://www.twilio.com/docs/sendgrid/ui/integrations/segment
- https://www.twilio.com/en-us/changelog/2025/sendgrid-destination-general-availability
- https://www.twilio.com/en-us/changelog/2024/sendgrid-destination-supports-send-email-public-beta
- https://www.twilio.com/en-us/changelog/2024/sendgrid-marketing-campaigns-source-general-availability
- https://www.twilio.com/en-us/changelog/twilio-engage-premier-eos
- https://www.twilio.com/en-us/changelog/twilio-engage-premier-end-of-life--eol--
- https://www.twilio.com/en-us/changelog/2025/twilio-engage-premier-end-of-life-eol
- https://www.twilio.com/en-us/changelog/2023/broadcasts-general-availability
- https://www.twilio.com/en-us/changelog/2023/subscription-groups-general-availability
- https://segment.com/docs/engage/settings/ (retired domain; cited only as last-seen content, modified 30 Jan 2024)

---

## 6. Regional: Global vs EU

There are two regions, **Global** and **EU**. The region is a property of a **subuser** and is **locked at creation**. There is no migration in place: you recreate subusers. There's a migration guide covering domains, unsubscribes and IPs.

Requirements for EU data residency:
- An Email API **Pro or above** paid account (subusers need a paid plan).
- An **EU subuser**, created with `"region": "eu", "include_region": true` on `POST /v3/subusers`, or by choosing "EU User" in the console.
- An **EU dedicated IP**. EU subusers can't use global or shared IPs, and you can add 1 IP per month self-serve.
- A domain authenticated with **"Make domain EU-pinned"**. The same domain must be authenticated separately per region.
- Sending through **`https://api.eu.sendgrid.com`** with a key created by the EU subuser that has at least `mail.send`.
- What fails:
  - Sending through the parent or a global subuser goes to the global endpoint and is **not** resident, even with an EU IP.
  - A misconfigured send returns "User is not authorized to send mail based on their regional attribute."

What stays in the EU:
- Recipient PII, email content and event data (opens, clicks, bounces, unsubscribes).
- Email Logs from EU subaccounts stay in EU stores.

Exceptions where data may leave the EU:
- Support requests.
- The Point Delete Service.
- The Whitelist mail setting.
- Engineering troubleshooting.

EU subusers **cannot** use:
- Marketing (MC isn't supported in the EU environment)
- Email Activity
- Email Address Validation
- Geostats

Pricing: core residency is included in standard plans. EU IPs cost extra.

Other regions: only the EU is offered; others are "evaluating".

The Segment SendGrid (Actions) destination has a **Regional Processing Endpoint** setting. The Segment MC integration has a region selector (US/EU) that must match the Segment workspace.

Timeline:

| Date | Event | Detail |
|---|---|---|
| **Apr 23, 2024** | Regional Email Sending EU (beta) | Partial residency: events with personal data still stored globally. Pro and higher. `api.eu.sendgrid.com`. |
| **Sep 13, 2024** | "Configurable Sending in the EU is now in GA!" | Send outbound email from EU-located servers. |
| **Jul 15, 2025** | **Data Residency for Email (EU) GA** | Event data and recipient emails stored in the EU. |

FLAG: the Sep 13, 2024 changelog entry has generic tags ("Product | Update"). The booklet should frame these as three stages: regional sending, then configurable sending, then full data residency.

The Mail Send API note says EU Regional sending is for "**Pro plan or above**" and requires an EU IP and an EU subuser.

Related Twilio (non-email) EU residency, for context: SMS EU private beta Nov 13, 2025; public beta May 3, 2026; GA Jun 9, 2026 (IE1). Short codes Oct 5, 2026. RCS private beta Nov 19, 2026. FLAG: I found no EU region mentioned for Twilio Email (comms).

Sources (§6):
- https://www.twilio.com/docs/sendgrid/data-residency
- https://www.twilio.com/docs/sendgrid/data-residency/faq
- https://www.twilio.com/docs/sendgrid/data-residency/migrate-subusers
- https://www.twilio.com/docs/sendgrid/api-reference/subusers-api/how-to-create-a-eu-regional-subuser-with-the-twilio-sendgrid-api
- https://www.twilio.com/docs/sendgrid/api-reference/mail-send/mail-send
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/dedicated-ip-addresses
- https://www.twilio.com/en-us/blog/send-emails-in-eu
- https://www.twilio.com/en-us/changelog/introducing-regional-email-sending-eu-for-twilio-sendgrid
- https://www.twilio.com/en-us/changelog/Configurable-Sending-in-the-EU
- https://www.twilio.com/en-us/changelog/data-residency
- https://www.twilio.com/docs/sendgrid/api-reference/email-logs

---

## 7. Observability and deliverability tooling (dated)

- **Email Activity**:
  - Searchable history: 3 days on Trial and Essentials, 7 days on Pro and Premier, 30 days with the add-on.
  - Rate limit changed **Dec 9, 2025** from 30 requests per 5 minutes to **6 requests/minute**. Same average, no bursts; excess requests get 429.
- **Email Logs**:
  - Announced in a blog Nov 4, 2025. Event-level data via `POST /v3/logs` and GET by message ID.
  - **30-day retention for all email customers, with no extension.** No pagination; use `limit`.
  - It's on the pricing table as a feature.
  - Filters: recipient, date (3 days, 7 days, custom up to 30), account/subuser, subject, status (Processed, Deferred, Delivered, Dropped, Bounced, Blocked), response, from, message ID, outbound IP.
  - **Nov 12, 2026**: filters by sender, sending IP, event and **API key**, plus any-order text search. Available in both the Twilio Console and the SendGrid Console.
- **Email Insights**: **GA Nov 5, 2026**.
  - Three dashboards: Overview, Delivery Errors, Audience Health.
  - Filter by domain, IP pool, template, category. Drill into Email Logs.
  - No cost, in both consoles.
  - About 2 months of history at launch, starting **Aug 20, 2026**.
  - Stats pages and APIs are unchanged.
- **SEQ (SendGrid Engagement Quality Score)**:
  - API GA **Aug 21, 2023**.
  - Five dimensions: Bounce Classification, Bounce Rate, Engagement Recency, Open Rate, Spam Rate.
  - The compare page says SEQ is "available to all customers by default".
  - FLAG: I couldn't fetch the eligibility thresholds; the SEQ doc URL 404'd. The score range is usually given as 1–5. Verify before printing.
- **Deliverability Insights** dashboard: listed on the pricing page. FLAG: I didn't capture a launch date.
- **Automated IP warmup**:
  - Hourly-limit schedule over **41 days**, from 20/hour on day 0 to 19.6M/hour on day 41 (resource-center table).
  - Requires another warm IP for overflow.
  - From **Jun 23, 2025**, overflow no longer goes to shared IP pools. With no other IP, mail retries and expires after 72 h.
  - FLAG: the schedule table jumps from 810 (day 11) to 1,000 (day 12) to 1,587 (day 13), which looks like a typo.
- **Gmail/Yahoo 2024 bulk-sender requirements** (blog Oct 3, 2023; FAQ):
  - Enforcement from **Feb 2024** for domains sending more than 5,000/day to Gmail or Yahoo, measured per primary domain. Once classified, there's no way to leave the category.
  - Bulk-only requirements: a DMARC record (p=none is acceptable) and one-click unsubscribe (RFC 8058) for marketing.
  - All senders: SPF/DKIM, aligned From, low spam rates, and so on.
  - Feb–Mar 2024: noncompliant mail deferred. From April 2024: an increasing share rejected.
- Other changes:
  - Gmail Feedback Loop header: **Mar 18, 2025** (replaced x-feedback-id usage).
  - Invalid addresses (bad top-level domain) reclassified from Bounce to **Drop "Invalid Address"**: effective **Mar 12, 2025** (changelog Mar 13, 2025).
  - UTF-8 email addresses supported: **Mar 10, 2025**.
  - Deferred event payload gained `from` and `domain` fields: **Dec 16, 2024**.
  - v2 Mail Send: 1,000 recipients per request (Jun 2, 2025). FLAG: no v2 API sunset was announced in the sources found.
  - Link branding auto-SSL: **Aug 27, 2026**. The `auto_ssl` parameter can only be set at creation. Gmail warns on non-HTTPS links "by the end of October 2026".
  - "Send to Coworker" removed from domain authentication: **Aug 3, 2026**.

Sources (§7):
- https://www.twilio.com/en-us/changelog/rate-limit-change-for-the-twilio-sendgrid-email-activity-api
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-logs
- https://www.twilio.com/en-us/blog/products/launches/email-logs-generally-available
- https://www.twilio.com/en-us/changelog/email-logs-new-filters-and-text-search
- https://www.twilio.com/en-us/changelog/email-insights-is-now-generally-available
- https://www.twilio.com/en-us/changelog/SEQ
- https://www.twilio.com/en-us/changelog/changes-to-automated-ip-warmup
- https://www.twilio.com/en-us/resource-center/email-guide-ip-warm-up
- https://www.twilio.com/en-us/blog/insights/new-sending-requirements-for-gmail-yahoo
- https://www.twilio.com/en-us/blog/insights/gmail-yahoo-updates-faq
- https://www.twilio.com/en-us/changelog/gmail-feedback-loop-headers-enabled-for-sendgrid
- https://www.twilio.com/en-us/changelog/invalid-addresses-to-drops
- https://www.twilio.com/en-us/changelog/support-for-utf-8-email-addresses
- https://www.twilio.com/en-us/changelog/sendgrid-webhook-new-fields-deferred-event-payload
- https://www.twilio.com/en-us/changelog/updates-to-sendgrid-v2-api-mail-send-endpoint
- https://www.twilio.com/en-us/changelog/ssl-for-branded-links
- https://www.twilio.com/en-us/changelog/update-to-sendgrid-domain-authentication--send-to-coworker-actio

---

## 8. Timeline 2023–2026 (exact dates)

All dates are Twilio changelog post dates unless marked "effective". Source slugs are under https://www.twilio.com/en-us/changelog/.

### 2023

| Date | Change | Source slug |
|---|---|---|
| May 3, 2023 | Multiple Event Webhooks GA, with all webhook settings in one place under Mail Settings. Duplicate posts dated May 15 and May 17, 2023. CONFLICT: three posts for one launch. | `event-webhookstestin`, `event-webhooks-Test`, `event-webhooks-Test2` |
| Jun 2, 2023 | Engage Premier on EU infrastructure (Segment) | `2023/twilio-engage-premier-on-eu-infrastructure` |
| Jun 5, 2023 (effective; post Jun 7) | TLS 1.0/1.1 deprecated for mail send; connections fail | `TLS_Deprecation` |
| Jun 12, 2023 | Engage Broadcasts public beta (SendGrid email + Twilio SMS) | `2023/broadcasts-public-beta` |
| Jul 24, 2023 | Engage HTML Editor GA | `2023/html-editor-general-availability` |
| Aug 2, 2023 | Engage Subscription Groups GA | `2023/subscription-groups-general-availability` |
| Aug 21, 2023 | SEQ API GA | `SEQ` |
| Sep 21, 2023 (migration from Sep 27) | Azure Marketplace accounts moved from legacy to modern plans; prices may change | `azure-marketplace-plan-migration0` |
| Sep 25, 2023 | New SendGrid login experience (SSO users routed to their IdP) | `new-sendgrid-login-experience` |
| Sep 26, 2023 | Engage Broadcasts GA | `2023/broadcasts-general-availability` |
| Oct 3, 2023 | Gmail and Yahoo announce bulk-sender requirements (blog) | n/a (blog) |
| Dec 7, 2023 | Email in Flex GA (Flex UI 2.5.0) | `email-in-flex-now-ga` |
| Dec 11, 2023 | AWS Marketplace legacy listing to be removed Feb 27, 2024. New AWS plans have no MC. | `aws-marketplace-customer-migration` |
| Dec 12, 2023 | Twilio users can sign up for SendGrid and Segment with their Twilio login | `twilio-users-can-now-sign-up-for-sendgrid-and-segment-using-thei` |

### 2024

| Date | Change | Source slug |
|---|---|---|
| Feb 1, 2024 onward | Gmail/Yahoo enforcement. Feb–Mar: deferrals. From April: rejections ramp up. | n/a (FAQ blog) |
| Feb 27, 2024 | AWS Marketplace legacy SendGrid plans discontinued and accounts deactivated | `aws-marketplace-customer-migration` |
| Mar 4, 2024 | New SendGrid and Segment signups routed to a shared Twilio signup page | `twilio-signups-for-sendgrid-and-segment` |
| Apr 22, 2024 | MC contacts support 4 unique identifiers; email no longer mandatory | `sendgrid-marketing-campaigns-contacts-feature-enhancement` |
| Apr 23, 2024 | Regional Email Sending EU (beta), Pro and higher | `introducing-regional-email-sending-eu-for-twilio-sendgrid` |
| May 9, 2024 | Teammate invitations go through the Twilio signup page | `sendgrid-teammate-invitations-through-twilio` |
| Jun 10, 2024 | Engage Premier end of sale | `twilio-engage-premier-eos` |
| Jun 20, 2024 | MC Integrations GA (Segment first); SendGrid MC Segment source GA | `sendgrid-marketing-campaigns-integrations-and-segment-event-sour`, `2024/sendgrid-marketing-campaigns-source-general-availability` |
| Jul 18, 2024 | Unified Login for existing SendGrid users (emails must match; one SendGrid account per Twilio user at the time) | `single-login-existing-sendgrid-users` |
| Jul 29, 2024 | Account Status Change webhook (suspension and ban notices) | `new-sendgrid-webhook--account-status-change` |
| Aug 6, 2024 (effective; post Jul 31) | New free MC accounts limited to 100 contacts | `new-free-marketing-campaigns-customers-will-have-100-contacts-pe` |
| Sep 13, 2024 | Configurable Sending in the EU GA | `Configurable-Sending-in-the-EU` |
| Dec 16, 2024 (effective; post Dec 5) | Deferred events gain `from` and `domain` fields | `sendgrid-webhook-new-fields-deferred-event-payload` |
| Dec 17, 2024 | Segment SendGrid destination "Send Email" public beta | `2024/sendgrid-destination-supports-send-email-public-beta` |

### 2025

| Date | Change | Source slug |
|---|---|---|
| Jan 15, 2025 | Account friendly name for SendGrid accounts | `account-name` |
| Mar 10, 2025 | UTF-8 email addresses supported | `support-for-utf-8-email-addresses` |
| Mar 10, 2025 (upgrades from Mar 31) | Legacy MC phased upgrade (up to 30 min downtime, API changes) | `upcoming-improvements-to-your-twilio-sendgrid-legacy-marketing-c` |
| Mar 12, 2025 (effective; post Mar 13) | Invalid addresses reclassified Bounce to Drop | `invalid-addresses-to-drops` |
| Mar 18, 2025 | Gmail Feedback Loop headers enabled | `gmail-feedback-loop-headers-enabled-for-sendgrid` |
| Mar 25, 2025 | New accounts get a 60-day free trial instead of a free plan (support article, not the changelog) | support 35270136965403 |
| May 15, 2025 | Segment SendGrid destination GA ("Send Email with Dynamic Template") | `2025/sendgrid-destination-general-availability` |
| May 16, 2025 (effective Jun 23) | Automated IP warmup no longer overflows to shared IPs | `changes-to-automated-ip-warmup` |
| May 19, 2025 | FLAG: "Programmable Chat in Flex EOL Jun 1, 2026" is tagged SendGrid Email API / MC in the changelog. It's a mis-tag, not an email change. | `programmable-chat-in-flex-reaching-end-of-life-on-june-1--2026` |
| May 26 / Jun 4, 2025 | Engage Premier EOL announced for Dec 15, 2025 (two posts) | `twilio-engage-premier-end-of-life--eol--`, `2025/twilio-engage-premier-end-of-life-eol` |
| May 27, 2025 | IPAM geolocation temporarily removed | `temporary-changes-to-sendgrid-ip-access-management--ipam--featur` |
| May 27 / May 28, 2025 | Free Email API and Free MC plans retired; 60-day grace. CONFLICT on the date. | `sendgrid-free-plan`, `changes-coming-to-sendgrid-s-free-plans` |
| Jun 2, 2025 | v2 Mail Send: 1,000 recipients per request | `updates-to-sendgrid-v2-api-mail-send-endpoint` |
| Jun 23, 2025 | Warmup overflow change takes effect | `changes-to-automated-ip-warmup` |
| Jul 15, 2025 | Data Residency for Email (EU) GA | `data-residency` |
| Jul 15, 2025 | Multi-account access for Twilio Login users | `multi-account-access` |
| ~Jul 26–27, 2025 (calculated) | Free-plan grace ends; sending paused; contacts above 100 deleted | derived |
| Sep 2, 2025 | IPAM geolocation restored | `update-to-sendgrid-s-ip-access-management--ipam--feature` |
| Oct 14, 2025 | HTTPS required for new Event Webhooks; existing ones by Feb 11, 2026 | `enforcement-of-https-for-new-event-webhook-configurations` |
| Nov 4, 2025 | Email Logs launched (blog) | blog `email-logs-generally-available` |
| Dec 9, 2025 | Email Activity API rate limit set to 6 req/min | `rate-limit-change-for-the-twilio-sendgrid-email-activity-api` |
| Dec 15, 2025 | Engage Premier EOL (native Engage email via SendGrid ends) | `twilio-engage-premier-end-of-life--eol--` |

### 2026

| Date | Change | Source slug |
|---|---|---|
| Jan 2026 | Next-gen platform private beta, including Twilio Email (press release) | press release |
| Feb 11, 2026 | Deadline to move HTTP Event Webhooks to HTTPS | `enforcement-of-https-for-new-event-webhook-configurations` |
| May 5, 2026 | **Twilio Email GA** (comms.twilio.com); new Twilio Console GA | `twilio-email-ga`, press release |
| Jun 25, 2026 | Email API Essentials and Pro monthly cap of 10x plan (support article) | support 35466138799899 |
| Aug 3, 2026 | "Send to Coworker" removed from domain authentication | `update-to-sendgrid-domain-authentication--send-to-coworker-actio` |
| Aug 6, 2026 | Dedicated IPs for Twilio Email (41-day auto-warmup) | `dedicated-ips` |
| Aug 20, 2026 | Email Insights data history starts | `email-insights-is-now-generally-available` |
| Aug 27, 2026 | Link branding automatic SSL (`auto_ssl`) | `ssl-for-branded-links` |
| Oct 14, 2026 | Twilio Cohorts private beta (works with the Twilio Email API) | `twilio-cohorts-for-native-list-building-and-bulk-messaging` |
| Oct 16, 2026 | Unified Login for SendGrid marketplace customers (Azure, GCP, Heroku, AWS) | `unified-login-for-sendgrid-marketplace-customers` |
| End of Oct 2026 | Gmail warnings on non-HTTPS links (per the SendGrid changelog) | `ssl-for-branded-links` |
| Nov 5, 2026 | Email Insights GA (Twilio Console and SendGrid Console) | `email-insights-is-now-generally-available` |
| Nov 10, 2026 | Twilio Email: up to 5 dedicated IPs, overflow and fallback logic | `multiple-ip-purchase-and-ip-overflow-logic` |
| Nov 12, 2026 | Email Logs: filters (sender, IP, event, API key) and text search | `email-logs-new-filters-and-text-search` |

Items requested but **not found** in Twilio sources for 2023–2026. Don't assert them:
- A v3/v2 API sunset date.
- A legacy template EOL.
- A hard Legacy MC shutdown date.
- A dated launch of the "new SendGrid UI".
- A Deliverability Insights launch date.
- A changelog entry for the Jun 25, 2026 10x cap.
- An explicit "2FA mandatory" date. The best available is Q4 2020, from a blog.

---

## 9. Conflicts and flags (consolidated)

1. CONFLICT: Free plan retirement date, **May 27, 2025** (`sendgrid-free-plan`) vs **May 28, 2025** (`changes-coming-to-sendgrid-s-free-plans`).
2. CONFLICT: Stale free-tier copy (6,000 emails/mo; 2,000 contacts; "free tier 100/day") still appears on MC and dynamic-template product pages and the MC pricing FAQ. The current model is a 60-day trial at 100/day and 100 contacts.
3. CONFLICT: Legacy Email Activity applies to Premier "above **50M**" (support) vs "Premier **100M** and above" (pricing footnote).
4. CONFLICT: Uptime "99.999%" (pricing feature table) vs "99.95% uptime SLA" (landing page).
5. CONFLICT: Volume claims vary: 183B+/mo (2024), 190B+/mo, 2.4T in 2025.
6. CONFLICT: MC contacts. "Email no longer mandatory" (Apr 2024 changelog) vs "email mandatory in console" (current doc).
7. CONFLICT: The Segment SendGrid source says SendGrid has "a single Event URL", but multiple Event Webhooks exist since May 3, 2023.
8. CONFLICT: The multiple-webhooks launch has three changelog posts (May 3, 15 and 17, 2023).
9. CONFLICT: Twilio Email trial is 30 days vs the SendGrid trial's 60 days. They're different products; don't conflate them.
10. FLAG: The 10x Essentials/Pro cap (Jun 25, 2026) is documented only in a support article.
11. FLAG: The $30/mo additional dedicated IP price comes from an older blog and isn't on the current pricing page.
12. FLAG: Current Email API per-email overage rates weren't retrievable. The 2022 figures are $0.00133 (Essentials 50K) and $0.0009 (Essentials 100K).
13. FLAG: Subuser limit is 15 for all eligible plans per the docs, with more via a ticket.
14. FLAG: The Verify template ID description ("64 characters with one dash") is odd. The ID format is `d-` plus a hex UUID.
15. FLAG: Engage Premier SendGrid setup requirements are historical (EOL Dec 15, 2025) and the docs 404 now.
16. FLAG: Unsubscribe-group numeric limits (200 groups / 25 displayed) are unconfirmed.
17. FLAG: SEQ eligibility and score range are unconfirmed (doc 404).
18. FLAG: The warmup schedule table's day 12 value looks like a typo.
19. FLAG: The changelog mis-tags the Programmable Chat in Flex EOL (May 19, 2025) as SendGrid/MC.
20. FLAG: Every price is a "starting at" list price as of Aug–Oct 2026. Re-check before publishing.
21. FLAG: IPAM plan availability isn't stated in its doc.
22. FLAG: The Twilio Email docs don't cover SMTP, webhooks, inbound or EU region. Absence of documentation isn't proof a feature is missing.

---

## 10. Source URL list

Pricing and plans
- https://www.twilio.com/en-us/products/email-api/pricing
- https://www.twilio.com/en-us/products/marketing-campaigns/pricing
- https://www.twilio.com/en-us/products/email-api/twilio-pricing
- https://www.twilio.com/en-us/products/email-api/email-address-validation-api
- https://www.twilio.com/en-us/products/email-api/dynamic-email-templates
- https://www.twilio.com/en-us/products/marketing-campaigns/signup-forms
- https://www.twilio.com/en-us/products/marketing-campaigns/email-automation
- https://www.twilio.com/en-us/sendgrid/email-api/compare
- https://www.twilio.com/en-us/lp/email-brand-signup-sendgrid-vs-mailchimp
- https://www.twilio.com/en-us/lp/sendgrid-vs-amazon-ses
- https://www.twilio.com/en-us/verify/pricing
- https://support.sendgrid.com/hc/en-us/articles/35270136965403-Overview-of-60-Day-Free-Trial-Plans-for-New-SendGrid-Accounts
- https://support.sendgrid.com/hc/en-us/articles/40779261694875-Twilio-SendGrid-Overage-Rates
- https://support.sendgrid.com/hc/en-us/articles/35466138799899-Troubleshooting-Maximum-Credits-Exceeded-Errors-After-Upgrade
- https://support.sendgrid.com/hc/en-us/articles/49807234526235-Manage-Azure-Marketplace-SendGrid-Overages-and-Limits
- https://support.sendgrid.com/hc/en-us/articles/52473980803995-Additional-Email-Activity-History-Missing-on-Marketing-Plans
- https://support.sendgrid.com/hc/en-us/articles/31240221874971-Error-403-Access-Forbidden-When-Accessing-the-Email-Activity-API
- https://support.sendgrid.com/hc/en-us/articles/1260802641289-Legacy-Email-Activity-Feed-Twilio-SendGrid-Reseller-Partners-Email-API-Premier-plans-above-50m
- https://www.twilio.com/en-us/blog/insights/shared-and-dedicated-ips-which-should-you-choose
- https://www.twilio.com/en-us/press/releases/twilio-sendgrid-introduces-new-expert-service-offerings-developers-and-marketers

Account and security
- https://support.sendgrid.com/hc/en-us/articles/360041790293-Understanding-Twilio-SendGrid-Account-Review-and-Deactivation-States
- https://support.sendgrid.com/hc/en-us/articles/1260802642689-Unable-to-Upgrade-a-SendGrid-Account
- https://support.sendgrid.com/hc/en-us/articles/51690974182811-Twilio-Unified-users-unable-to-access-the-SendGrid-UI-from-the-Twilio-Console
- https://support.sendgrid.com/hc/en-us/articles/41053477783835-Why-was-my-SendGrid-Account-Suspended-Due-to-a-SURBL-Domain-Listing
- https://support.sendgrid.com/hc/en-us/articles/5162145104539-How-to-Reset-Two-Factor-Authentication-2FA-for-Non-Unified-Twilio-SendGrid-Teammate-Accounts
- https://support.sendgrid.com/hc/en-us/articles/14641611190939-Exposed-API-Key-Deletion
- https://support.sendgrid.com/hc/en-us/articles/37988342265243-Proactive-Steps-for-Customers-Experiencing-Account-Takeover-on-SendGrid-Accounts
- https://support.sendgrid.com/hc/en-us/articles/43145805642651-How-to-Identify-and-Investigate-SendGrid-API-Key-Misuse-and-Unauthorized-Email-Activity
- https://support.sendgrid.com/hc/en-us/articles/49184719727003-How-to-Suspend-or-Deactivate-Subuser-Accounts
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/authentication
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/two-factor-authentication
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/sso
- https://www.twilio.com/docs/sendgrid/api-reference/single-sign-on-teammates
- https://www.twilio.com/docs/sendgrid/api-reference/single-sign-on-teammates/create-sso-teammate
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/teammates
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/teammate-permissions
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/ip-access-management
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/api-keys
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/subusers
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/dedicated-ip-addresses
- https://www.twilio.com/en-us/blog/insights/smtp-security-and-authentication
- https://www.twilio.com/en-us/blog/mandatory-2fa-account-login
- https://www.twilio.com/en-us/blog/company/communications/details-on-misconfigured-kubernetes-nodeports

Marketing Campaigns
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/create-and-manage-contacts
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/custom-fields
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/segmenting-your-contacts
- https://www.twilio.com/docs/sendgrid/ui/sending-email/getting-started-with-automation
- https://www.twilio.com/docs/sendgrid/ui/sending-email/create-and-manage-unsubscribe-groups
- https://support.sendgrid.com/hc/en-us/articles/9521401569691-Activate-Global-Group-Unsubscribe-Links
- https://support.sendgrid.com/hc/en-us/articles/5968729017499-How-to-Remove-a-Single-Contact-from-an-Unsubscribe-Suppressions-List
- https://www.twilio.com/docs/sendgrid/ui/integrations/segment
- https://www.twilio.com/en-us/blog/insights/how-to-build-your-first-email-automation-with-marketing-campaigns-free-plan
- https://www.twilio.com/en-us/blog/insights/how-to-use-sendgrids-dynamic-templates-for-your-transactional-emails

Twilio Email
- https://www.twilio.com/docs/email
- https://www.twilio.com/docs/email/api/overview
- https://www.twilio.com/docs/email/api/getting-started
- https://www.twilio.com/en-us/press/releases/twilio-s-next-generation-platform--an-infrastructure-layer-for-e

Integrations
- https://www.twilio.com/docs/verify/email
- https://www.twilio.com/docs/flex/admin-guide/setup/email
- https://www.twilio.com/docs/flex/admin-guide/setup/email/enable-email-in-flex
- https://www.twilio.com/docs/flex/release-notes/flex-ui-release-notes-for-v2xx
- https://www.twilio.com/docs/sendgrid/for-developers/parsing-email/inbound-email
- https://www.twilio.com/docs/sendgrid/for-developers/parsing-email/setting-up-the-inbound-parse-webhook
- https://www.twilio.com/docs/studio/widget-library
- https://www.twilio.com/docs/studio/widget-library/run-function
- https://www.twilio.com/docs/segment/connections/destinations/catalog/actions-sendgrid
- https://www.twilio.com/docs/segment/connections/destinations/catalog/actions-sendgrid-audiences
- https://www.twilio.com/docs/segment/connections/sources/catalog/cloud-apps/sendgrid
- https://segment.com/docs/engage/settings/ (retired domain, historical)
- https://segment.com/recipes/customer-engagement-preferred-communication-channels/ (retired domain, historical)

Regional / EU
- https://www.twilio.com/docs/sendgrid/data-residency
- https://www.twilio.com/docs/sendgrid/data-residency/faq
- https://www.twilio.com/docs/sendgrid/data-residency/migrate-subusers
- https://www.twilio.com/docs/sendgrid/api-reference/subusers-api/how-to-create-a-eu-regional-subuser-with-the-twilio-sendgrid-api
- https://www.twilio.com/docs/sendgrid/api-reference/mail-send
- https://www.twilio.com/docs/sendgrid/api-reference/mail-send/mail-send
- https://www.twilio.com/en-us/blog/send-emails-in-eu

Observability and deliverability
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-logs
- https://www.twilio.com/docs/sendgrid/api-reference/email-logs
- https://www.twilio.com/en-us/blog/products/launches/email-logs-generally-available
- https://www.twilio.com/en-us/resource-center/email-guide-ip-warm-up
- https://www.twilio.com/en-us/blog/insights/new-sending-requirements-for-gmail-yahoo
- https://www.twilio.com/en-us/blog/insights/gmail-yahoo-updates-faq

Changelog entries (prefix https://www.twilio.com/en-us/changelog/)
- sendgrid-free-plan
- changes-coming-to-sendgrid-s-free-plans
- new-free-marketing-campaigns-customers-will-have-100-contacts-pe
- essentials-40k-and-100k-pricing-and-packaging-changes
- essentials-40k-and-100k-pricing-and-packaging-have-changed
- email-validation-api
- email-validation-api-generally-available
- saml-2-0-single-sign-on--sso-
- saml-single-sign-on--sso--for-twilio-sendgrid-is-generally-avail
- event-webhookstestin
- event-webhooks-Test
- event-webhooks-Test2
- TLS_Deprecation
- SEQ
- azure-marketplace-plan-migration0
- new-sendgrid-login-experience
- aws-marketplace-customer-migration
- twilio-users-can-now-sign-up-for-sendgrid-and-segment-using-thei
- twilio-signups-for-sendgrid-and-segment
- sendgrid-marketing-campaigns-contacts-feature-enhancement
- introducing-regional-email-sending-eu-for-twilio-sendgrid
- sendgrid-teammate-invitations-through-twilio
- twilio-engage-premier-eos
- sendgrid-marketing-campaigns-integrations-and-segment-event-sour
- 2024/sendgrid-marketing-campaigns-source-general-availability
- single-login-existing-sendgrid-users
- new-sendgrid-webhook--account-status-change
- Configurable-Sending-in-the-EU
- sendgrid-webhook-new-fields-deferred-event-payload
- 2024/sendgrid-destination-supports-send-email-public-beta
- account-name
- support-for-utf-8-email-addresses
- upcoming-improvements-to-your-twilio-sendgrid-legacy-marketing-c
- invalid-addresses-to-drops
- gmail-feedback-loop-headers-enabled-for-sendgrid
- 2025/sendgrid-destination-general-availability
- changes-to-automated-ip-warmup
- programmable-chat-in-flex-reaching-end-of-life-on-june-1--2026
- twilio-engage-premier-end-of-life--eol--
- 2025/twilio-engage-premier-end-of-life-eol
- temporary-changes-to-sendgrid-ip-access-management--ipam--featur
- updates-to-sendgrid-v2-api-mail-send-endpoint
- data-residency
- multi-account-access
- update-to-sendgrid-s-ip-access-management--ipam--feature
- enforcement-of-https-for-new-event-webhook-configurations
- rate-limit-change-for-the-twilio-sendgrid-email-activity-api
- segmentation-v1-api-deprecation
- a-b-testing-for-single-sends
- send-test-for-single-sends-and-marketing-templates
- single-sends-api-update
- email-in-flex-now-ga
- messaging-transfers-ga
- flex-conversations-enhancements-may-2025
- 2023/broadcasts-public-beta
- 2023/broadcasts-general-availability
- 2023/subscription-groups-general-availability
- 2023/html-editor-general-availability
- 2023/twilio-engage-premier-on-eu-infrastructure
- twilio-email-ga
- update-to-sendgrid-domain-authentication--send-to-coworker-actio
- dedicated-ips
- ssl-for-branded-links
- twilio-cohorts-for-native-list-building-and-bulk-messaging
- unified-login-for-sendgrid-marketplace-customers
- email-insights-is-now-generally-available
- multiple-ip-purchase-and-ip-overflow-logic
- email-logs-new-filters-and-text-search
- data-residency-for-sms--eu--is-now-generally-available--ga-
