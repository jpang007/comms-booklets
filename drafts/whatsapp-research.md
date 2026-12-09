# WhatsApp research notes (2026-12-09)

Raw findings from four research passes over Twilio docs, recovered from the 12/9 session. Source material for books/whatsapp.md.


---

# Report: Programmable Messaging core

# WhatsApp in Twilio Programmable Messaging: study notes
As of 2026-12-09. Sources are twilio.com/docs, help.twilio.com and twilio.com/en-us pricing. The URL list is at the end.

**How to read this:** "FLAG" marks something dated, deprecated or in conflict between docs.

---

## 1. What it is: Platform, Sandbox and senders
Sources: https://www.twilio.com/docs/whatsapp/api (modified 2026-12-01), https://www.twilio.com/docs/whatsapp, https://www.twilio.com/docs/whatsapp/key-concepts, https://www.twilio.com/docs/whatsapp/sandbox

**The product**
- Meta has three WhatsApp products: the Consumer app, the WhatsApp Business app (for small businesses), and the WhatsApp Business Platform (formerly the "WhatsApp Business API").
- Twilio resells only the **Business Platform**, acting as a Meta Solution Partner (BSP).
- WhatsApp on Twilio works with the Programmable Messaging API, Conversations, Flex, Studio and Verify.
- A **WhatsApp sender** is a phone number attached to a WhatsApp Business Account (WABA).
- A **WABA** is required to register senders. All senders and templates live in the WABA.

**Meta Business Portfolio** (formerly Business Manager; the IDs did not change)
- It is required before you can have a WABA.
- Meta runs Business Verification against the portfolio.

**WhatsApp Account Model Evolution (WAME)**
- The "Messaging Account" replaces the WABA and keeps the same ID.
- A new "WhatsApp Account (WAAC)" is tied to one number.
- One number can now be shared across Messaging Accounts at different BSPs.
- Twilio recommends sharing only for outbound-only use or temporary migrations. For two-way traffic, register a new number, because routing can fail.

**Sandbox**
- Uses a shared number, +1 415 523 8886. Users join by sending `join <code>`.
- Can only be activated in the **legacy Console**. It is not available in the new Twilio Console, where trial accounts use "Try out WhatsApp" instead.
- Limitations:
  - You can only message users who have joined. Others fail with **63015**.
  - The session expires **3 days** after joining, and users must rejoin.
  - Throughput is 1 message every 3 seconds.
  - Only 3 pre-approved templates (appointment reminder, order notification, verification code). No custom templates.
  - The sender shows the Twilio logo.
  - No load testing.
  - May be restricted to some countries, for example Brazil and Indonesia.
- Sending `join` opens a 24-hour window.
- Trial accounts get 100 free WhatsApp messages. After that, Sandbox messages are billed at standard rates.
- **FLAG:** the docs say "Sandbox session expires three days after joining". Older help content calls this a "72-hour" window. They are consistent.

**Production senders**
- Direct customers register through **Self Sign-up** in the Console.
- ISVs register through the **Tech Provider Program** using Embedded Signup and the Senders API.

---

## 2. Onboarding a sender
Sources: https://www.twilio.com/docs/whatsapp/self-sign-up (modified 2026-11-05), https://www.twilio.com/docs/whatsapp/api, https://help.twilio.com/articles/360024008153, https://www.twilio.com/docs/whatsapp/tutorial/whatsapp-business-account, https://help.twilio.com/articles/13755712105499, https://www.twilio.com/docs/whatsapp/migrate-numbers-and-senders, https://www.twilio.com/docs/whatsapp/api/senders, https://www.twilio.com/docs/whatsapp/best-practices-and-faqs

**Prerequisites**
- An upgraded (paid) Twilio account.
- Admin access to a Meta Business Portfolio. You can create one during Self Sign-up.

**Self Sign-up flow**
- Console path: Communications > Numbers & Senders > WhatsApp tab (legacy: Messaging > Senders > WhatsApp Senders) > Create new sender.
- Pick a number, then "Continue with Facebook" (Meta Embedded Signup popup).
- In the popup: select or create the portfolio, create a **new** WABA, and create the business profile (display name, category, optional description and website).
- Verify a non-Twilio number by SMS or voice OTP.
- Gotchas:
  - Keep both windows open, use the same browser, and don't share the popup URL.
  - For Twilio voice numbers, route the OTP through the voicemail Twimlet to email.

**WABA rules**
- Twilio maps **1 Twilio account or subaccount to exactly 1 WABA**, and you cannot use multiple WABAs in one account.
- Do not select a WABA created outside Twilio. If you already have one with another provider, create a new one for Twilio.
- Additional senders must reuse the same portfolio and WABA, otherwise you get an error such as **63101**.

**Phone numbers**
- Twilio or non-Twilio numbers both work. A non-Twilio number must be able to receive SMS or voice for the OTP.
- The number must not already be registered on WhatsApp. Check via wa.me, contacts, or error **63110**.
- It cannot be an IVR-only or outbound-only number.
- Meta limits registration requests to **10 per number per rolling 72 hours** (Meta error 133016, Twilio error 20249).

**Number and WABA caps** (from /docs/whatsapp/api)

| Portfolio state | Limit |
|---|---|
| Unverified portfolio | Max **2** numbers |
| Verified portfolio | **20** numbers; 50 by support ticket; more on appeal |
| Verified portfolio | 20 WABAs |
| Official Business Account | Up to 1,000 WABAs |
| Onboarded before January 2023 | Exempt |

- **FLAG conflict:** /docs/whatsapp/key-concepts says "WhatsApp sets no limit on how many WABAs a business can own", which contradicts the 20/1,000 WABA caps on /docs/whatsapp/api.

**Business verification**
- It is free and is not the same as the "Meta Verified" subscription.
- It is required to move to production, raise messaging limits, add more than 2 senders, and request an OBA.
- It can take "several weeks".

**Display name**
- Meta reviews the name after registration.
- If rejected, the number is **capped at 250 business-initiated messages per 24h** and may be disconnected.
- To change a name, the current name must be Approved or Rejected (not Pending). Allow at least 30 minutes for review.
- Senders API: `POST /v2/Channels/Senders/{XE…}` with `profile.name` returns HTTP 202 and a `display_name_status` of updating, no_change, pending_review or error.
- Meta allows only a limited number of name changes per 30 days.

**Messaging limits** (help article 360024008153)
- **Change on Oct 7, 2025:** limits moved from per-number to **per business portfolio**, shared by all senders. Existing portfolios inherited their highest number's limit.
- What the limit counts: unique users reached outside a customer service window in a rolling 24 hours.
- Current tiers: **250 → 2,000 → 10,000 → 100,000 → Unlimited**.
- To leave 250, complete a scaling path, either:
  - verify the business, or
  - send 2,000 delivered messages outside the window to unique users in 30 days using high-quality templates.
- Automatic scaling: at least 50% of the current limit used in the last 7 days plus high quality moves you up one tier **within 6 hours** (previously 24 hours).
- Exceeding the limit gives **63018**.
- Twilio cannot change quality or limits.
- **FLAG (dated):** the Japanese help article https://help.twilio.com/articles/26677543560603 and older material still describe the per-number **250/1K/10K/100K/Unlimited** "business-initiated conversations" model with 24-hour upgrades. The **1K tier is obsolete**; it is now 2K.
- **FLAG:** the WhatsApp Business Calling doc still uses "2,000 business-initiated conversations" wording.

**Quality rating**
- Based on the last 7 days of user signals, weighted by recency: blocks, reports, mutes, archives and block reasons.
- Low quality prevents tier upgrades and can cause downgrades.
- Viewable in WhatsApp Manager > Account tools > Messaging limits, or via the Senders API `messaging_limit` field (which reflects the portfolio limit).

**Throughput (separate from messaging limits)**
- **80 MPS** per sender by default, text and media sharing one queue.
- Text-only can go to **400 MPS** on request. Media is capped at 80.
- Queued messages expire after **10 hours**.

**Official Business Account (OBA, green check)**
- Evaluated per sender or brand, at Meta's sole discretion.
- Criteria: notable brand, business verified, 2FA enabled. It needs press or independent coverage.
- Facebook or Instagram verification does not help.
- Benefits: green checkmark, business name shown instead of the number, and clickable links ("known sender").
- Self Sign-up customers apply themselves in WhatsApp Manager: Phone numbers > Official business account > Submit request.
- **FLAG:** the Senders API path for OBA is not documented here.

**Inactivity lock**
- Meta locks senders with no traffic in about **30 days**, giving **63051**.
- Fix: re-register via Self Sign-up or the API. Prevent it by sending at least one message every 30 days.

**Migration**
- From the consumer or Business app: delete that WhatsApp account first.
- From another BSP or direct Cloud API:
  - Requirements: verified portfolio, approved source WABA, payment method on file.
  - Turn off 2FA, then re-register in a **new** Twilio WABA under the same portfolio.
- What carries over: display name, tier, quality, OBA status and templates.
- Templates are duplicated and re-reviewed, so some may become REJECTED. Template quality shows UNKNOWN for 24 hours.

---

## 3. ISVs: Tech Provider program, Embedded Signup and subaccounts
Sources: https://www.twilio.com/docs/whatsapp/isv/tech-provider-program, https://www.twilio.com/docs/whatsapp/isv/tech-provider-program/integration-guide (modified 2026-10-09), https://www.twilio.com/docs/whatsapp/isv/register-senders, https://www.twilio.com/docs/whatsapp/register-senders-using-api

**Prerequisites**
- Your own Twilio WhatsApp sender, registered via Self Sign-up.
- A verified portfolio with 2FA.

**Part 1: become a Tech Provider**
- Create a **new** Meta app: use case "Other", type "Business". Don't put "WhatsApp" in the name or icon.
- Add the WhatsApp product and accept the Tech Provider terms as an "Independent Tech Provider".
- Request advanced access for `whatsapp_business_messaging` and `whatsapp_business_management`. Each needs a screen recording with no audio.
- App Review, then Access Verification (about 5 business days).

**Part 2: Partner Solution**
- Open a Twilio ticket with the app set to Live and include the App ID.
- Twilio sends a Partner Solution request within 1–2 business days. Accept it and save the **Partner Solution ID** (`solutionID`).
- Parts 1 and 2 typically take **3–4 weeks**.
- **FLAG:** WABAs created through Self Sign-up can't have the Partner Solution added yet ("future release").

**Part 3: Embedded Signup (ESU) v4**
- **FLAG:** Configuration IDs created before v4 must be recreated.
- Login variation: "WhatsApp Embedded Signup". Products: Cloud API plus Marketing Messages API.
- Load the FB SDK v21.0 and call `FB.login` with `config_id` and `extras.setup.solutionID`.
- Capture `waba_id` and `phone_number_id` on the FINISH event.
- Choose or assign the number **before** ESU starts, because ESU returns only `phone_number_id`.
- **FLAG deprecation:** ESU v4 removed `only_waba_sharing`, so Twilio SMS numbers now need an OTP during ESU.
- Capture the OTP via the number's SmsUrl, not the WhatsApp sender webhook.

**Subaccounts and Senders API**
- Create **one subaccount per customer**, with exactly one WABA per subaccount.
- Register with `POST https://messaging.twilio.com/v2/Channels/Senders`, using the subaccount credentials:
  - `sender_id=whatsapp:+E164`
  - `configuration.waba_id`, needed for the first sender only. The mapping persists until all senders are deleted.
  - webhooks (status callbacks are POST only)
  - `profile.name`
- Registration is asynchronous: it returns `XE…` with status `OFFLINE`. Poll until it is `ONLINE`.
- The Senders API also has `account_type` (ISV or ISVSubAccount) for ISV account-type migration.
- **FLAG (stale):** /docs/whatsapp/api still says ISVs "request to have WhatsApp numbers registered by Twilio's Operations team". The Tech Provider docs make this self-service via the Senders API.

---

## 4. Sending
Sources: https://www.twilio.com/docs/whatsapp/api, https://www.twilio.com/docs/whatsapp/key-concepts, https://www.twilio.com/docs/whatsapp/tutorial/send-whatsapp-notification-messages-templates, https://www.twilio.com/docs/content/content-types-overview (modified 2026-12-08), https://www.twilio.com/docs/whatsapp/direct-send, https://www.twilio.com/docs/content/flows, https://www.twilio.com/docs/content/whatsapp-flows, https://www.twilio.com/docs/whatsapp/guidance-whatsapp-media-messages, https://www.twilio.com/docs/messaging/guides/accepted-mime-types, https://www.twilio.com/docs/api/errors/11751, https://help.twilio.com/articles/360017773294, https://help.twilio.com/articles/360039737753, https://help.twilio.com/articles/13550552351771, https://www.twilio.com/docs/whatsapp/api/typing-indicators-resource

**Addressing**
- Use the standard Messages API with `From=whatsapp:+E164` and `To=whatsapp:+E164`.
- If the two sides don't match, you get **21910**.
- You can also send `To=whatsapp:CC.<BSUID>` (see §5).

**Customer service window**
- Opens on an inbound user message and lasts **24 hours from the latest inbound**.
- Inside the window you can send free-form text and media.
- Outside it, only an approved template sent via **`ContentSid` + `ContentVariables`** works, for example `{"1":"Joe","2":"O12235234"}`. Remove `Body` and `MediaUrl` when sending a template.
- **FLAG deprecation:** since **April 1, 2025**, sending a template by matching text in `Body` outside the window fails with **63016**.
- Legacy WhatsApp Templates reached end of life on April 1, 2025. Accounts created after July 17, 2024 never had them. Error **63052** warns that a legacy template was used.

**When templates and approval are needed**

| Window state | Message | Template? | Approval? |
|---|---|---|---|
| In window | Text, including formatting | No | No |
| In window | Media | No | No |
| In window | Buttons, lists | Yes (Content template) | No, except **coupon codes and carousels**, which always need approval |
| Out of window | Anything | Yes | Yes |

**Template categories**
- **Authentication:** OTPs. Meta fixes the body text, and a Copy Code button is required.
- **Utility:** about a specific, agreed transaction or account.
- **Marketing:** everything else. Mixed utility and marketing content counts as Marketing.
- Meta may **recategorize** templates at its discretion. Templates not triggered by a user request "likely" end up as Marketing.

**Template approval**
- Statuses: Unsubmitted, Received, Pending, Approved, Rejected, Paused, Disabled.
- Template status and category changes are delivered via Event Streams `com.twilio.messaging.template.approval.updated`, with type `status_update` or `category_update`.
- Rules:
  - Names are lowercase alphanumeric plus underscore.
  - A submitted template can't be edited.
  - A deleted template name can't be reused for 30 days.
  - **6,000 translations** per account. The old 250/1,500 limits no longer apply.
  - Placeholders must be sequential, not adjacent, and not at the start or end of the body.
  - No more than 2 consecutive newlines and no more than 4 consecutive spaces.
  - Media headers require a sample.
  - No wa.me links in buttons.
- **FLAG conflict on review time:**
  - The content-types page says Pending "can take up to 24 hours".
  - The help article (360039737753) says "up to 48 hours".
  - The templates tutorial says "most within minutes".
- **FLAG conflict on Messaging Services:** the templates tutorial table says a Messaging Service is "Required" for Content templates, but the docs' own examples send `ContentSid` with a plain `From` WhatsApp sender.

**Direct Send (public beta, page modified 2026-12-04)**
- Utility templates only. Meta reviews them after sending instead of pre-approving.
- Submit the approval request with `direct_send=true` and optionally `send_ttl_seconds` (30–43,200).
- Supported features: text, media, up to 2 URL call-to-action buttons and up to 10 quick-reply buttons. No emojis.
- Compatible content types: twilio/text, quick-reply, call-to-action, card, whatsapp/card.
- Eligibility is decided by Meta.
- Errors to monitor: **63041** (paused), 63056 (not available), 63121 (name conflict).
- Priced the same as Utility.

**Content types and WhatsApp support**

| Content type | In window | Out of window |
|---|---|---|
| twilio/text | Allowed | Needs approval |
| twilio/media | Allowed | Needs approval |
| twilio/location | Allowed | **Not supported** |
| twilio/quick-reply | Allowed | Needs approval |
| twilio/call-to-action | Approval may be needed, depending on buttons | Needs approval |
| twilio/list-picker | Allowed | **Not supported** |
| twilio/card | Approval may be needed, depending on buttons | Needs approval |
| twilio/carousel | Needs approval | Needs approval |
| twilio/catalog | Allowed | Needs approval |
| twilio/pay | Allowed | Needs approval |
| twilio/flows | Needs approval | Needs approval |
| whatsapp/card | Approval may be needed, depending on buttons | Needs approval |
| whatsapp/authentication | Needs approval | Needs approval |

Content type notes:
- Using list-picker or location out of window gives **63016**.
- Button title limit is 25 characters on WhatsApp. Payload `id` is 128 characters (256 for unapproved in-session templates).
- No variables are allowed in QUICK_REPLY buttons on business-initiated templates.
- Location, pay and flows can only be created through the API.
- Call-to-action also supports `REQUEST_CONTACT_INFO` (ask a BSUID-only user for their phone number), plus `VOICE_CALL` and `VOICE_CALL_REQUEST` for calling.
- **Flows:**
  - `twilio/flows` is built in Twilio, up to 10 screens.
  - `whatsapp/flows` is built in Meta, using a flow_id and supporting endpoints.
  - Both need an approved UTILITY or MARKETING template.
  - Neither is HIPAA or PCI eligible.

**Media**
- Supported formats:
  - Images: JPG/JPEG/PNG. WEBP is for stickers only.
  - Audio: OGG (opus only, outbound), AMR, 3GP, AAC, MPEG. Audio is in-session only per the content-types page.
  - Documents: PDF, DOC, DOCX, PPTX, XLSX.
  - Video: MP4 (H.264 + AAC).
  - Contacts: vCard.
- One media item per message.
- No filename or caption for documents.
- The `Content-Type` header at `MediaUrl` must match the file.
- **FLAG conflict on size limits:**
  - /docs/whatsapp/guidance-whatsapp-media-messages and /docs/messaging/guides/accepted-mime-types say **20 MB total, images 5 MB**.
  - /docs/whatsapp/api, error 11751 and the Conversations limits page say **16 MB**.

**Text limits** (help article 360017773294)
- Non-template messages max 1,024 characters. Templates up to 550 characters and 10 emojis.
- The Twilio API max is 1,600 characters.
- **FLAG:** this may be dated. Meta's current session-message limit is higher, so verify before quoting.

**Other sending details**
- Web links in free-form messages render previews.
- Fallback URL support sends `ErrorCode` and `ErrorUrl`.
- TwiML replies are fully supported.
- **Typing indicators (Public Beta):**
  - Call `POST https://messaging.twilio.com/v3/Indicators/Typing.json` with `channel=whatsapp` and the inbound `messageId` (SM or MM SID).
  - This also **marks the inbound message as read**.
  - The indicator lasts 25 seconds or until the reply arrives.
  - Not HIPAA or PCI eligible.

---

## 5. Receiving
Sources: https://www.twilio.com/docs/messaging/guides/webhook-request, https://www.twilio.com/docs/whatsapp/key-concepts, https://www.twilio.com/docs/whatsapp/sandbox, https://help.twilio.com/articles/57698950899227

**Inbound webhook**
- Same format as SMS, with `whatsapp:` addresses.

**WhatsApp-specific parameters**
- `ProfileName`
- `WaId`, usually the phone number without a plus sign.
- `Forwarded`, `FrequentlyForwarded`
- `ButtonText` and `ButtonPayload` for quick replies and calling permission.
- `MessageType`, for example `interactive`.
- Media arrives in `MediaUrl0` and `MediaContentType0`.

**Click-to-WhatsApp ads**
- `ReferralBody`, `ReferralHeadline`, `ReferralSourceId`, `ReferralSourceType`, `ReferralSourceUrl`
- `ReferralMediaId`, `ReferralMediaContentType`, `ReferralMediaUrl`, `ReferralNumMedia`
- `ReferralCtwaClid`, for Meta Conversions API.

**Replies** to a message sent in the previous 7 days
- `OriginalRepliedMessageSender`, `OriginalRepliedMessageSid`

**Statuses**
- Outbound status callbacks: queued, failed, sent, delivered, **read**. Read is WhatsApp-specific.
- In Conversations, `delivered` means the WhatsApp app accepted the message; otherwise it stays `sent`.

**BSUIDs and usernames** (key-concepts, modified 2026-12-01)
- Users can hide their number behind a username. Meta then gives a **Business-Scoped User ID** per portfolio and user pair.
  - Up to 128 alphanumeric characters.
  - Regenerated if the user changes their number.
  - Format `whatsapp:CC.<id>`.
- Twilio exposes it as `ExternalUserId`, plus `ParentExternalUserId`. In Event Streams the fields are `externalUserId` and `parentExternalUserId`; you must upgrade to the latest Event Streams schema version to get them.
- Field behavior:
  - If a phone number is present, `From`/`To` carry the E.164 number and `ExternalUserId` carries the BSUID.
  - Otherwise all three carry the BSUID.
- `Username` / `username` is informational only.
- You can send to a BSUID, **except** one-tap, zero-tap and copy-code authentication templates, which need a phone number.
- A BSUID is only valid within its own portfolio.
- **Parent BSUID** (`CC.ENT.<id>`) works across linked portfolios. Request it from Support with the subject "Parent BSUID Request". Requirements:
  - every portfolio is verified,
  - each has a 100K+ messaging limit,
  - no active policy violations,
  - at least 2 portfolios linked.
- **Contact book:** Meta stores the number and BSUID pair after any exchange. Since **Mar 16, 2026** it can be disabled, which deletes the stored data permanently.
- **Rollout dates:**
  - Inbound webhook BSUIDs about June 3 (year not stated, presumably 2026).
  - Usernames opened late June 2026.
  - Group 1 countries July 13, Group 2 July 29.
  - Worldwide activation estimated **September 2026**.
  - **FLAG:** US outbound BSUID messaging "waits for GA". Confirm the current status.
- **Gotcha for Conversations, Flex and Studio:**
  - Identity is in `MessagingBinding.Address` and `Author`, which can hold a phone number or a BSUID.
  - Phone-number regex, E.164 parsing or lookups keyed on phone numbers "fail silently".
  - If the user hides their number, Twilio never receives it (help article 57698950899227).

---

## 6. Pricing
Sources: https://help.twilio.com/articles/360037672734, https://help.twilio.com/articles/53100480177819 (and duplicate 53100462475931), https://help.twilio.com/articles/30304057900699, https://help.twilio.com/articles/13550552351771, https://www.twilio.com/en-us/whatsapp/pricing, https://www.twilio.com/docs/whatsapp/key-concepts, https://www.twilio.com/docs/whatsapp/best-practices-and-faqs

**Twilio fee**
- **$0.005 per message, inbound or outbound** (pricing page, "current as of September 2026").
- Failed messages cost $0.001 each.
- Engagement Suite (link shortening and scheduling) is $0.015 per message, with the first 1,000 free each month.
- Other products bill differently:
  - Conversations adds a per-MAU fee.
  - Flex charges per seat or per active user hour, with unlimited messages under fair use.
  - Verify charges per successful verification plus Meta's authentication fee.

**Meta fee timeline (passed through by Twilio)**

| Date | What changed |
|---|---|
| June 1, 2023 | Conversation-based pricing by template category, with 24-hour conversation windows (help article 13550552351771) |
| Nov 1, 2024 | Service conversations became free |
| **Apr 1, 2025** | Meta stopped delivering marketing templates to US recipients (+1 numbers), giving 63049. Still "temporary, no end date" |
| **July 1, 2025** | Moved to **per-template-message** pricing: marketing and authentication charged per message; utility charged only outside the window and free inside it. Volume tiers introduced for Utility and Authentication |
| **Oct 1, 2026** (current) | Utility templates charged **inside** the window too. **Service (free-form) messages charged after 1,000 free per month per business number** |

- Free entry points are unchanged. A user arriving from a Click-to-WhatsApp ad or a Facebook Page CTA opens a free window: reply within 24 hours and the window lasts **72 hours**, with no Meta charges (Twilio's fee still applies).
- Volume tiers are monthly, per category and per country. Authentication-International is aggregated separately.

**Max Price** (marketing templates only)
- A `bid_amount` auction; you pay a clearing price at or below your bid.
- It removes marketing frequency caps.
- USD only for now. BRL, EUR, GBP, AUD and MXN are coming later. **JPY is not supported**.
- Your Twilio account currency must match the WABA currency.
- You must accept the Marketing Messages API terms (in WhatsApp Manager > Overview > Alerts, or during ESU v4).
- Bid edits: up to 100 per hour (2,400 per day) on approved templates; none while pending.
- **FLAG:** the docs are internally inconsistent on bid units. The formula says smallest currency unit × 1,000, but the table header says "per 1,000 deliveries".
- Accepting the Marketing Messages API terms also improves marketing delivery and reduces 63049.

**Pricing conflicts**
- **FLAG:** /docs/whatsapp/key-concepts still says utility templates are free inside the window ("From July 1, 2025"). That is outdated since Oct 1, 2026.
- **FLAG:** the twilio.com/en-us/whatsapp/pricing calculator text still says "no charge for messages during the customer service window" for utility, while the same page says Meta charges for utility in-window. The page is internally inconsistent.
- **FLAG:** the FAQ in /docs/whatsapp/best-practices-and-faqs lists only the utility, marketing and authentication categories. It omits service-message fees.

---

## 7. Policy, opt-in/out and error codes
Sources: https://www.twilio.com/docs/whatsapp/api, https://help.twilio.com/articles/360017773294, https://help.twilio.com/articles/34591224178331, https://www.twilio.com/docs/whatsapp/best-practices-and-faqs, the error pages under https://www.twilio.com/docs/api/errors/ (630xx, 631xx), https://www.twilio.com/docs/whatsapp/api/error-code-mapping, https://www.twilio.com/docs/messaging/features/twilio-health-score-for-messaging

**Policy**
- Businesses must comply with the WhatsApp Business Solution Terms, Business Messaging Policy and **Commerce Policy**. Meta reviews both the business and the use case.
- Commerce-policy rejections are common for restricted verticals. Verify suggests switching to SMS if you can't get a WABA.

**Opt-in**
- It must be **explicit and active**, triggered by a user action such as entering a number or checking a box.
- It must state what kind of messages the user will receive. Keep records.
- Twilio and Meta may ask for proof.
- Messaging without opt-in leads to blocks and WABA suspension.

**Opt-out**
- The native mechanism is the user **blocking** the sender. There is no notification and no list of blocked users.
- **Twilio's default account-wide STOP handling does NOT apply to WhatsApp.**
- Keyword opt-out only works if the sender is in a Messaging Service with **Advanced Opt-Out** enabled. Your configured keywords then apply to WhatsApp senders too.
- Advanced Opt-Out is off by default, and **once enabled it can only be disabled by Support**.
- **FLAG:** the Consent Management API docs say to use the Messaging Service SID to sync consent across "RCS, SMS, and MMS". WhatsApp is not listed, so "unified opt-out" coverage for WhatsApp is **not documented**.

**Marketing frequency caps** (help article 34591224178331)
- Meta limits marketing templates per user based on engagement, giving 63049.
- Templates sent inside an open window don't count toward the cap.
- Don't resend immediately; back off.
- Twilio can't lift the cap.

**Error codes**

| Code | Meaning |
|---|---|
| 63001 | Channel authentication (Meta 1005) |
| 63003 | Invalid destination or recipient issues (Meta 1006/1013/1021) |
| 63005 | Meta 1000 |
| 63010 | Twilio internal error (Meta 1022) |
| 63012 | Provider internal error (Meta 500/1011/1014/1023/1025) |
| 63013 | Channel policy violation (Meta 1008/1009) |
| 63014 | Blocked by user action, for example the user blocked you |
| 63015 | Sandbox recipient hasn't joined, or the join expired after 3 days |
| **63016** | Outside the 24-hour window, or a template sent in `Body`, or list-picker/location used out of session (Meta 470) |
| 63017 | Rate limit exceeded |
| **63018** | Rate limit: sender over 80 MPS, portfolio messaging limit reached, or too many messages to the same user (Meta 429/471/1015) |
| 63019 | Media failed (Meta 400) |
| 63020 | Twilio's invitation not accepted in Business Manager (Meta 402) |
| 63021 | Invalid content (Meta 408/410/1001) |
| 63022 | Meta 430/432/433 |
| 63024 | Invalid recipient: not on WhatsApp, Terms of Service not accepted, or old client (Meta 1002/1026) |
| 63025 | Meta 1004 |
| 63027 | Template doesn't exist for the language/locale (Meta 2001/2003) |
| 63028 | Parameter count mismatch (Meta 2000) |
| 63029 | Receiver couldn't download the template or media (Meta 2002) |
| 63030 | Unsupported parameter (Meta 1010) |
| **63032** | User is part of a Meta **experiment**; skip them (Meta 472) |
| 63033 | Marketing opt-out (Meta 1007). **FLAG:** marked deprecated in the mapping table, but its own page is still live; superseded by 63050 |
| 63038 | Daily message limit exceeded |
| 63040 | Template rejected |
| 63041 | Template paused |
| 63042 | Template disabled |
| 63046 | Template approved (warning) |
| **63049** | Meta declined to deliver the marketing message: US recipient after 4/1/2025, or frequency cap |
| 63050 | User opted out of marketing messages |
| 63051 | Sender or WABA locked: 30-day inactivity, policy violation, or wrong 2FA PIN |
| 63052 | Legacy template used |
| 63053 | Template sync takes up to 10 minutes |
| 63101 | Invalid or unusable `waba_id` |
| 63110 | Number already registered on WhatsApp |
| 63112 | Meta disabled the WABA or portfolio, or verification pending, or 2FA left on during re-registration |
| 63120 | Meta Business Account locked; contact Meta |

---

## 8. Messaging Services, Insights and Event Streams
Sources: https://www.twilio.com/docs/messaging/services, https://www.twilio.com/docs/messaging/tutorials/advanced-opt-out, https://www.twilio.com/docs/messaging/features/messaging-insights, https://www.twilio.com/docs/messaging/features/twilio-health-score-for-messaging, https://www.twilio.com/docs/whatsapp/api/events, https://www.twilio.com/docs/events/event-types/messaging/outbound-message, https://www.twilio.com/docs/bulk-messaging/events

**Messaging Services**
- WhatsApp senders can be added to the sender pool. Configure the inbound webhook under Integration.
- "WhatsApp senders are selected only when the `To` number is prefixed with `whatsapp:`."
- If `To` is a WhatsApp address but the pool has no WhatsApp sender, you get 21910.
- Use a pool of WhatsApp senders to scale beyond 80 MPS per sender.
- To keep Messaging Service features while pinning a sender, pass `MessagingServiceSid` together with `From`.
- Advanced Opt-Out works with WhatsApp senders. It cannot report or change blocked numbers.
- Channel fallback to SMS is referenced in the 63029 guidance.

**Messaging Insights**
- Monitor > Insights > Messaging.
- Dashboards: Overview, Delivery & Error, Responses, OTP Conversion, Scheduled, Link Shortening, plus a Latency report.
- **FLAG:** no WhatsApp-specific Insights doc was found.
- The **Health Score** "Read Receipt Rate" metric covers WhatsApp, RCS and Messenger, and excludes reads within 1 second of delivery (treated as bots).
- WhatsApp errors 63016, 63018, 63049, 63050, 63051 and 63112 feed the Compliance subscore.

**Event Streams**
- `com.twilio.messaging.message.*` status events cover WhatsApp. Sinks: Webhook, Kinesis, Segment.
- WhatsApp-specific: `com.twilio.messaging.template.approval.updated`.
- BSUID fields require the latest schema version.
- The Bulk Messaging (Comms) API has `com.twilio.comms-api.message.read`.

---

## 9. WhatsApp Business Calling
Sources: https://www.twilio.com/docs/voice/whatsapp-business-calling (modified 2026-12-08), https://www.twilio.com/docs/voice/twiml/whatsapp, https://www.twilio.com/docs/api/errors/37006, https://www.twilio.com/docs/api/errors/37007, https://www.twilio.com/docs/api/errors/37008, https://help.twilio.com/articles/51651231445659, https://www.twilio.com/en-us/whatsapp/pricing

**Supported.** VoIP calls over WhatsApp run through Programmable Voice.

**Enabling it**
- Attach a TwiML App SID to the sender: Console > Voice Endpoint Configuration, or Senders API `configuration.voice_application_sid`. Set it to null to disable.
- Prerequisites: business verification and a messaging limit of at least **2,000**. Otherwise the configuration won't save and you get error 37002.

**Inbound (user-initiated)**
- Users call via the call icon or a `VOICE_CALL` button in a card or call-to-action template (UTILITY or MARKETING category, approval needed).
- The call icon and business hours are set in WhatsApp Manager.

**Outbound (business-initiated)**
- Requires user permission. Request it with a `VOICE_CALL_REQUEST` call-to-action template; it must be the only button.
  - It needs no approval unless the text is customized.
  - It cannot open a window, so send an approved template first.
- The answer arrives on the **Messaging** webhook:
  - `Body=VOICE_CALL_REQUEST`
  - `ButtonPayload` is ACCEPTED or REJECTED.
  - `CallPermissionIsPermanent` is true (permanent) or false (temporary, 7 days).
- Permission requests: max 1 per 24 hours and 2 per 7 days.
- Permission is revoked after 4 consecutive missed calls.
- Place calls via the Calls API (`From=whatsapp:+…`) or `<Dial callerId="whatsapp:+…"><WhatsApp>+…</WhatsApp></Dial>`.

**Limits and restrictions**
- Max **1,000 concurrent calls** per sender.
- **No bridging to the PSTN** in either direction.
- Flex is supported through `<Enqueue>` or Studio.
- Outbound calling is not available from US, Canadian, Egyptian, Nigerian, Turkish or Vietnamese business numbers (error 37007).
- Sanctioned regions are excluded.
- **FLAG conflict on call caps:** the calling doc says **100 connected calls per user per 24 hours**. Error page 37006 says **5 calls per 24 hours, for up to 7 days**.

**Pricing**
- $0.005 per minute for the Twilio Channel API, inbound and outbound, plus Meta's connectivity fee.
- The doc doesn't state beta or GA status.

---

## Every URL read
1. https://www.twilio.com/docs/whatsapp
2. https://www.twilio.com/docs/whatsapp/api
3. https://www.twilio.com/docs/whatsapp/key-concepts (full fetch)
4. https://www.twilio.com/docs/whatsapp/best-practices-and-faqs
5. https://www.twilio.com/docs/whatsapp/sandbox
6. https://www.twilio.com/docs/whatsapp/self-sign-up
7. https://www.twilio.com/docs/whatsapp/migrate-numbers-and-senders
8. https://www.twilio.com/docs/whatsapp/tutorial/whatsapp-business-account
9. https://www.twilio.com/docs/whatsapp/isv/tech-provider-program
10. https://www.twilio.com/docs/whatsapp/isv/tech-provider-program/integration-guide (full fetch)
11. https://www.twilio.com/docs/whatsapp/isv/register-senders
12. https://www.twilio.com/docs/whatsapp/register-senders-using-api
13. https://www.twilio.com/docs/whatsapp/api/senders
14. https://www.twilio.com/docs/whatsapp/tutorial/send-whatsapp-notification-messages-templates
15. https://www.twilio.com/docs/whatsapp/direct-send
16. https://www.twilio.com/docs/whatsapp/guidance-whatsapp-media-messages
17. https://www.twilio.com/docs/whatsapp/api/error-code-mapping
18. https://www.twilio.com/docs/whatsapp/api/events
19. https://www.twilio.com/docs/whatsapp/api/typing-indicators-resource
20. https://www.twilio.com/docs/content/content-types-overview (full fetch)
21. https://www.twilio.com/docs/content/flows
22. https://www.twilio.com/docs/content/whatsapp-flows
23. https://www.twilio.com/docs/messaging/guides/webhook-request
24. https://www.twilio.com/docs/messaging/guides/accepted-mime-types
25. https://www.twilio.com/docs/messaging/services
26. https://www.twilio.com/docs/messaging/tutorials/advanced-opt-out
27. https://www.twilio.com/docs/messaging/features/consent-api
28. https://www.twilio.com/docs/messaging/features/messaging-insights
29. https://www.twilio.com/docs/messaging/features/twilio-health-score-for-messaging
30. https://www.twilio.com/docs/messaging/guides/best-practices-at-scale
31. https://www.twilio.com/docs/messaging/guides/scaling-queueing-latency
32. https://www.twilio.com/docs/events/event-types/messaging/outbound-message
33. https://www.twilio.com/docs/bulk-messaging/events
34. https://www.twilio.com/docs/voice/whatsapp-business-calling (full fetch)
35. https://www.twilio.com/docs/voice/twiml/whatsapp
36. https://www.twilio.com/docs/verify/whatsapp/byo
37. https://www.twilio.com/docs/conversations-classic/conversations-limits
38. https://www.twilio.com/docs/conversations-classic/delivery-receipts
39. https://www.twilio.com/docs/conversations-classic/use-twilio-sandbox-for-whatsapp
40. https://www.twilio.com/docs/api/errors (index)
41. Individual error pages under https://www.twilio.com/docs/api/errors/: 63015, 63016, 63018, 63024, 63029, 63032, 63033, 63049, 63050, 63051, 63101, 63110, 63112, 63120, 63014, 21910, 11751, 37006, 37007, 37008
42. https://help.twilio.com/articles/360024008153 (messaging limits and quality)
43. https://help.twilio.com/articles/26677543560603 (Japanese version, dated tiers)
44. https://help.twilio.com/articles/360037672734 (WhatsApp cost)
45. https://help.twilio.com/articles/53100480177819 and https://help.twilio.com/articles/53100462475931 (October 2026 pricing change)
46. https://help.twilio.com/articles/30304057900699 (July 2025 pricing change)
47. https://help.twilio.com/articles/34591224178331 (marketing limits and the US block)
48. https://help.twilio.com/articles/13550552351771 (April 2023 template changes and legacy template end of life)
49. https://help.twilio.com/articles/13755712105499 (OBA)
50. https://help.twilio.com/articles/360052892593 (business name display)
51. https://help.twilio.com/articles/360017773294 (rules, opt-in/out)
52. https://help.twilio.com/articles/360039737753 (template best practices)
53. https://help.twilio.com/articles/57698950899227 (BSUID in Conversations)
54. https://help.twilio.com/articles/51651231445659 (error 37002 calling)
55. https://www.twilio.com/en-us/whatsapp/pricing

---

# Report: Verify, Conversations, Studio, Lookup, AI

# WhatsApp across Verify, Conversations, Studio, Functions, Lookup and Twilio's AI products: study notes

Research was read-only and nothing was written to disk. The twilio-docs MCP search failed intermittently with HTTP 500 errors; I retried those queries or covered them with WebFetch. Date context is 2026-12-09.

---

## 1. Verify (WhatsApp OTP)

**Supported:** Yes. Set `Channel=whatsapp` on `POST /v2/Services/{VA}/Verifications`. You check the code the same way as any other channel. The OTP is the same on every channel, so a user who asked for both WhatsApp and SMS can enter the code from either.

**You must bring your own sender.**
- Effective **March 1, 2024**, you must use your own WhatsApp Sender (a WABA-linked number). The old Verify "generic sender" is **retired**, to comply with Meta policy.
- Setup:
  1. Create the WABA through Self Sign-up.
  2. Put the sender in a Messaging Service (MG…).
  3. In Console go to Identity > Verify > Services > [service] > **Verification channels** tab > WhatsApp > Edit, then pick the Messaging Service.
- The legacy console path is the service's "WhatsApp tab".
- Creating a sender takes about 1 hour. Meta business verification takes 1–2 weeks on average.
- You are responsible for the sender's quality rating and Meta messaging limits.
- Errors are returned directly in API responses:
  - **63018**: sender messaging limit exceeded.
  - **63008**: Verify Messaging Service is missing.
- Best practice: use a separate sender for OTP and for marketing. If a user blocks the marketing sender, they also stop getting OTPs.

**Authentication templates**
- All Verify WhatsApp OTPs use Meta's **Copy Code authentication templates**, not Verify's default templates.
- Once your sender is attached, Verify auto-creates these templates in **71 languages**. They appear in Content Template Builder as `verify_auto_created`.
- Before sending, confirm the WhatsApp approval status is Approved. **Do not duplicate or delete `verify_auto_created`.**
- English is used if the requested locale doesn't exist.
- The optional security-disclaimer and expiration-warning parameters are **not supported**.
- No PSD2, pre-approved or custom templates. For PSD2-style or non-auth-format messages, use Programmable Messaging instead.
- Feature maturity on the templates page is listed as **Public Beta**.

**Fallback to SMS**
- "WhatsApp to SMS Optimal Channel Selection" is a no-code option. It tries WhatsApp first in chosen countries and sends SMS automatically if WhatsApp fails.
- It is a **pilot with limited availability**, enabled through Sales.
- Your UI should refer to "messages" generically for this to work.
- Separately, a WhatsApp OTP to **India automatically falls back to SMS**.

**Differences from Verify SMS**
- No per-country blocking.
- No routing (WhatsApp is the only "carrier").
- Not available for Verify in China.
- **BSUIDs and usernames are not supported.** Meta requires a phone number for copy-code templates. The WhatsApp key-concepts page also says one-tap, zero-tap and copy-code auth templates require a phone number.

**Pricing** (Verify pricing page, "current as of August 2026")
- $0.05 per successful verification plus **$0.0034 per authentication template message (US)**.
- WhatsApp attempts can still be billed even when the verification is never completed.
- Since **July 1, 2025**, Meta bills per template message, not per conversation. Several OTP sends in one verification attempt are each billed by Meta, which raises the bill when users request resends.
- The **October 1, 2026** Meta changes (paid Service and in-window Utility messages) explicitly do **not** change Verify pricing.

**Fraud Guard:** Does **not** apply to WhatsApp. The Fraud Guard page says "Fraud Guard protects only the SMS channel." Voice is also excluded. The docs position WhatsApp as structurally immune to toll fraud ("isn't exposed to telecom-network fraud"). Fraud Guard's false-positive guidance even suggests falling back to WhatsApp or Email.

**Gotchas**
- Limits depend on your sender tier.
- Template approval has to be checked before first use.
- India always goes over SMS.
- The pilot fallback has to be requested.
- BSUID-only users (WhatsApp usernames) cannot be verified over WhatsApp.

**Conflict:** The pricing page shows **$0.0034** per US auth template. The localized es-MX and pt-BR "user verification" use-case pages show **$0.0147** and say WhatsApp is "billed only when delivery is confirmed". The pricing FAQ instead says delivery attempts can be billed even if the flow isn't completed. The localized pages look stale.

---

## 2. Conversations (classic) API

**Naming and status:** The product is now branded **"Conversations (classic)"** at /docs/conversations-classic. The name "Conversations" now covers the new Conversation Orchestrator, Memory and Intelligence layer. The classic overview has **no deprecation or maintenance banner**; it's just renamed. Orchestrator offers a "Conversations API (classic) bridge" for adding Memory and Intelligence without a rebuild.

**Supported:** Yes. WhatsApp is a first-class non-chat channel.

**Participants**
- Create with `MessagingBinding.Address=whatsapp:+1555…` and `MessagingBinding.ProxyAddress=whatsapp:+1TWILIO_WA`. The `whatsapp:` prefix goes on **both** fields.
- SMS participants in the same conversation use plain E.164.
- Message `author` for a WhatsApp participant also takes the prefix, e.g. `whatsapp:+1…`.
- The **proxy address** is the Twilio-owned address the user messages ("window into the Conversation").
- **Each address + proxy pair can be in only one active conversation at a time.**

**Address Configuration and autocreation** (`POST /v1/Configuration/Addresses`)
- `Type` = `whatsapp` (the enum also includes sms, messenger, gbm, email, rcs, apple, chat).
- `Address` is your WhatsApp number.
- `AutoCreation.Enabled`
- `AutoCreation.Type`: `webhook`, `studio` or `default`
- `AutoCreation.ConversationServiceSid`
- `AutoCreation.WebhookUrl`, `AutoCreation.WebhookFilters`
- `AutoCreation.StudioFlowSid`, `AutoCreation.StudioRetryCount`
- Inbound messages that don't match an existing binding auto-create a conversation, if autocreation is on for that proxy address or on a Messaging Service.

**24-hour window**
- A user-initiated inbound message opens the window, and free-form text and media then flow for 24 hours.
- If both participants are on WhatsApp, **both** must send an inbound message before free-form outbound works to each side.
- In the classic tutorial, unapproved outbound messages "will be swallowed by the system."

**Templates via ContentSid**
- Send a template with `POST /Conversations/{CH}/Messages`, using `ContentSid=HX…` plus `ContentVariables` (a JSON string).
- If `ContentSid` is set, **`Body` and `MediaSid` are ignored**.
- Supported content types in Conversations:
  - `twilio/text`
  - `twilio/media`
  - `twilio/location`
  - `twilio/quick-reply`
  - `twilio/call-to-action`
  - `twilio/list-picker`
  - `twilio/card`
- **Not supported** (error **50542**): `twilio/carousel`, `twilio/catalog`, `twilio/pay`, `twilio/flows`, `whatsapp/card` and `whatsapp/authentication`. So you can't send WhatsApp auth templates through Conversations.
- Error **63016**: since **April 1, 2025**, sending template text in `Body` outside the window fails. You must use ContentSid. `twilio/list-picker` and `twilio/location` can't open a business-initiated conversation.

**Limits**
- **50 non-chat participants** per conversation (errors 50418 and 50422).
- Chat participants: 100 by default, configurable up to 1,000 (error 50417).
- WhatsApp media: **one item per message, max 16 MB**; JPG, PNG, MP3, AMR, MP4, PDF.
- From a Chat participant, a message with several media items **plus body** reaches WhatsApp and SMS participants as a single media item, and **the text body is dropped**.
- Body up to 1,600 characters.

**Delivery receipts:** WhatsApp supports `delivered` (meaning the WhatsApp app accepted it), stays `sent` if the device is off, and supports `read`.

**Pricing:** The Conversations API adds a per-MAU fee on top of WhatsApp fees.

**Gotchas**
- **Inbound PDF arrives as two Messages.** The first holds only the file name in its body; the second holds the PDF media. This has been observed on WhatsApp. A Studio **Incoming Conversation** trigger fires on the file-name message only, so the PDF never gets processed.
- Conversations (classic) doesn't support **WhatsApp location messages** or message redaction; the docs point you to Programmable Messaging for location.
- **BSUIDs:** there is no `ExternalUserId` field. `MessagingBinding.Address` and `Author` hold a phone number if a prior pairing exists, otherwise the BSUID (`whatsapp:CC.xxxx`). Phone-parsing code "will fail silently on BSUID values."

**Conflict:** The classic overview says Conversations (classic) doesn't support sending or receiving WhatsApp location messages. Error 50542 lists `twilio/location` as a Conversations-supported content type, and the rich-content tutorial's table includes it too. Possibly outbound content-template location works while native location messages don't, but the docs don't reconcile this.

---

## 3. Studio

**Triggers**
- **Incoming Message:** wire a WhatsApp sender's "a message comes in" webhook to the Flow. This is the Programmable Messaging path. Sessions are keyed on the contact address, one active execution per contact.
- **Conversation (classic):** fires when a Conversation calls a Studio webhook, via Address Configuration `AutoCreation.Type=studio` or a conversation-scoped webhook. One execution per Conversation, and multiple participants can advance it. **"Sending media is not supported when using the Conversations integration."**
- **REST API (outbound):** for WhatsApp notifications. You get a 409 if the contact already has an active execution. The user guide only says to format To/From as E.164. The `whatsapp:` prefix requirement is implied by the WhatsApp docs, not stated in the Studio guide.

**Send Message and Send & Wait for Reply**
- Message Type = **Content template**. Enter the HX SID and any variables.
- Under Advanced Configuration, set "Send message from" to a phone number, MessagingServiceSid or an **OTT** address.
- Content templates also work in the **Split** widget.
- Button taps come back as `widgets.<name>.inbound.ButtonPayload`, which you branch on in a Split.
- Send & Wait default timeout is 3,600 s. Best practice is 4 h or less, and an execution can't live past 30 days.
- Transitions: Reply, No Reply, Delivery Fails.
- **Gotcha:** for WhatsApp, `MediaUrl{N}` indexing doesn't apply. "Only one image will be accessible."
- Link shortening isn't supported in Conversation-triggered flows.
- The Send Message doc still describes **Programmable Chat** Service and Channel fields. Programmable Chat is **deprecated and unsupported**, so treat those fields as legacy.

**BSUIDs in Studio**
- On Messaging triggers, `From` may be `whatsapp:US.ABC…`, and `ExternalUserId` is also present. Session continuity is preserved, but update downstream lookups.
- On Conversations triggers, use `{{trigger.conversation.MessagingBinding.Address}}` and `{{trigger.conversation.Author}}`.

**Tutorial:** "Customer Support Menu with WhatsApp" covers a Message trigger, Split, Send Message menu and QR codes (requested via a support ticket).

---

## 4. Functions / Serverless

There's no WhatsApp-specific Functions product feature. Functions act as:
- a webhook that returns `MessagingResponse` TwiML (WhatsApp inbound is fully TwiML-compatible), or
- glue for Conversations, e.g. the classic tutorial's Function on a conversation-scoped `onMessageAdded` webhook sends template 2, then removes the scoped webhooks.

**Gotchas**
- On a **WhatsApp trial**, "Twilio Functions, Twilio Proxy, and TwiML Bins are not supported," and direct TwiML XML replies aren't supported either. Only Twilio-provided ContentSids can be sent.
- Phone-format assumptions break with BSUIDs.

**Conflict on media size:** The WhatsApp API overview and the Conversations limits page say 16 MB per message. The per-language "Send and Receive Media Messages with WhatsApp" tutorials (Python, PHP) say TwiML `<Media>` replies are "one media attachment… size limit of 5MB."

---

## 5. Lookup

**No WhatsApp data at all.** The Lookup v2 Fields are validation, caller_name, sim_swap, call_forwarding, line_status, line_type_intelligence, identity_match, reassigned_number, sms_pumping_risk, phone_number_quality_score and pre_fill. None reports WhatsApp, RCS or OTT reachability. Lookup v1 is in maintenance mode.

The only WhatsApp-reachability signal is reactive: error **63024** ("Invalid message recipient": not a WhatsApp user, hasn't accepted ToS, or an outdated client).

Verify's best practice is to check on-device that WhatsApp is installed before offering the option. Indirect relevance: the Lookup `sms_pumping_risk` score and Fraud Guard are SMS-only concerns, which is one argument for routing OTP to WhatsApp.

---

## 6. AI and conversational products

### Conversation Orchestrator (new "Conversations" v2)
- WhatsApp is **Available** with both **Passive** (capture rules) and **Active** (API) ingestion.
- Config shape: `channelSettings.WHATSAPP` takes `statusTimeouts` (inactive/closed in minutes) and `captureRules`, e.g. `{"from":"whatsapp:+18005550100","to":"*"}` and the reverse. Make rules bidirectional.
- Addresses are E.164 "with or without a `whatsapp:` prefix".
- The **registered WABA number is treated as the agent**.
- Text and template messages are captured. **Media attachments are not added to the conversation.**
- Grouping:
  - `GROUP_BY_PARTICIPANT_ADDRESSES_AND_CHANNEL_TYPE` (the default) puts WhatsApp and SMS from the same number in separate conversations.
  - `GROUP_BY_PROFILE` is recommended for production.
  - The grouping type is **immutable** after the configuration is created.
- Chat is available only through the classic bridge.
- Profile resolution: WhatsApp addresses are looked up against the **`whatsapp` trait**, not `phone`. Profiles are created only when the participant type is explicitly `CUSTOMER`.
- The Orchestrator Channels and Profiles pages **don't mention BSUIDs**.

### Conversation Memory
- Every memory store ships four reserved default identity rules: email, **whatsapp** ("Automatically mapped from incoming Twilio WhatsApp traffic"), phone (Voice/SMS/RCS/MMS, normalized to E.164) and chat.
- `whatsapp` is a reserved name; you can't create a custom trait called that.
- **Gotcha:** because WhatsApp and phone are separate identifiers, the same human texting on SMS and WhatsApp can become **two profiles** unless you pre-hydrate both on one profile. The docs recommend proactive profile upload.
- Billing is per character for Memory Generation (summary and observation runs) plus Recall.

**Conflict:** The identity-resolution page lists whatsapp **and** phone both at "Priority 3" in its example ordering. The key-terms page lists only user_id, email and phone (priorities 1–3) and omits whatsapp.

### Conversation Intelligence (new)
- Analyzes WhatsApp **only via Orchestrator**: "All channel data must flow through Conversation Orchestrator." The intelligence configuration is linked to conversation configurations, and language operators run on rules.
- The status table shows WhatsApp as Available (passive and active). GA vs beta isn't stated.
- Media isn't captured, so operators see text only.

**Conversation Intelligence (classic)** (the former Voice Intelligence) lists Messaging via Conversations (SMS, WhatsApp, Web Chat) as **Private beta, request access**. Don't confuse the two products.

### Twilio Agent Connect (TAC)
- **GA as of a May 6, 2026 blog post.** It's a self-hosted Python/TypeScript SDK.
- `WhatsAppChannel` (Python `tac.channels.whatsapp`; TypeScript `registerChannel`) needs env var `TWILIO_WHATSAPP_NUMBER=whatsapp:+1…`.
- WhatsApp shares the `/webhook` route with SMS, RCS and Chat; the route is fed by Conversation Orchestrator webhooks. `context.channel == "whatsapp"`.
- `memory_mode` is `always` or `once`.
- Outbound uses `initiate_outbound_conversation(to="whatsapp:+1…", message="…")`.
- **Gotcha (doc gap):** the outbound examples send **free-form text** and never mention the 24h window or ContentSid templates. A cold outbound WhatsApp would hit 63016 unless a window is open. Flag this to customers.
- Not PCI compliant and not HIPAA-eligible.
- The AI-to-human handoff blueprint uses Conversations (classic) Address autocreation, Studio and Flex.

### AI Assistants
- **RETIRED.** "Twilio AI Assistants (Developer Preview) was retired in July 2026", and its endpoints now return 404. Migrate to TAC.
- `/docs/alpha/ai-assistants` now serves TAC content.
- Don't confuse it with "Intelligent Discovery AI Assistant", a Console troubleshooting bot in Public Beta that can query WhatsApp message failures from the last 30 days.

### Other deprecated items
- **Programmable Chat:** deprecated and unsupported; migrate to Conversations (classic) or Flex Conversations.
- **Autopilot:** no current Twilio docs page came up in search; only an unrelated Segment "Autopilot" destination did. Autopilot is long retired, and TAC or Orchestrator is the successor path.
- **Verify WhatsApp generic sender:** gone since March 1, 2024.

### Content API usage across these products
- **Studio:** HX SID in Send Message, Send & Wait and Split.
- **Conversations (classic):** `ContentSid`, with the narrower type list above.
- **Flex:** `SendRichContentMessage` (Flex UI 2.13.0 and later), **WhatsApp channel only**; it posts to all active conversations in the channel and is not HIPAA- or PCI-eligible.
- **Verify:** auto-created `verify_auto_created` auth templates.
- **Direct Send (public beta):** Utility templates usable immediately with `direct_send=true`; post-send review; watch error 63041 (template paused).

---

## 7. Cross-cutting WhatsApp gotchas

- **24h window:** a template (ContentSid) is required outside the window. Body-as-template has failed since 4/1/2025 (error 63016).
- **Meta pricing:**
  - Per-template-message billing since 7/1/2025.
  - From **10/1/2026**, Service messages are charged after 1,000 free per month per number, and in-window Utility templates are charged again.
  - Verify pricing is unaffected.
- **BSUID/usernames:**
  - Format `whatsapp:CC.<id>`; parent BSUIDs use `CC.ENT.<id>`.
  - Fields: `ExternalUserId` and `ParentExternalUserId` in webhooks, plus a `Username` field that has no routing effect.
  - Global rollout was planned for September 2026. Outbound-to-BSUID follows Meta's rollout, and the US waits for GA.
  - Verify and auth templates still require phone numbers.
  - Contact book data can be deleted from March 16, 2026, and deletion is permanent.
  - Event Streams must be upgraded to the latest version for BSUID data to appear.
- **Media:**
  - One item per message, 16 MB (5 MB per the TwiML tutorials, see the conflict above).
  - Studio sees only one image.
  - Orchestrator, Intelligence and TAC drop media.
  - PDFs arrive as two Messages in Conversations.

---

## Conflicts flagged
1. Verify WhatsApp US auth-template fee: $0.0034 (pricing page) vs $0.0147 (localized use-case pages). Billing-on-delivery wording also differs.
2. WhatsApp media size: 16 MB (API overview, Conversations limits) vs 5 MB (TwiML media tutorials).
3. Conversations (classic) location: "not supported" (overview) vs `twilio/location` listed as supported (error 50542, rich-content tutorial).
4. Orchestrator WhatsApp address format: "with or without `whatsapp:`, E.164" (Channels page) vs prefixed examples in the configuration API schema. Compatible, but inconsistent.
5. Memory identifier priority: whatsapp listed (tied with phone at P3) on the identity-resolution page vs omitted on the key-terms page.
6. TAC outbound WhatsApp shows free-form sends with no template or window caveat, which contradicts the 24h-window rules elsewhere. Treat as a doc gap.
7. Two "Conversation Intelligence" products give different WhatsApp status: new = Available via Orchestrator; classic = Private beta via Conversations.

---

## URLs read (search results and WebFetch)

**Verify**
- https://www.twilio.com/docs/verify/whatsapp
- https://www.twilio.com/docs/verify/whatsapp/byo
- https://www.twilio.com/docs/verify/verification-templates
- https://www.twilio.com/docs/verify/authentication-channels
- https://www.twilio.com/docs/verify/preventing-toll-fraud/sms-fraud-guard
- https://www.twilio.com/en-us/verify/pricing
- https://www.twilio.com/es-mx/use-cases/user-verification-identity
- https://www.twilio.com/pt-br/use-cases/user-verification-identity
- https://help.twilio.com/articles/30304057900699
- https://help.twilio.com/articles/53100462475931

**Conversations (classic)**
- https://www.twilio.com/docs/conversations-classic
- https://www.twilio.com/docs/conversations-classic/overview
- https://www.twilio.com/docs/conversations-classic/using-whatsapp-conversations
- https://www.twilio.com/docs/conversations-classic/api/conversation-participant-resource
- https://www.twilio.com/docs/conversations-classic/api/conversation-message-resource
- https://www.twilio.com/docs/conversations-classic/api/address-configuration-resource
- https://www.twilio.com/docs/conversations-classic/api/conversation-with-participants-resource
- https://www.twilio.com/docs/conversations-classic/api/service-participant-resource
- https://www.twilio.com/docs/conversations-classic/conversations-limits
- https://www.twilio.com/docs/conversations-classic/delivery-receipts
- https://www.twilio.com/docs/conversations-classic/send-rich-content-messages-with-conversations
- https://www.twilio.com/docs/conversations-classic/media-support-conversations
- https://www.twilio.com/docs/conversations-classic/migrating-chat-conversations
- https://www.twilio.com/docs/conversations-classic/connect-to-dialogflow
- https://www.twilio.com/docs/conversations-classic/quickstart

**Error codes**
- https://www.twilio.com/docs/api/errors/63016
- https://www.twilio.com/docs/api/errors/50542
- https://www.twilio.com/docs/api/errors/50418
- https://www.twilio.com/docs/api/errors/50422
- https://www.twilio.com/docs/api/errors/50417
- https://www.twilio.com/docs/api/errors/50214
- https://www.twilio.com/docs/api/errors/63024
- https://www.twilio.com/docs/api/errors/60609

**Studio**
- https://www.twilio.com/docs/studio/user-guide
- https://www.twilio.com/docs/studio/widget-library/send-message
- https://www.twilio.com/docs/studio/widget-library/send-wait-reply
- https://www.twilio.com/docs/content/using-content-templates-with-studio
- https://www.twilio.com/docs/studio/tutorials/customer-support-menu
- https://www.twilio.com/docs/studio/tutorials/use-rcs-with-studio
- https://www.twilio.com/docs/studio/tutorials/how-to-build-a-chatbot

**WhatsApp, Content API and Functions**
- https://www.twilio.com/docs/whatsapp/key-concepts
- https://www.twilio.com/docs/whatsapp/api
- https://www.twilio.com/docs/whatsapp/direct-send
- https://www.twilio.com/docs/whatsapp/quickstart
- https://www.twilio.com/docs/whatsapp/tutorial/send-and-receive-media-messages-twilio-api-whatsapp
- https://www.twilio.com/docs/whatsapp/tutorial/send-and-receive-media-messages-whatsapp-python
- https://www.twilio.com/docs/whatsapp/tutorial/send-and-receive-media-messages-whatsapp-php
- https://www.twilio.com/docs/content/create-and-send-your-first-content-api-template
- https://www.twilio.com/docs/content/whatsappcard
- https://www.twilio.com/docs/content/twiliocard
- https://www.twilio.com/docs/serverless/functions-assets/quickstart/receive-sms
- https://www.twilio.com/docs/usage/trials/try-out-whatsapp

**Lookup**
- https://www.twilio.com/docs/lookup
- https://www.twilio.com/docs/lookup/v2-api
- https://www.twilio.com/docs/lookup/quickstart
- https://www.twilio.com/docs/lookup/v1-api

**Orchestrator, Memory, Intelligence and TAC**
- https://www.twilio.com/docs/conversations/orchestrator/concepts/core
- https://www.twilio.com/docs/conversations/orchestrator/concepts/channels
- https://www.twilio.com/docs/conversations/orchestrator/concepts/ingestion
- https://www.twilio.com/docs/conversations/orchestrator/concepts/profiles
- https://www.twilio.com/docs/api/conversations/v2/configuration/fetch-configuration
- https://www.twilio.com/docs/conversations/memory/identity-resolution
- https://www.twilio.com/docs/conversations/memory/key-terms
- https://www.twilio.com/docs/conversations/intelligence
- https://www.twilio.com/docs/conversations/intelligence/cross-channel-support
- https://www.twilio.com/docs/conversation-intelligence-classic
- https://www.twilio.com/docs/conversation-intelligence-classic/conversation-relay-integration
- https://www.twilio.com/docs/conversations/solution-blueprints/human-agent-augmentation
- https://www.twilio.com/docs/conversations/solution-blueprints/ai-to-human-handoff
- https://www.twilio.com/docs/conversations/agent-connect
- https://www.twilio.com/docs/conversations/agent-connect/core-concepts
- https://www.twilio.com/docs/conversations/agent-connect/channels
- https://www.twilio.com/docs/conversations/agent-connect/initiate-outbound-conversations
- https://www.twilio.com/docs/conversations/agent-connect/build-with-tac
- https://www.twilio.com/en-us/blog/products/launches/agent-connect

**AI Assistants**
- https://www.twilio.com/docs/alpha/ai-assistants (now serves TAC content)
- https://help.twilio.com/articles/54017156975899
- https://www.twilio.com/docs/messaging/features/intelligent-discovery-ai-assistant

**Flex and Programmable Chat**
- https://www.twilio.com/docs/flex/developer/conversations/send-content-template
- https://www.twilio.com/docs/flex/developer/conversations/programmable-chat-to-flex-conversations
- https://www.twilio.com/docs/chat/javascript/sdk-migration-guide-js-10

**Fraud and pumping**
- https://www.twilio.com/docs/glossary/what-is-sms-pumping-fraud
- https://www.twilio.com/docs/messaging/features/sms-pumping-protection-programmable-messaging
- https://www.twilio.com/docs/messaging/guides/preventing-messaging-fraud
- https://www.twilio.com/docs/usage/anti-fraud-developer-guide

---

# Report: Flex, Engage, Segment

# WhatsApp across Flex, Twilio Engage/Segment, and marketing tooling: study notes (as of 2026-12-09)

Scope: Flex (contact center), Twilio Engage/Segment, and other surfaces (Messaging Insights, Marketplace, Click-to-WhatsApp, WhatsApp Business Calling, SendGrid). Every claim below comes from a page I read. Gaps and conflicts are listed at the end.

---

## 1. Flex (contact center)

### 1.1 WhatsApp is a native channel in Flex Conversations (Flex UI 2.x)
- Flex Conversations is "the next generation architecture for async channel capabilities." It supports SMS/MMS, WhatsApp, Chat, Email and Facebook Messenger (public beta). It is built on **Twilio Conversations plus the Interactions API**. The docs warn that you must use both, "If you don't, you may see unexpected behavior like inconsistent results and missing events." (flex/conversations)
- Feature list includes "Attachments for all channels" and "Read receipts for WhatsApp and Chat."
- Every Flex Conversations page carries this banner: "Flex Conversations requires Flex UI 2.0.x. If you are on Flex UI 1.x.x, refer to the Messaging in Flex pages."
- Accounts created after **May 26, 2022** are set up on Flex Conversations automatically. Older accounts must upgrade manually (help.twilio.com/articles/11011261407771).
- **HIPAA gotcha:** "Email, WhatsApp, and Facebook Messenger in Twilio Flex are not a HIPAA Eligible Service and should not be used in workflows that are subject to HIPAA." (leave-and-pause page)
- Leave/Pause applies to WhatsApp like any Conversations channel. Both are off by default. With Leave, the conversation stays open up to 90 days, and a customer reply creates a new task that can go to any agent, with history included. The FAQ says Flex Conversations does not support the legacy "long-lived" setting; "Park" (Beta) is the suggested alternative.

### 1.2 Setting up a WhatsApp Address
- Terminology: an **Address** (formerly "Flex Flow") tells Conversations to auto-create a conversation for new inbound messages and connect it to Flex.
- **Prerequisite:** a registered WhatsApp sender. "This is unfortunately not a quick process and includes registration and vetting on the WhatsApp side." You can use the Sandbox for testing.
- **Console path (manage-conversations-whatsapp-addresses):**
  1. Check your sender at Messaging > Senders > WhatsApp senders.
  2. Go to Flex Console > Manage > Messaging > **Conversations Addresses** tab > **+ Add new Address**.
  3. Set Address type = **WhatsApp**, optionally a friendly name, then pick the sender from the dropdown.
  4. Choose the integration: **Studio** or **Webhook**. The default is the out-of-box Studio Flow **"Messaging Flow"**.
  5. Click Submit. Addresses can be edited or deleted later.
- **API:** the Conversations **Address Configuration** resource:
  ```js
  client.conversations.v1.addressConfigurations.create({
    address: "whatsapp:+13115552368", type: "whatsapp",
    "autoCreation.enabled": true, "autoCreation.type": "studio",
    "autoCreation.studioFlowSid": "FW...", "autoCreation.studioRetryCount": 3 });
  ```
- **Studio vs webhook:**
  - With Studio, the flow must map the **"Incoming Conversation"** trigger.
  - With a webhook, your code receives the Conversations webhook, reads the `ConversationSid`, and creates an Interaction with `media_channel_sid = CH...` and `initiated_by: "customer"`.
  - The "Task" integration type from legacy Flex Flows is **not supported** in Flex Conversations. Replace it with Studio or a webhook (migrate-from-legacy-messaging).
- **Migrating legacy WhatsApp addresses:** delete the legacy address at Flex > Channel management > Messaging > Legacy, then recreate it as a Conversations Address. Only do this "for migrating Addresses without production traffic."

### 1.3 The 24-hour window from the agent's side
- Platform rule (whatsapp/key-concepts): "This customer service window lasts for 24 hours after the last inbound message you receive from a user." Outside the window you may send only an approved template, sent via `ContentSid`.
- **Error 63016:** this is what happens if an agent or your code sends free-form text after the window closes. "Since April 1, 2025, sending a WhatsApp template in `Body` outside the customer service window fails with this error." `twilio/list-picker` and `twilio/location` also cannot open a business-initiated conversation (api/errors/63016; help article 360038232293).
- **Agent template picker, "Content Template Browser":**
  - Requires **Flex UI 2.17.0+**.
  - Turn it on at Flex > Contact center settings > Opt-in features > **GA** tab > Content Template Browser.
  - "Agents can send content templates only on the WhatsApp channel."
  - Agents can fill in template variables.
  - Not HIPAA eligible and not PCI compliant (flex/admin-guide/setup/conversations/content-templates).
- **Programmatic sends:**
  - The UI action is **`SendRichContentMessage`** (`contentSid`, `contentVariables`), available in Flex UI 2.13.0+. It is separate from `SendMessage`, which uses `body`.
  - "You can send content templates only on the WhatsApp channel."
  - Odd caveat from the docs: "You can't filter by agent... The message appears in all active conversations in the channel." (flex/developer/conversations/send-content-template)
- **Not documented:** what the Flex UI does when the window is closed. Neither page says whether the composer is disabled, whether only approved templates are listed, or whether the agent sees a warning. I found nothing beyond the 63016 failure.
- **Salesforce BYOC CCaaS (Twilio for Service Cloud):** this has its own **contentTemplatePicker** Lightning component. "The picker only appears in WhatsApp conversations." Twilio detects WhatsApp by finding "whatsapp" in the channel's Developer Name or Label, so renaming the channel breaks the picker (flex/admin-guide/integrations/salesforce-byoccaas).

### 1.4 Outbound WhatsApp from Flex (Interactions API)
- Endpoint: `POST https://flex-api.twilio.com/v1/Interactions`.
- `Channel`: `type: "whatsapp"`, **`initiated_by: "agent"`** ("you must set the `initiated_by` property to 'agent'"), and `participants: [{ address: "whatsapp:+1...", proxy_address: "whatsapp:+1<your sender>", type: "whatsapp" }]`.
- `Routing.properties`: workspace_sid, workflow_sid, queue_sid, worker_sid. Attributes such as `customerName` and `customerAddress`.
- After the interaction exists, post the first message to `/v1/Conversations/CH.../Messages`.
- The page only says: "you will need to create outbound templates in order for an agent to initiate contact." It links to the template tutorial and does not show a ContentSid example (send-outbound-messages-via-sms-and-whatsapp).
- **Gotcha:** the sample uses a dashed number (`+1311-555-2368`), which is not E.164.
- **Legacy (Flex UI 1.x) outbound:** used a Flex Flow with `ChannelType=whatsapp` and `integrationType: task`. It is now end of life (see 1.9).

### 1.5 Media and attachment limits (Flex Conversations)
From flex/developer/conversations/limits:
- **whatsapp:** 1 attachment, max **16,777,216 bytes (16 MB)** per file, max total 67,108,864 bytes.
- Allowed extensions: jpg, jpeg, png, amr, mp3, mp4, pdf, heic, oga.
- "You cannot send both text and an image in the same message (applies to all Flex Conversations channels)."
- Attachments must be enabled (see the Conversations FAQ).
- Interactions API rate limit: 20 requests/sec per endpoint per account.

Related:
- Conversations (classic) limits: one media per WhatsApp message, 16 MB. When a Chat participant sends media plus text to WhatsApp, "the text body will be dropped." WhatsApp PDFs arrive as **two Message resources** (filename, then attachment), so a Studio "Incoming Conversation" trigger can miss the PDF.
- **Voice notes** (help.twilio.com/articles/52479775091099):
  - Inbound OGG/Opus voice notes show "File.ogg file type is not supported." Agents must download and play them externally.
  - Agents cannot record and send voice notes in Flex.
  - Flex Insights does not store these media files for playback.
  - Both are open feature requests.

### 1.6 WhatsApp Profile Name is not shown
- Both the inbound and outbound Flex pages state: "Flex Conversations doesn't support displaying the customer's WhatsApp Profile Name."
- Compare Programmable Messaging webhooks, which carry `ProfileName` and `WaId` (messaging/guides/webhook-request).

### 1.7 BSUID / WhatsApp usernames gotcha
- Flex inbound page warning: Flex keeps receiving messages from username users, "but the identifier in `MessagingBinding.Address` and `Author` might be a Business-Scoped User ID (BSUID) instead of a phone number."
- Key-concepts page, "Flex and Conversations (classic)":
  - "There is no `From` field and no `ExternalUserId` field in the Conversations webhook model."
  - If a phone-to-BSUID pairing exists (prior contact), you get `whatsapp:+1555...`. Otherwise you get `whatsapp:US.ABC123XYZ`.
  - Code that does E.164 parsing, regex matching, phone-keyed CRM lookups or display formatting "will fail silently on BSUID values rather than visibly error."
- Format and identity details:
  - Regular BSUID: `whatsapp:CC.BSUID`, up to 128 characters.
  - Parent BSUID: `whatsapp:CC.ENT.BSUID`, for linked portfolios.
  - A BSUID is portfolio-scoped and is regenerated if the user changes number.
  - Meta's contact book stores the phone/BSUID pairing automatically after an exchange. You can opt out from March 16, 2026; disabling deletes the data permanently.
- Studio, Conversations trigger: identity comes from `{{trigger.conversation.MessagingBinding.Address}}` and `{{trigger.conversation.Author}}`.
- Rollout: inbound BSUID webhooks from "June 3". Outbound-to-BSUID follows Meta's phased rollout; the US waits for GA. Usernames are expected worldwide around September 2026, dates are estimates.
- One-tap, zero-tap and copy-code auth templates still need a phone number.
- **Implications for Flex** (my inference, not stated in the docs): CRM screen-pops keyed on phone, TaskRouter `from` attributes, and Flex Insights customer fields may contain BSUIDs.

### 1.8 Flex Insights reporting for WhatsApp
- **I found no WhatsApp-specific Flex Insights documentation.** The search tool returned HTTP 500 on two retries for this query.
- What is documented:
  - Insights consumes TaskRouter events, so channel reporting depends on task attributes (`channel`, `communication_channel`, `customers` and so on).
  - The FAQ says the data model "supports multiple communication channels, including chat and email."
  - Data refreshes every 60 minutes.
  - Insights is still labeled **public beta**.
  - HIPAA accounts strip non-allowlisted attributes.
- WhatsApp media is not retained in Insights or conversation history (voice-note help article).
- Recommendation: confirm with the Flex product team how WhatsApp tasks are labeled (likely the "chat" or "whatsapp" task channel; unverified).

### 1.9 Legacy Flex WhatsApp (Programmable Chat era): end of life
- Banner on all Flex UI 1.x messaging pages: "**Programmable Chat for Flex will reach end of life on June 1, 2026.**" **That date has passed**, so legacy Flex WhatsApp (Flex Flows with `ChannelType=whatsapp`, Proxy, Chat channels) is **EOL**.
- The legacy terminology page still says "Facebook and WhatsApp integrations are in Beta." That is stale.
- In legacy setups, the Studio Send to Flex widget set the Task Channel to Programmable Chat for whatsapp/facebook/line.
- Webchat 2.0 is also unsupported because it was built on legacy messaging.
- Flex UI version EOL (flex-ui-eol-reference, updated 2026-12-03):

  | Version | Status |
  |---|---|
  | 2.19.x | Supported |
  | 2.18.x | EOL June 30, 2027 |
  | 2.17.x | EOL Feb 28, 2027 |
  | 2.16.x | EOL Oct 31, 2026 (already past) |
  | 2.15.x and older | EOL |

  Because 2.13–2.16 are already EOL, the effective minimum for WhatsApp templates in Flex is **2.17+**.

### 1.10 WhatsApp Business Calling into Flex (Voice)
voice/whatsapp-business-calling:
- **Enabling it:** attach a TwiML App to the WhatsApp sender's **Voice Endpoint Configuration**.
- **Prerequisite:** a messaging limit of at least 2,000 business-initiated conversations per 24h, which requires Meta Business Verification. "If your account does not meet these prerequisites, you will not be able to save the Voice Endpoint Configuration."
- **Routing to Flex:** either a TwiML Bin using `<Enqueue workflowSid=...>` with `<Task>`, or point the TwiML App at a Studio Flow webhook (`https://webhooks.twilio.com/v1/Accounts/AC.../Flows/FW...`).
- **Outbound calls:**
  - Outbound needs prior **call permission**. You request it with a `twilio/call-to-action` template (`VOICE_CALL_REQUEST`), or get a callback permission after a missed call.
  - The `CallPermissionIsPermanent` field says whether the permission is permanent or lasts 1 week.
  - "Calls to WhatsApp endpoints can't be connected to PSTN endpoints."
- **`VOICE_CALL` buttons** in Content templates are private beta in select regions.

---

## 2. Twilio Engage / Segment

### 2.1 Does Engage send WhatsApp natively? The docs are ambiguous (flag this)
- The Engage intro (segment/engage, modified 2026-10-19) says you can "send an SMS, email, or WhatsApp campaign with **Engage Channels**."
- **Conflict:** Engage Settings (modified 2026-12-01) says the Channels tab holds "the credentials that you used to connect Engage with the **SendGrid and Twilio** services that power Engage Journeys," and that editing shows "the email or SMS service setup screen." WhatsApp is not mentioned.
- The old Engage Premier channel pages (e.g. `/docs/segment/engage/user-subscriptions`, `/docs/segment/engage/onboarding`) return **404**. The "Engage Premier" search errored.
- Today's documented Journeys v2 steps are Hold Until, Delay, Data split, Randomized Split, Run Function and **Send to Destination**. There is **no native "Send WhatsApp" step**.
- **Practical answer:** WhatsApp from Journeys today means Send to Destination, using the **Twilio Messaging** destination (2.2), a Destination Function, or a partner destination.
- **Deprecation:** "Segment deprecated classic Journeys on June 25, 2026." Existing classic journeys keep running until about mid-2027, then shut down. Recreate them as Journeys v2 (Event-Triggered).

### 2.2 Twilio Messaging destination (Actions), public beta: the main WhatsApp path
segment/connections/destinations/catalog/actions-twilio-messaging:
- "Twilio Messaging gives businesses a way to reach customers on SMS, MMS, and WhatsApp." The Channel field also lists RCS and Facebook Messenger (Beta).
- **Status:** public beta, "Some functionality might change."
- **Auth:** Account SID plus a Standard API Key SID and Secret.
- **One action, "Send message"**, triggerable from events, audiences or journeys.
- **Fields:**
  - To Phone Number ("Must be in E.164 format").
  - Sender Type: Phone number or Messaging Service. The From number "Must be approved in Twilio and support the channel."
  - Content Template SID plus Content Variables (defined in Twilio first), or Inline template.
  - Validity Period 1–14400 s (default 4 h).
  - Send At (ISO 8601).
- **Template types:** Text (SMS, WhatsApp), Media (MMS, WhatsApp), Quick reply (WhatsApp only).
- **WhatsApp rule on the page:** "WhatsApp doesn't allow freeform messages unless it's part of an active conversation window... all messages must use approved Content Templates."
- **Not documented:** the `whatsapp:` prefix (whether the destination adds it), BSUID handling, and consent/subscription checks.
- Failures show up in Twilio Console message logs.

### 2.3 Engage Events source carries WhatsApp events
segment/.../cloud-apps/engage-events, modified 2026-12-01:
- The description explicitly covers "SMS, email, and WhatsApp messaging events."
- **WhatsApp events:** WhatsApp Message Queued, Accepted, Sending, Sent, Failed, Delivered, Undelivered, Receiving, Received, Read.
- **Subscription events:** Channel Subscription Updated, Group Subscription Updated.
- **Doc inconsistency:** the Source Info block calls it an "Object Cloud" source ("can only be exported directly to a warehouse"), yet the page describes event syncing to destinations.

### 2.4 Consent and subscription handling for WhatsApp
- Segment Profiles destination, **Send Subscriptions** action: a **"WhatsApp Subscription Status"** field (true / false / did_not_subscribe) next to Email, SMS and push. Group subscriptions are "supported for the email channel" only, so WhatsApp has a global status only (actions-segment-profiles).
- Engage subscription states can be set by CSV upload or the Segment APIs, then synced out through the Engage Events source.
- WhatsApp-side enforcement is separate:
  - Error **63033**: Marketing template sent to a user who opted out of WhatsApp marketing.
  - Meta may recategorize templates.
  - Advanced Opt-Out on Messaging Services can track opt-in/out.
  - Nothing documents an automatic link between Engage WhatsApp subscription status and Meta opt-outs.

### 2.5 Unify identity for WhatsApp users
- Unify has **no WhatsApp identifier type** by default. Default externalIDs are user_id, email, anonymous_id, device and push IDs, ga_client_id. `phone` is a custom externalID you add to Identity Resolution rules (unify/identity-resolution/externalids).
- The Event Streams Segment quickstart (legacy "Personas" wording) says to "ensure you have customer identifiers setup for each messaging type you send through Twilio Messaging (**phone, whatsapp**, etc)." Its sample event puts `externalIds: [{type: "phone", id: "+34..."}]`.
- **Gotchas:**
  - Raw `whatsapp:+E164` versus `+E164` will not match unless normalized.
  - BSUIDs (`whatsapp:US.xxx`) never match a phone identifier. Treat them as a separate custom externalID.
  - Event Streams must be on the latest schema version to include `externalUserId`, `parentExternalUserId` and `username`.

### 2.6 Event Streams to Segment source
- Twilio Console > Data > Event Streams > Create, choose **Segment** sink type, paste the write key from Segment's **Twilio Event Streams** source.
- Twilio messaging status events (e.g. `com.twilio.messaging.message.delivered`) arrive as Segment `track` calls with `properties.from`, `to`, `messageStatus` and so on. This covers WhatsApp traffic sent through Programmable Messaging (events/segment-quickstart).
- WhatsApp-specific Event Streams event: `com.twilio.messaging.template.approval.updated` (template status/category changes) (whatsapp/api/events).
- The Segment source page itself has almost no content and no WhatsApp mention.

### 2.7 Other Segment catalog items
- The **"Engage Messaging"** destination is a **partner-owned third party**, not Twilio Engage. Don't confuse the two.
- The MoEngage source emits WhatsApp Message Sent/Delivered/Read/Clicked/Delivery Failed events.

---

## 3. Other Twilio surfaces

- **Click-to-WhatsApp ads:** inbound Programmable Messaging webhooks include `ReferralBody`, `ReferralHeadline`, `ReferralSourceId`, `ReferralSourceType`, `ReferralSourceUrl`, `ReferralMedia*`, `ReferralNumMedia` and **`ReferralCtwaClid`** (for Meta Conversions API). This is not documented for the Conversations/Flex webhook model; only `MessagingBinding.Address` and `Author` are mentioned there. Assume Flex does not get referral data natively (unverified).
- **Messaging Insights:** the main page has **zero WhatsApp mentions**. Its dashboards are Overview, Delivery & Error, Responses, OTP Conversion, Scheduled and Link Shortening, with no channel filter documented. The only WhatsApp analytics I found is the **Twilio Health Score for Messaging** "Read Receipt Rate" (RCS, Messenger, WhatsApp; excludes receipts within 1 s of delivery).
- **Twilio Marketplace:** nothing WhatsApp-specific. Add-on Extensions cover Lookup, Incoming SMS, TaskRouter and Voice only. There is no WhatsApp extension point.
- **Verify:** WhatsApp OTP with Bring-Your-Own sender via a Messaging Service (verify/whatsapp/byo). Adjacent, outside this slice.
- **SendGrid: not applicable, confirmed.** No WhatsApp capability in SendGrid docs or support. The closest item is a 2024 changelog adding Phone Number ID as a contact identifier "setting the stage for upcoming SMS capabilities."

---

## 4. Conflicts and inconsistencies
1. **WhatsApp media size:** the Flex limits page, Conversations limits and error 11751 say **16 MB** (images 5 MB). whatsapp/guidance-whatsapp-media-messages says "maximum size limit is **20MB**." Flex enforces 16 MB.
2. **Flex accepted types vs WhatsApp types:** Flex allows `oga` and `heic` but not docx, xlsx or vcf, which WhatsApp supports. Flex is stricter.
3. **Engage "WhatsApp campaign with Engage Channels"** (intro) vs Engage Settings Channels (SendGrid and Twilio SMS only) vs no WhatsApp step in Journeys v2.
4. **Twilio Messaging destination:** the intro lists SMS/MMS/WhatsApp, the Channel field adds RCS and Messenger, and the sender-type list is inconsistent. "All WhatsApp messages must use approved Content Templates" conflicts with the Inline-media option described for WhatsApp, and with WhatsApp's own rule that free-form text is allowed inside the 24h window.
5. **Engage Events source:** called "Object Cloud / warehouse only" yet it syncs events to destinations.
6. **Flex template sends:** the programmatic `SendRichContentMessage` (2.13+) note says messages appear "in all active conversations in the channel," which seems odd. The Browser UI needs 2.17+.
7. **Legacy Flex pages** still say WhatsApp is "Beta," although the product reached EOL on June 1, 2026.

## 5. Could not find
- Flex UI behavior when the 24h window is closed (composer state, warning, whether only approved templates are filtered).
- Flex Insights WhatsApp-specific metrics or channel labeling (search errored repeatedly).
- Engage Premier / Engage Channels WhatsApp setup pages (404) and any end-of-sale notice.
- Native Unify handling of WhatsApp/BSUID identifiers.
- Whether the Twilio Messaging destination adds the `whatsapp:` prefix or checks Engage subscription status.
- A Messaging Insights WhatsApp dashboard.
- Click-to-WhatsApp referral fields in the Conversations/Flex payload.

## 6. URLs read
**Flex**
- https://www.twilio.com/docs/flex/conversations
- https://www.twilio.com/docs/flex/admin-guide/setup/conversations
- https://www.twilio.com/docs/flex/admin-guide/setup/conversations/overview-of-address-management
- https://www.twilio.com/docs/flex/admin-guide/setup/conversations/manage-conversations-whatsapp-addresses
- https://www.twilio.com/docs/flex/admin-guide/setup/conversations/migrate-from-legacy-messaging
- https://www.twilio.com/docs/flex/admin-guide/setup/conversations/leave-and-pause-for-conversations
- https://www.twilio.com/docs/flex/admin-guide/setup/conversations/content-templates
- https://www.twilio.com/docs/flex/admin-guide/core-concepts/conversations
- https://www.twilio.com/docs/flex/developer/conversations/send-outbound-messages-via-sms-and-whatsapp
- https://www.twilio.com/docs/flex/developer/conversations/receive-inbound-messages-from-sms-and-whatsapp
- https://www.twilio.com/docs/flex/developer/conversations/send-content-template
- https://www.twilio.com/docs/flex/developer/conversations/limits
- https://www.twilio.com/docs/flex/admin-guide/integrations/salesforce-byoccaas
- https://www.twilio.com/docs/flex/flex-ui-eol-reference
- https://www.twilio.com/docs/flex/end-user-guide/messaging
- https://www.twilio.com/docs/flex/developer/messaging
- https://www.twilio.com/docs/flex/developer/messaging/flow
- https://www.twilio.com/docs/flex/developer/messaging/manage-flows
- https://www.twilio.com/docs/flex/developer/messaging/chat-channel
- https://www.twilio.com/docs/flex/developer/messaging/outbound-messages-channels
- https://www.twilio.com/docs/flex/developer/messaging/webchat/customize-attachment-behavior
- https://www.twilio.com/docs/flex/end-user-guide/insights/getting-started
- https://www.twilio.com/docs/flex/developer/insights/hipaa-flex-insights-historical-reporting
- https://help.twilio.com/articles/11011261407771
- https://help.twilio.com/articles/52479775091099

**Segment / Engage**
- https://www.twilio.com/docs/segment/engage
- https://www.twilio.com/docs/segment/engage/settings
- https://www.twilio.com/docs/segment/engage/journeys
- https://www.twilio.com/docs/segment/engage/journeys/v1
- https://www.twilio.com/docs/segment/engage/journeys/v1/faq-best-practices
- https://www.twilio.com/docs/segment/engage/journeys/v2/event-triggered-journeys-steps
- https://www.twilio.com/docs/segment/engage/journeys/v2/journey-context
- https://www.twilio.com/docs/segment/connections/destinations/catalog/actions-twilio-messaging
- https://www.twilio.com/docs/segment/connections/sources/catalog/cloud-apps/engage-events
- https://www.twilio.com/docs/segment/connections/destinations/catalog/actions-segment-profiles
- https://www.twilio.com/docs/segment/connections/destinations/catalog/engage-messaging
- https://www.twilio.com/docs/segment/connections/sources/catalog/cloud-apps/twilio-event-streams
- https://www.twilio.com/docs/segment/unify/identity-resolution/externalids
- https://www.twilio.com/docs/events/segment-quickstart
- 404s: /docs/segment/engage/user-subscriptions, /docs/segment/engage/onboarding

**WhatsApp platform, Conversations, other**
- https://www.twilio.com/docs/whatsapp/key-concepts
- https://www.twilio.com/docs/whatsapp/api
- https://www.twilio.com/docs/whatsapp/api/events
- https://www.twilio.com/docs/whatsapp/guidance-whatsapp-media-messages
- https://www.twilio.com/docs/whatsapp/tutorial/send-whatsapp-notification-messages-templates
- https://www.twilio.com/docs/conversations-classic/conversations-limits
- https://www.twilio.com/docs/conversations-classic/using-whatsapp-conversations
- https://www.twilio.com/docs/api/errors/63016
- https://help.twilio.com/articles/360038232293
- https://www.twilio.com/docs/api/errors/63033
- https://www.twilio.com/docs/api/errors/11751
- https://www.twilio.com/docs/messaging/guides/webhook-request
- https://www.twilio.com/docs/messaging/features/messaging-insights
- https://www.twilio.com/docs/messaging/features/twilio-health-score-for-messaging
- https://www.twilio.com/docs/voice/whatsapp-business-calling
- https://www.twilio.com/docs/content/twiliocard
- https://www.twilio.com/docs/content/twiliolist-picker
- https://www.twilio.com/docs/marketplace/listings
- https://www.twilio.com/docs/verify/whatsapp/byo
- https://www.twilio.com/en-us/changelog/sendgrid-marketing-campaigns-contacts-feature-enhancement

---

# Report: Commercial, policy, ISV, calling

# WhatsApp on Twilio: commercial, policy and platform study notes (as of 2026-12-09)

Unless a line says otherwise, everything here comes from Twilio docs, help.twilio.com or twilio.com. I didn't fetch Meta's own docs. Conflicts and gaps are flagged inline (**CONFLICT** / **UNDOCUMENTED**) and listed together at the end.

---

## 1. Pricing

### 1.1 How Meta's pricing model changed
| Date | Change | Source |
|---|---|---|
| Mar 1, 2023 | Conversations started from a Click-to-WhatsApp ad entry point carry no WhatsApp fee for 3 days | blog/how-to-create-ads-that-click-to-whatsapp |
| Jun 1, 2023 | Conversations priced by template category. Meta re-categorised templates into marketing, utility and authentication from Apr 1, 2023 | help 13550552351771 |
| **Nov 1, 2024** | Service conversations became free for everyone. The free tier became unlimited, previously capped at 1,000 | help 30304057900699 |
| **Jul 1, 2025** | **Meta switched from 24-hour conversation-based pricing to per-message pricing.** Charges now apply per marketing template, per authentication template (Verify included), and per utility template sent *outside* a customer service window. Utility templates *inside* the window became free. Meta announced new utility/auth rates and volume tiers on May 15, 2025, effective the same date | help 30304057900699; changelog Jun 24, 2025 |
| **Oct 1, 2026** | Meta started charging per message for **service messages** (free-form messages inside the 24h window), with the **first 1,000 per month per business number free**. It also resumed charging for **utility templates sent inside the window**. Verify pricing didn't change | help 53100462475931 / 53100480177819 |
| Nov 17, 2026 | **WhatsApp Max Price** went GA: auction-style bidding for marketing templates, USD-billed accounts only | changelog whatsapp-max-price |

**What a customer pays today (December 2026):** every template message and every service message after the first 1,000 per month carries a Meta fee. The only Meta-free traffic is the free-entry-point window (below) and the first 1,000 service messages per month per number.

### 1.2 Template categories (Meta assigns them "at its sole discretion")
- **Marketing**: any business-initiated template that isn't utility or authentication, e.g. promotions, offers, informational updates, invitations to respond. A template that mixes utility and marketing content counts as marketing. Templates not triggered by an explicit user request will probably be classed as marketing.
- **Utility**: confirms, suspends, changes or updates an existing transaction, account, billing or payment notification.
- **Authentication**: one-time passcodes. Meta controls the body text and a copy-code button is required.
- **Authentication-international**: higher rates apply only when both of these are true:
  - the business's primary location in Meta Business Manager is a different country from the rate's country;
  - the business is "eligible", meaning it sent **more than 750,000 authentication templates in a moving 30-day period** to that country.
  - Once eligible in one country, a business is eligible everywhere, permanently. International auth volume counts toward volume tiers separately (help 360037672734).
- **Service**: non-template messages sent inside the 24h customer service window. The window opens on each inbound user message and lasts 24h from the *last* inbound.
- **AI Providers** (general-purpose AI assistants or LLM platforms) pay Meta for *every outbound non-template message* in the window. Standard businesses aren't affected (help 360037672734).

### 1.3 Free entry points
- A user who arrives through a **Click-to-WhatsApp ad or a Facebook Page CTA button** can be answered with any message type for free within 24h.
- That reply opens a **72-hour free-entry-point window**, during which any message type is free of Meta charges.
- Twilio's per-message fee still applies. The Oct 2026 notice lists this under "What isn't changing".

### 1.4 How Twilio charges (pricing page, "current as of September 2026")
- **Twilio fee: $0.005 per message, inbound or outbound**, plus the Meta fee passed through. The Jun 2025 changelog says Twilio passes Meta fees through "without adding any additional fees".
- **Failed-message processing fee: $0.001** per message that ends in `failed`.
- The page headlines "utility and authentication messages start at $0.0034/message", which is the Meta fee floor.
- Fees by product:
  - Programmable Messaging: per-message fee
  - Conversations: an extra per-MAU fee
  - Flex: per seat or per active user hour (AUH), with unlimited messages under fair use
  - Verify: a per-successful-verification fee plus the Meta auth-template fee per message sent. Since Jul 2025, resending OTPs costs extra Meta fees.
- Messaging Engagement Suite add-on (link shortening, click tracking, scheduling): $0.015, first 1,000 free each month.
- Billing timezone: Twilio counts in UTC and Meta in PT, so month-end counts can shift by about 8 hours (best-practices FAQ).

### 1.5 Volume tiers
- Tiers are set per **category × destination country**. For example, a business can be Tier B for Indonesia auth and Tier C for Brazil utility at the same time.
- They reset **monthly** and Twilio passes the discounts through.
- Only *charged* utility and auth messages count. After Oct 1, 2026, in-window utility messages count too.
- Twilio publishes **no tier thresholds**; it points to Meta's rate cards. The pricing page only says "volume discounts may apply".

### 1.6 Max Price (marketing)
- **How it works**
  - You set `bid_amount` on the marketing content template, through the API only.
  - The value is in the smallest currency unit × 1,000, so $0.05 becomes `5000`.
  - Meta charges a clearing price that is at most your bid.
  - Twilio says Max Price "lifts the marketing frequency caps".
- **Editing bids**
  - Edits don't need re-approval.
  - Approved templates allow 100 edits per hour (2,400 per day). Paused or rejected templates allow unlimited edits. Pending templates can't be edited.
  - Twilio doesn't support Meta's bid multiplier.
- **Currency**
  - USD only. BRL, EUR, GBP, AUD and MXN are "not yet supported". JPY is not supported at all.
  - Currency can't be changed later; switching means a new Twilio account and a new WABA.
- **Reference rates** (Meta's October 2026 fixed marketing rates, from the cheat sheet):

| Market | Rate per message |
|---|---|
| North America | $0.0250 |
| Brazil | $0.0625 |
| India | $0.0118 |
| UK | $0.0635 |
| Germany | $0.1365 |
| Netherlands | $0.1597 |
| Other | $0.0604 |

- **Supporting pieces**
  - The **Message Cost Estimate API** returns delivery and cost bounds per 1,000 users over look-back windows of 1, 7, 14 or 28 days.
  - Max Price requires accepting Meta's **Marketing Messages API (MM API / "MM Lite") ToS**.
  - Errors: **63062** (ToS not accepted), **63063** (currency not supported), **63065** (country not supported).

### 1.7 WhatsApp Business Calling pricing (per minute)
- Twilio Channel API fee: **$0.005 inbound and $0.005 outbound**.
- Meta connectivity fee: **$0.00 inbound**. Outbound by region:

| Region | Outbound per minute |
|---|---|
| North America | $0.01210 |
| Rest of Latin America | $0.01160 |
| Rest of Western Europe | $0.01030 |
| Rest of Central & Eastern Europe | $0.00950 |
| Rest of Africa | $0.01030 |
| Rest of Middle East | $0.01270 |
| Rest of Asia Pacific | $0.01140 |

- North America is listed even though outbound calling from US and Canada business numbers isn't supported (see §5).

---

## 2. Messaging limits, quality and marketing caps

### 2.1 Messaging limits (help 360024008153)
- **Since Oct 7, 2025, limits are set per business portfolio, not per number.** Every sender in the portfolio shares one limit.
  - Existing portfolios inherited the highest limit of any number they contained.
  - Upgrades now land within 6 hours (previously 24).
  - New numbers get the portfolio limit immediately.
- **What the limit counts**: unique WhatsApp users reached *outside* a customer service window in a moving 24 hours.
- **Tiers**: **250** for a new portfolio → **2,000** → **10,000** → **100,000** → **unlimited**.
- **Getting to 2,000** takes one of two scaling paths, after which Meta reviews quality and approves or denies automatic scaling:
  - (a) complete Meta Business Verification, or
  - (b) deliver 2,000 out-of-window messages to unique users within 30 days using high-quality templates.
- **Automatic scaling above 2,000**: one level up within 6 hours, if messages are high quality across all numbers and templates *and* you used at least half your limit in the last 7 days.
- **Hitting the limit**: messages fail with **63018**. New conversations can start as active ones end.
- **Twilio's position**: Twilio can't change quality ratings or raise limits.
- **Where to see them**: WhatsApp Manager (Account tools > Messaging limits), the Senders API `messaging_limit` field, and the Console WhatsApp tab.
- **Other limit-related numbers**:
  - A **rejected display name caps the number at 250 business-initiated messages per 24h**, and Meta may disconnect it (self-sign-up doc).
  - WhatsApp Business Calling needs a portfolio limit of at least **2,000** (calling doc).
  - A parent BSUID needs at least **100,000** (key-concepts).

### 2.2 Throughput (separate from messaging limits)
- **80 MPS** per sender by default, text and media sharing one queue.
- Text-only can go up to **400 MPS on request**. Media can't go above 80.
- Excess messages queue for up to **10 hours**; messages that would push the queue past that are rejected.
- Open a ticket before high-volume events.
- Things that reduce throughput: large media, slow-loading URLs, inbound traffic on the same sender at the same time.

### 2.3 Quality rating
- Built from user feedback over the past **7 days, weighted by recency**: blocks, reports, mutes, archives and the reasons users give when blocking.
- Meta's advice: follow WhatsApp Business Policy, message only opted-in users, personalise, avoid open-ended welcome messages, and watch frequency.
- Twilio adds: running a WhatsApp-capability check without then sending is prohibited and gets traffic marked low quality.
- **UNDOCUMENTED**: what happens to the *limit* when quality drops (downgrade, "flagged" status, timing). Twilio's current English article doesn't cover it. I found nothing describing whether Meta still downgrades tiers after the Oct 2025 portfolio change.

### 2.4 Template pausing
- Statuses: Pending (up to 48h of review), Approved, Rejected, Paused, Disabled.
- Escalation on negative feedback: **1st pause 3 hours → 2nd pause 6 hours → 3rd time permanently deactivated**. Paused or disabled sends fail and don't count against the limit.
- Alert codes: **63040** rejected, **63041** paused, **63042** disabled, **63046** approved (a warning).
- Since Jul 27, 2026, Event Streams emits `com.twilio.messaging.template.approval.updated` for status and category changes.
- Limit: 6,000 template translations per account.
- Common rejection causes:
  - a variable at the start or end, adjacent variables, or non-sequential variables
  - a `wa.me` link
  - more than 10 emojis
  - gambling-sounding words ("raffle", "win a prize")
  - vague text
  - duplicate content

### 2.5 Marketing message limits (help 34591224178331)
- **Outside the US**, Meta caps marketing templates per user based on read rate and inbox load. Since Jul 1, 2025, every marketing template counts toward the cap *except* those sent inside a 24h service window.
- **In the US, from Apr 1, 2025, users can't receive marketing templates at all.** Meta calls this temporary but has given no end date; I found no Twilio update through Dec 2026.
- Blocked sends fail with **63049**.
  - US recipients: switch to SMS or MMS.
  - Elsewhere: back off with increasing intervals; don't retry immediately.
  - Twilio can't lift the cap.
- Mitigations Twilio recommends:
  - accept the MM API ToS. Meta reports up to 9% better marketing deliverability; no code change needed (changelog Dec 8, 2025).
  - use Max Price.
- **63050**: the user opted out of marketing from your business. Don't retry until they opt back in.

---

## 3. Policy

### 3.1 Opt-in
- WhatsApp requires an **explicit opt-in**, collected by web, app, SMS or similar, and requires you to honour opt-outs.
- Sending without opt-in can get users blocking you and the WABA suspended.

### 3.2 Allowed and forbidden (help 360039737793; points to WhatsApp Commerce Policy)
- **Allowed use cases**: notifications, customer care, 2FA, marketing.
- **Forbidden use case**: newsletter or content-subscription messaging.
- **Forbidden verticals**:
  - adult content, alcohol, dating, gambling, tobacco
  - animal sales, currency, defense
  - digital subscriptions and digital content
  - drugs, including cannabis (help 1260804628349)
  - weapons, ammunition, explosives
- **Allowed with notes**: telemedicine, except in France.
- **Forbidden countries**: Crimea, Cuba, Iran, North Korea, Syria. The calling doc also lists Donetsk and Luhansk.
- **Government entities** must escalate to their Meta Public Policy contact first and use their own Twilio account, not a systems integrator's. State-owned commercial entities are allowed.

### 3.3 Display name and business accounts
- Display names must follow Meta's guidelines. Rejections come back as **63060**: personal names, unrelated brands, odd formatting, or mismatched branding. Twilio can't retrieve Meta's reason.
- **Since Nov 18, 2026**, display names can be changed in the Console and the Senders API without a support ticket.
  - You can only change a name that is Approved or Rejected, not Pending.
  - Allow at least 30 minutes for Meta's result.
  - An older doc says changes are allowed "once every 30 days" (see conflicts).
- **Business Account** (the default): once Business Verification is done, the display name shows in the chat list and thread.
- **Official Business Account (OBA)**:
  - Shows a green check and gets "known sender" status (clickable links).
  - Granted per sender, at WhatsApp's sole discretion.
  - Needs press or independent coverage; criteria aren't disclosed. Facebook or Instagram verification doesn't help.
- **Name display priority**: saved contact name, then verified or OBA name, then username, then phone number.

---

## 4. ISVs and the Tech Provider program

### 4.1 Model
- An ISV joins Meta's **Tech Provider program** and embeds Meta's **Embedded Signup (ESU)** in its own app. Twilio's Console self-sign-up is itself an ESU instance.
- Customer flow:
  1. A phone number is chosen or assigned *before* ESU starts.
  2. The customer creates or selects a Meta Business Portfolio and a WABA, and completes an OTP check if the number isn't a Twilio SMS number.
  3. The ISV registers the sender through Twilio's **Senders API** (`/v2/Channels/Senders`). It makes no Meta API calls.
- The program is free; Meta bills Twilio. Meta doesn't bill ISVs directly.

### 4.2 Steps and timing
- Prerequisites: an ISV sender of its own via self-sign-up, 2FA on, and business verification (can take weeks).
- Meta app with Facebook Login for Business, with advanced access to `whatsapp_business_messaging` and `whatsapp_business_management`, then App Review, then **Access Verification (about 5 business days)**.
- Support ticket "Part 2: Connect your Meta app to the Twilio Partner Solution". The app must be Live; Twilio sends the request in 1–2 business days; the ISV accepts it.
- ESU configuration: products WhatsApp Cloud API + Marketing Messages API, system-user token.
- **Configuration IDs created before ESU v4 must be recreated.**
- App approval plus Partner Solution usually takes **3–4 weeks** in total.
- **Onboarding cap**: **200 new customers per rolling 7 days**.
- Known gap: the Partner Solution currently **can't be added to WABAs already onboarded through Twilio self-sign-up** ("future release").

### 4.3 Multiple WABAs
- One WABA per Twilio account or subaccount. ISVs need one subaccount per customer business.
- WhatsApp doesn't allow different businesses' senders in the same WABA. Meta places no limit on how many WABAs a business can have.
- Related errors:
  - **63102**: the account is already linked to another WABA. Delete all senders or use a new subaccount.
  - **63103**: payment method can't be assigned, e.g. a WABA created elsewhere. Create a new WABA in Twilio.
  - **63104**: maximum number of phone numbers reached for the WABA.

### 4.4 WAME (WhatsApp Account Model Evolution)
- "Messaging Account" replaces the WABA name; the IDs stay the same.
- A WhatsApp Account (WAAC) maps to one number.
- Numbers can be shared across BSPs. Twilio recommends sharing only for outbound-only traffic or temporary migrations.

### 4.5 Migrations (docs/whatsapp/migrate-numbers-and-senders)
- **From the WhatsApp or WhatsApp Business app**: delete the app account first; the number can't be used in the app afterwards.
- **From another BSP or direct Cloud API**:
  - Prerequisites: a verified portfolio, an approved source WABA with a valid payment method, and 2FA turned off.
  - Register through self-sign-up or ESU, **selecting the same portfolio and creating a new WABA**.
  - What moves: display name, messaging tier, quality rating, OBA status and templates.
  - Templates are *duplicated and re-reviewed*; some may end up REJECTED. Template quality shows UNKNOWN for 24h.
  - The data-localization region must match.
  - Errors: **63059** (number now in a different WABA), **63109**.
- **Between Twilio accounts**: through Support. Requires a verified business; if the destination already has a WABA, both accounts need senders.

### 4.6 Senders API
- GA on **Nov 19, 2025**: create, verify (SMS or voice OTP), fetch, update and delete senders. No Meta Business Suite login is needed.
- Registration is rate-limited to **10 requests per number per rolling 72h**. Exceeding it returns 20249, which is Meta's 133016.
- Inactive senders are locked after about **30 days without traffic**, returning **63051**. Re-register to fix.

---

## 5. WhatsApp Business Calling, usernames and BSUID

### 5.1 Calling (docs/voice/whatsapp-business-calling, modified 2026-12-08)
- GA on Twilio Programmable Voice on **Jul 15, 2025** (changelog, press release, blog dated Jul 1, 2025).
- **Setup**
  - Requires a WhatsApp messaging sender plus a **portfolio messaging limit of at least 2,000**, which in practice means Business Verification.
  - Turn it on by attaching a **TwiML App SID** to the sender: Console "Voice Endpoint Configuration", or `configuration.voice_application_sid` in the Senders API. Set it to null to turn calling off.
  - The call icon, business hours and callback permission are controlled only in WhatsApp Manager.
- **Inbound (user-initiated)**: available in all Cloud API countries.
- **Outbound (business-initiated)**
  - Not available for business numbers in **USA, Canada, Egypt, Nigeria, Türkiye, Vietnam**.
  - Placed with `Calls` API `From/To=whatsapp:+E164` or TwiML `<Dial callerId="whatsapp:…"><WhatsApp>` (the new noun).
  - Needs **user permission first** through a `VOICE_CALL_REQUEST` template. It needs no Meta approval unless you add text.
  - Permission requests: at most 1 per 24h and 2 per 7 days.
  - Permission lasts 7 days (or is permanent; see `CallPermissionIsPermanent`). The result arrives on the *messaging* webhook with `ButtonPayload` ACCEPTED or REJECTED.
  - Within a permission: up to 100 answered calls per 24h.
  - Missed calls: 2 consecutive prompt the user to reconsider; 4 consecutive revoke the permission. Hitting call-rate limits returns **37004**.
- **Both directions**
  - At most **1,000 concurrent calls per sender**.
  - **WhatsApp calls can't be bridged to PSTN**; such calls are rejected.
  - Works with Flex through a TwiML Bin `<Enqueue workflowSid>` or a Studio flow.

### 5.2 Usernames and BSUID
- **Timeline**

| Date | Event | Source |
|---|---|---|
| Feb 18, 2026 | Changelog warns BSUID handling is needed "starting June 2026" | changelog Feb 18, 2026 |
| Mar 16, 2026 | Contact book opt-out becomes available | key-concepts |
| Early Apr 2026 | Contact book launches | changelog Feb 18, 2026 |
| Jun 3 | Twilio inbound webhooks start carrying `ExternalUserId` | key-concepts |
| Late Jun 2026 | Users worldwide can request a username | key-concepts |
| Jul 7, 2026 | Twilio GA changelog | changelog whatsapp-usernames |
| Jul 13 | Rollout group 1: Algeria, Azerbaijan, Ghana, Libya, Nepal | key-concepts |
| Jul 29 | Rollout group 2: Colombia, Dominican Republic, Malaysia, Peru, Singapore | key-concepts |
| Sep 2026 | Worldwide activation planned (estimate) | key-concepts |

- **UNDOCUMENTED**: whether the September 2026 worldwide activation actually happened.
- **BSUID format**
  - One BSUID per portfolio–user pair: `whatsapp:CC.<up to 128 alphanumeric chars>`, at most 140 characters including the prefix.
  - Regenerated if the user changes phone number. Every webhook includes it.
- **Field behaviour**
  - Twilio exposes it as **`ExternalUserId`** (webhooks) and `externalUserId` (Event Streams). Event Streams users must upgrade to the latest version to see it.
  - If a phone number is present, `From`/`To` show the phone number and `ExternalUserId` shows the BSUID.
  - **If no phone number is present, `From`/`To` contain the BSUID.** This applies to messages *and calls*.
  - Outbound sends can use `To=whatsapp:CC.BSUID`, phased by country.
- **Exceptions and add-ons**
  - One-tap, zero-tap and copy-code authentication templates still need phone numbers.
  - A BSUID from another portfolio fails.
  - **Parent BSUID** (`CC.ENT.…`, `ParentExternalUserId`): for linked, Meta-managed portfolios, each verified with at least 100K limit, minimum two portfolios. Request it through Support.
  - `Username` webhook field is informational only.
  - `REQUEST_CONTACT_INFO` action on `twilio/call-to-action` asks the user for their phone number.
- **Contact book**: Meta stores phone–BSUID pairs after any interaction, after which the phone number keeps appearing. It's portfolio-scoped and can be turned off, which deletes stored data.
- **Conversations (classic) and Flex**: `MessagingBinding.Address` and `Author` may now hold a BSUID (changelog Jul 20, 2026). Phone-number parsing will **fail silently**. Studio handles both shapes.
- **Registration** of senders still uses phone numbers.
- **UNDOCUMENTED**: what the legacy **`WaId`** webhook field contains for username-only users. It still appears in the calling webhook example, and I found no statement about it.

---

## 6. Changelog highlights, 2024–2026
| Date | Item |
|---|---|
| Jan 15, 2024 | WhatsApp changes how business display names appear |
| Mar 1, 2024 | Verify WhatsApp customers must use their own senders |
| Jul 17, 2024 | New accounts can't use Legacy WhatsApp Templates |
| Aug 8, 2024 | Carousels; buttons expanded to 5 quick replies and 2 URL buttons; URL buttons allowed in-session |
| Sep 4, 2024 | Content Templates no longer need a Messaging Service |
| Nov 1, 2024 | Service conversations free |
| Jan 30, 2025 | Warning 63052 starts Feb 12, 2025 for legacy templates |
| Mar 28, 2025 | **Legacy Templates and `Body` matching deprecated**: brownouts Apr 1–21, hard stop after Apr 22, 2025 (63016) |
| Apr 1, 2025 | US marketing template block (63049) |
| Jul 1, 2025 | Per-message pricing |
| Jul 15, 2025 | WhatsApp Business Calling GA |
| Sep 28, 2025 | Full WhatsApp Flows, including endpoint flows and in-session flows |
| Oct 7, 2025 | Portfolio-level messaging limits |
| Oct 2025 | Meta Groups API launched (Twilio offers groups through Conversations) |
| Oct 22, 2025 | Typing indicators public beta |
| Nov 19, 2025 | Senders API GA; ISV Console improvements |
| Dec 8, 2025 | MM API ToS gives zero-code deliverability lift |
| Feb 18, 2026 | BSUID readiness notice |
| Jun 14, 2026 | V3 unified Typing Indicator API (WhatsApp marks the message read, shows for up to 25 seconds) |
| Jul 7, 2026 | Usernames supported |
| Jul 20, 2026 | BSUID in Conversations fields |
| Jul 27, 2026 | Event Streams template approval and category events |
| Jul 31, 2026 | `whatsapp/card` and `whatsapp/flows` in Conversations (classic) |
| Aug 14, 2026 | Bulk Messaging supports WhatsApp Content Templates (beta), with WhatsApp→SMS and RCS→WhatsApp fallback |
| Sep 17, 2026 | Salesforce Service Cloud Voice adds WhatsApp and SMS |
| Sep 30, 2026 | **ESU v4 GA**: required by Meta's deprecation of older versions; MM API ToS built into the flow |
| Oct 1, 2026 | Service messages and in-window utility charged again |
| Nov 17, 2026 | Max Price GA; Sticky Sender applies to WhatsApp in Messaging Services |
| Nov 18, 2026 | Display name self-service |
| Dec 4, 2026 | Utility **Direct Send** supports media |

**Direct Send** (public beta):
- Utility templates go out without Meta pre-approval and are reviewed after sending. Meta decides who is eligible.
- Set `direct_send=true`; optional `send_ttl_seconds` between 30 and 43200.
- Priced the same as normal utility messages.
- Errors: 63056 (ineligible account type), 63121 (template name conflict).
- **UNDOCUMENTED**: the original Direct Send launch date; I found no changelog entry for it.

---

## 7. Top 63xxx errors (meaning → fix)
| Code | Meaning → fix |
|---|---|
| **63003** | Destination isn't on WhatsApp → clean the contact list or fall back to SMS. |
| **63016** | Free-form message outside the 24h window, a template sent in `Body` (since Apr 1, 2025), or list-picker/location used out of session → send an approved template with `ContentSid` + `ContentVariables`. |
| **63018** | Throughput above 80 MPS, portfolio messaging limit reached, or too many messages to one user → throttle, wait, use a sender pool, or request 400 MPS for text. |
| **63020** | Twilio's Business Manager invitation not accepted → accept it in Meta Business Manager. |
| **63024** | Invalid recipient. |
| **63027** / **63028** | Template missing for that language/locale / wrong number of parameters. |
| **63032** | Recipient is in a Meta experiment → skip them. |
| **63013** | Channel policy violation. |
| **63040 / 63041 / 63042 / 63046** | Template rejected / paused / disabled / approved → build a new variant; set up Alerts. |
| **63049** | Meta didn't deliver a marketing message (US block or frequency cap) → use SMS for US; back off elsewhere; MM API; Max Price. |
| **63050** | User opted out of marketing → stop until they opt back in. |
| **63051** | Sender or WABA locked (30-day inactivity, policy, or PIN mismatch) → re-register; Support can appeal to Meta. |
| **63052** | Warning: legacy template used. |
| **63053** | Template sync can take up to 10 minutes → wait, then retry. |
| **63055** | Non-marketing message sent through MM Lite → route it through Cloud API. |
| **63058** | Business restricted from messaging users in that country (detail page not retrieved; the search service errored). |
| **63060** | Display name rejected → check Meta's guidelines and resubmit. |
| **63062 / 63063 / 63065** | Max Price: ToS not accepted / currency unsupported / country unsupported. |
| **63102 / 63103 / 63104 / 63059** | WABA mapping and migration problems (see §4). |
| **63112** | Meta disabled the WABA or verification is pending; also happens when re-registering with 2FA still on → check Meta Security Center, turn off 2FA. |
| **63120** | Meta Business Account locked → contact Meta support. |
| **20249 / 133016** | More than 10 registrations in 72h → wait. |
| **37004** | WhatsApp calling rate limit exceeded. |

The mapping from Meta error codes to Twilio codes is in docs/whatsapp/api/error-code-mapping. For example, Meta 470 maps to 63016 and Meta 471 and 429 map to 63018.

---

## 8. Conflicts and gaps
1. **Utility inside the window**: still contradictory across pages.
   - Free: key-concepts ("From July 1, 2025 … don't incur any Meta fees"), help 360037672734, and the pricing-page calculator ("no charge … during the customer service window").
   - Charged: the pricing page body text and the Oct 2026 notice.
   - The Oct 1, 2026 notice is the latest, so the "free" pages appear stale.
2. **Tiers**: the English help article lists 250 → 2K → 10K → 100K → unlimited. The Japanese translation (26677543560603) still shows the old 250 → 1K tiers, per number.
3. **Contact book date**: "early April 2026" (Feb changelog) vs. opt-out available "March 16, 2026" (key-concepts).
4. **Usernames start**: "starting June 2026" (Feb changelog) vs. "July 7" (GA changelog) vs. groups starting Jul 13 and Jul 29 (docs).
5. **Display name changes**: the old profile doc says "Support ticket, once every 30 days"; the Nov 18, 2026 changelog says self-service. Whether the 30-day limit still applies is undocumented.
6. **Pricing calculator**: shows "No charge" for marketing in its default region; that is a rendering artifact for a region where the category isn't allowed, not real pricing.
7. **Undocumented**:
   - Meta tier thresholds for volume discounts
   - quality-downgrade behaviour after Oct 2025
   - whether the US marketing block has ended
   - what `WaId` holds for BSUID-only users
   - the Direct Send GA or launch date
   - whether usernames reached worldwide activation in September 2026

---

## URLs read (search snippets and fetches)
- https://www.twilio.com/en-us/whatsapp/pricing (fetched)
- https://help.twilio.com/articles/30304057900699
- https://help.twilio.com/articles/53100462475931
- https://help.twilio.com/articles/53100480177819
- https://help.twilio.com/articles/360037672734
- https://help.twilio.com/articles/13550552351771
- https://help.twilio.com/articles/34591224178331
- https://help.twilio.com/articles/360024008153
- https://help.twilio.com/articles/26677543560603
- https://help.twilio.com/articles/55716193898395
- https://help.twilio.com/articles/360039737793
- https://help.twilio.com/articles/360017773294
- https://help.twilio.com/articles/360039737753
- https://help.twilio.com/articles/1260804628349
- https://www.twilio.com/docs/whatsapp/key-concepts (fetched)
- https://www.twilio.com/docs/whatsapp/best-practices-and-faqs (fetched)
- https://www.twilio.com/docs/whatsapp/api
- https://www.twilio.com/docs/whatsapp/self-sign-up
- https://www.twilio.com/docs/whatsapp/tutorial/whatsapp-business-account
- https://www.twilio.com/docs/whatsapp/editing-your-whatsapp-business-profile
- https://www.twilio.com/docs/whatsapp/tutorial/message-template-approvals-statuses
- https://www.twilio.com/docs/whatsapp/tutorial/send-whatsapp-notification-messages-templates
- https://www.twilio.com/docs/whatsapp/direct-send
- https://www.twilio.com/docs/whatsapp/migrate-numbers-and-senders
- https://www.twilio.com/docs/whatsapp/isv/tech-provider-program
- https://www.twilio.com/docs/whatsapp/isv/tech-provider-program/integration-guide
- https://www.twilio.com/docs/whatsapp/isv/tech-provider-program/faq
- https://www.twilio.com/docs/whatsapp/api/message-cost-estimate-resource
- https://www.twilio.com/docs/whatsapp/api/error-code-mapping
- https://www.twilio.com/docs/whatsapp/sandbox
- https://www.twilio.com/docs/voice/whatsapp-business-calling
- https://www.twilio.com/docs/verify/whatsapp/byo
- https://www.twilio.com/docs/conversations-classic/using-whatsapp-conversations
- https://www.twilio.com/docs/conversations-classic/conversations-limits
- https://www.twilio.com/docs/messaging/features/twilio-health-score-for-messaging
- https://www.twilio.com/docs/content/content-api-resources
- https://www.twilio.com/docs/api/errors
- Error pages: https://www.twilio.com/docs/api/errors/63016, /63018, /63032, /63042, /63049, /63050, /63051, /63055, /63059, /63060, /63062, /63102, /63103, /63112, /63120, /37004
- Changelog entries:
  - https://www.twilio.com/en-us/changelog/meta-is-updating-whatsapp-pricing-on-july-1--2025
  - https://www.twilio.com/en-us/changelog/whatsapp-max-price
  - https://www.twilio.com/en-us/changelog/whatsapp-marketing-messages-api
  - https://www.twilio.com/en-us/changelog/whatsapp-esu-v4
  - https://www.twilio.com/en-us/changelog/senders-api-whatsapp
  - https://www.twilio.com/en-us/changelog/whatsapp_business_calling_available
  - https://www.twilio.com/en-us/changelog/whatsapp-usernames
  - https://www.twilio.com/en-us/changelog/whatsapp-usernames--new-business-scoped-user-id--bsuid--field-re
  - https://www.twilio.com/en-us/changelog/whatsapp-bsuid-format-in-conversations-and-webhook-fields
  - https://www.twilio.com/en-us/changelog/whatsapp-display-name-update
  - https://www.twilio.com/en-us/changelog/sticky-sender-whatsapp
  - https://www.twilio.com/en-us/changelog/whatsapp-direct-send-media
  - https://www.twilio.com/en-us/changelog/bulk-messaging-supports-whatsapp-content-templates
  - https://www.twilio.com/en-us/changelog/whatsapp-card---flows-support-in-conversations--classic-
  - https://www.twilio.com/en-us/changelog/real-time-whatsapp-template-approval-and-category-updates-via-ev
  - https://www.twilio.com/en-us/changelog/whatsapp-flows
  - https://www.twilio.com/en-us/changelog/whatsapp-typing-indicator
  - https://www.twilio.com/en-us/changelog/v3-typing-indicator-api
  - https://www.twilio.com/en-us/changelog/legacy-whatsapp-
  - https://www.twilio.com/en-us/changelog/warning-to-appear-when-sending-whatsapp-templates-with-soon-to-e
  - https://www.twilio.com/en-us/changelog/content-templates-messaging-services-optional
  - https://www.twilio.com/en-us/changelog/twilio-carousels-and-button-updates
  - https://www.twilio.com/en-us/changelog/twilio-integration-with-salesforce-service-cloud-voice-is-now-om
- Blogs and press:
  - https://www.twilio.com/en-us/blog/products/launches/generally-available-whatsapp-business-calling-twilio-voice
  - https://www.twilio.com/en-us/press/releases/platform-capabilities
  - https://www.twilio.com/en-us/blog/products/launches/launch-whatsapp-faster-with-twilio--senders-api-ga--plus-typing-
  - https://www.twilio.com/en-us/blog/how-to-create-ads-that-click-to-whatsapp
  - https://www.twilio.com/en-us/blog/products/2026-guide-to-create-ads-that-click-to-whatsapp-with-twilio
  - https://www.twilio.com/de-de/messaging/channels/whatsapp

Fetch failures: WebFetch on help.twilio.com articles returned only the page shell, so I relied on search-indexed snippets for 360024008153 and 53100462475931. Two doc searches errored with HTTP 500, including the 63058 detail page.
