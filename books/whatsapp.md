---
id: whatsapp
storage: wa
order: 3
icon: 💬
short: WhatsApp
hero: WhatsApp on Twilio,<br>end to end
blurb: Everything WhatsApp touches at Twilio, in one place: the 24-hour window, templates, sender setup, messaging limits, Verify, Conversations, Studio, Flex, the AI products, calling, Segment, pricing and troubleshooting. Built from about 150 Twilio docs pages, Help Center articles and changelog entries.
search_hints: 63016|bsuid|wa.me
---
# WhatsApp on Twilio: the onboarding book

Built 2026-12-09 from Twilio's WhatsApp documentation (twilio.com/docs/whatsapp), the Content API, Verify, Conversations, Studio, Flex, Voice, Segment, the Help Center and the Twilio changelog. It has the same structure as the Programmable Messaging and Flex booklets.

**How to use it**
- Work through one chapter at a time. Each chapter has knowledge nuggets, code, gotchas and a self-check. Each part ends with a quiz, and there's a final exam.
- **Four interactive tools** are the hands-on part:
  - a **24-hour window simulator** (Chapter 2)
  - a **template category sorter** and a **template checker** (Chapter 3)
  - a **monthly cost estimator** (Chapter 16)
- **Find it in the Console** cards show where each feature lives in the new and legacy Twilio Console and in Meta's WhatsApp Manager, according to the docs.
- ⚠️ **CONFLICT** marks places where Twilio's docs disagree. Appendix C lists all of them.
- **Dates matter more here than anywhere else.** Meta changed pricing twice, limits once and identity (usernames) once in the past 18 months. Appendix B has the timeline as of December 2026.
- If you've read the Messaging booklet, WhatsApp uses the same Messages API, webhooks and Messaging Services. This book covers what's *different*.

---

## Contents

**Part I: Foundations**
1. What WhatsApp on Twilio is, and where it shows up
2. The 24-hour customer service window
3. Templates and the Content API

**Part II: Set up**

4. Try it first: the Sandbox
5. Register a production sender
6. Messaging limits, quality and throughput
7. ISVs: Tech Provider, Embedded Signup and the Senders API

**Part III: Build**

8. Sending and receiving with Programmable Messaging
9. Usernames and BSUIDs
10. Verify over WhatsApp
11. Conversations (classic), Studio and Functions
12. WhatsApp in Flex
13. The AI products: Orchestrator, Memory, Intelligence, Agent Connect
14. WhatsApp Business Calling
15. Segment and Engage

**Part IV: Operate**

16. Pricing
17. Policy, opt-in and opt-out
18. Error codes and troubleshooting
19. Monitoring and events

**Part V: Capstone**

20. Capstone: your first WhatsApp conversation in 30 minutes

**Quizzes:** a 5-question review after each of Parts I–IV, plus a 12-question final exam after the capstone.

Appendix A: Numbers cheat sheet · Appendix B: Timeline 2023–2026 · Appendix C: Conflicts in the docs · Appendix D: Source index

---

# Part I: Foundations

## Chapter 1: What WhatsApp on Twilio is, and where it shows up

**Why it matters:** customers often think of WhatsApp as "SMS with blue ticks". It isn't. Meta owns the rules, the pricing, the review and the limits. Twilio is the pipe and the toolkit. Most surprises come from forgetting that.

### 1.1 Three WhatsApps
Meta has three WhatsApp products:

| Product | Who it's for | On Twilio? |
|---|---|---|
| **WhatsApp** (consumer app) | People | No |
| **WhatsApp Business app** | Small businesses on a phone | No |
| **WhatsApp Business Platform** (formerly the "WhatsApp Business API") | Businesses sending through software | **Yes** |

- Twilio resells only the **Business Platform**, as a Meta **Business Solution Provider (BSP)**.
- A number in use on the consumer or Business app can't be used on the Platform until that app account is deleted (Chapter 5).

### 1.2 The objects you need to know
| Object | What it is |
|---|---|
| **Meta Business Portfolio** | The business's container at Meta (formerly *Business Manager*; the IDs didn't change). Meta runs **Business Verification** against it. |
| **WABA** (WhatsApp Business Account) | Holds your senders and templates. Required before you can register a sender. |
| **WhatsApp sender** | A phone number attached to a WABA. It's the `From` of your messages. |
| **Display name** | The business name users see. Meta reviews it. |
| **Template** | A pre-approved message. It's the only thing you can send outside the 24-hour window (Chapter 3). |
| **Content template** (`HX…`) | Twilio's Content API object that holds a template, for WhatsApp and other channels. |

- **One Twilio account or subaccount maps to exactly one WABA.** You can't use several WABAs in one account. ISVs use one subaccount per customer (Chapter 7).

:::nugget WhatsApp's rules come from Meta, not Twilio
Meta approves the business, the display name and every template. It sets the messaging limits, the quality rating and the price. Twilio can't raise a limit, change a quality rating or override a template rejection. When a customer asks "can Twilio fix this?", the honest answer is usually "no, but here's what Meta looks at".
:::

### 1.3 WAME: the account model is being renamed
Meta's **WhatsApp Account Model Evolution (WAME)**:
- The "**Messaging Account**" replaces the WABA name. The ID stays the same.
- A new "**WhatsApp Account (WAAC)**" is tied to one phone number.
- One number can be shared across Messaging Accounts at different BSPs. Twilio recommends sharing only for outbound-only use or a temporary migration. For two-way traffic, register a new number, because inbound routing can fail.

You'll still see "WABA" almost everywhere in Twilio's docs, so this book uses it too.

### 1.4 Where WhatsApp shows up across Twilio
WhatsApp isn't one product. It's a channel that several products use:

| Product | What WhatsApp does there | Chapter |
|---|---|---|
| **Programmable Messaging** | The core: send and receive with `whatsapp:` addresses on the Messages API | 8 |
| **Content API** | Templates, buttons, lists, cards, carousels, flows | 3 |
| **Messaging Services** | WhatsApp senders in the sender pool, Advanced Opt-Out, Sticky Sender | 8 |
| **Verify** | OTP over WhatsApp with your own sender | 10 |
| **Conversations (classic)** | WhatsApp participants in multi-party, multichannel threads | 11 |
| **Studio** | WhatsApp flows, menus and bots | 11 |
| **Flex** | WhatsApp as a contact-center channel | 12 |
| **Conversation Orchestrator, Memory, Intelligence, Agent Connect** | AI agents and analytics on WhatsApp | 13 |
| **Programmable Voice** | WhatsApp Business Calling | 14 |
| **Event Streams** | Status, inbound and template-approval events | 19 |
| **Segment** | Twilio Messaging destination, Engage Events source | 15 |
| **Lookup** | **Nothing.** Lookup has no WhatsApp reachability data | 18 |
| **SendGrid** | **Nothing.** No WhatsApp capability | – |

:::nugget Lookup can't tell you who's on WhatsApp
None of Lookup v2's fields reports WhatsApp reachability. The only signal is reactive: a send fails with **63024** (not a WhatsApp user). Twilio also warns that running a WhatsApp-capability check without then sending gets your traffic marked as low quality. Check on the device (is WhatsApp installed?) before offering WhatsApp as an option.
:::

### 1.5 How it differs from SMS, at a glance
| | SMS (US) | WhatsApp |
|---|---|---|
| Who approves the sender | Carriers via TCR / toll-free review | Meta (business, display name) |
| Who approves message content | Carrier filters, after sending | Meta, **before** sending (templates) |
| When you can send anything | Any time, with consent | Only inside the 24-hour window. Otherwise, templates only |
| Opt-out | STOP keyword, handled by Twilio by default | User **blocks** you. STOP only works with Advanced Opt-Out |
| Delivery signal | `delivered` from carrier or handset | `delivered` *and* `read` |
| Throughput | Depends on sender type (1–225+ MPS) | 80 MPS per sender (400 for text on request) |
| Volume cap | Daily caps by trust tier (T-Mobile) | **Messaging limit**: unique users per 24 h, per portfolio |
| Identity | Phone number | Phone number **or** a username-based ID (BSUID) |

:::quiz
Q: A customer wants to use the WhatsApp number their sales team already uses on the WhatsApp Business app. What has to happen first?
A: The number's WhatsApp Business app account must be deleted. Twilio only supports the WhatsApp Business Platform, and a number can't be active on the app and the Platform at the same time. After deletion, the number can't go back to the app.
Q: How many WABAs can one Twilio subaccount use?
A: Exactly one. Twilio maps one account or subaccount to one WABA. An ISV serving many businesses needs one subaccount per business.
Q: Which Twilio product can tell you in advance whether a phone number is on WhatsApp?
A: None. Lookup has no WhatsApp field. You find out reactively when a send fails with 63024, and capability probing without sending is treated as low-quality traffic.
:::

:::console WhatsApp senders
- **New Console:** **Communications → Numbers & senders → WhatsApp** tab.
- **Legacy Console:** **Messaging → Senders → WhatsApp senders**.
- **What to look at:**
  - each sender's status, display name and its review status
  - the messaging limit and quality rating Twilio shows for the sender (they reflect the portfolio)
  - the sender's webhook settings and, if calling is set up, its **Voice Endpoint Configuration**
- **In Meta's WhatsApp Manager** (business.facebook.com): **Account tools → Messaging limits** shows the portfolio's limit and quality from Meta's side.
:::

## Chapter 2: The 24-hour customer service window

**Why it matters:** this is the rule that shapes everything else on WhatsApp: what you can send, what needs approval, and what it costs. Error **63016** is the single most common WhatsApp failure, and it's always this rule.

### 2.1 The rule
- When a user messages your business, a **customer service window** opens.
- It lasts **24 hours from the user's latest inbound message**. Every new message from the user restarts the 24 hours.
- **Inside the window:** you can send free-form text and media ("service messages"), and interactive messages such as list pickers and quick replies.
- **Outside the window:** you can only send an **approved template**, sent with `ContentSid` and `ContentVariables`.
- Sending free-form outside the window fails with **63016**.

:::nugget Only the customer opens the window
A template sent outside the window does *not* open one. If the customer doesn't reply, you're still template-only. If they reply, the window opens for 24 hours from that reply. Design notifications so a reply is easy: a quick-reply button is a good way to reopen the window.
:::

### 2.2 What needs a template, and what needs approval
| Window | Message | Template? | Meta approval? |
|---|---|---|---|
| Open | Text, including formatting | No | No |
| Open | Media | No | No |
| Open | Buttons, lists (Content templates) | Yes | No, except **coupon codes and carousels**, which always need approval |
| Closed | Anything | Yes | **Yes** |

- `twilio/list-picker` and `twilio/location` can never open a business-initiated conversation. Out of window they fail with 63016 even as templates.
- **Since April 1, 2025**, you can't send a template by pasting its text into `Body` and letting Twilio match it. That "Body matching" and the old Legacy WhatsApp Templates reached end of life. Out of window, use `ContentSid` or get 63016.

### 2.3 Free entry points
- A user who arrives through a **Click-to-WhatsApp ad** or a **Facebook Page call-to-action** button opens a special window.
- Reply within 24 hours and a **72-hour free entry point window** starts. Meta charges nothing on any message type during it. Twilio's per-message fee still applies.
- Inbound webhooks for these users carry `Referral*` fields, including `ReferralCtwaClid` for Meta's Conversions API (Chapter 8).

### 2.4 Special cases
- **Sandbox:** sending `join <code>` opens a 24-hour window, but the Sandbox session itself expires after 3 days (Chapter 4).
- **Conversations (classic) with two WhatsApp participants:** *both* must have messaged in before free-form works to each side (Chapter 11).
- **AI providers** (general-purpose AI assistants and LLM platforms) pay Meta for every outbound non-template message, even inside the window. Ordinary businesses aren't affected.

Try it. Open a window, move the clock, and send different message types. Watch for 63016, 63049 and the billing category of each send:

:::widget whatsapp-window
:::

:::quiz
Q: A customer messaged at 9:00 on Monday and again at 17:00. Until when can you send free-form messages?
A: Until 17:00 on Tuesday. The window runs 24 hours from the customer's latest inbound message, not the first.
Q: Your utility template reached the customer, but they haven't replied. Can you follow up with a free-form message?
A: No. A template doesn't open the window. Only an inbound message from the customer does. A follow-up has to be another approved template.
Q: Which two interactive types can't be used to start a conversation, even as templates?
A: `twilio/list-picker` and `twilio/location`. Out of window, both fail with 63016.
:::

## Chapter 3: Templates and the Content API

**Why it matters:** templates are how a business starts every conversation. Their category decides the price, whether US users receive them, and which limits apply. Their approval decides whether you can send at all.

### 3.1 The Content API
- Every WhatsApp template on Twilio is a **Content template** with an `HX…` SID, created in the **Content Template Builder** (Console) or the **Content API** (`content.twilio.com/v1/Content`).
- The same template can carry several **types**, so one `HX` can work on WhatsApp, SMS and RCS.
- WhatsApp approval is a separate step: `POST /v1/Content/{HX}/ApprovalRequests/whatsapp` with a `name` and `category`.
- Send it with `ContentSid=HX…` and `ContentVariables` as a JSON string, for example `{"1":"Joe","2":"O12235234"}`. **Remove `Body` and `MediaUrl`** when you send a template.
- Since September 4, 2024, Content templates **don't need a Messaging Service**. A plain WhatsApp `From` works.
  - ⚠️ **CONFLICT:** the templates tutorial's table still says a Messaging Service is "Required", but its own examples send `ContentSid` with a plain `From`.

```python title="Send an approved template (Python)"
import json, os
from twilio.rest import Client

client = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])
msg = client.messages.create(
    from_="whatsapp:+15551230000",           # your WhatsApp sender
    to="whatsapp:+15557654321",
    content_sid="HXxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    content_variables=json.dumps({"1": "Joe", "2": "O12235234"}),
)
print(msg.sid, msg.status)
```

### 3.2 Categories
Meta assigns every template a category "at its sole discretion", and can **re-categorize** it later:

| Category | What it's for | Notes |
|---|---|---|
| **Authentication** | One-time passcodes | Meta fixes the body text. A **copy-code** button is required. Verify creates these for you (Chapter 10) |
| **Utility** | Confirms, changes or updates an existing transaction, account, billing or payment | Must relate to something the user did or agreed to |
| **Marketing** | Everything else: promotions, offers, informational updates, invitations to respond | **Mixed utility and marketing content counts as Marketing** |

- Templates not triggered by an explicit user request will *probably* be classed as Marketing.
- Free-form messages inside the window aren't templates. Meta calls them **service** messages, and since October 1, 2026 they have their own price (Chapter 16).

:::nugget Mixed content is marketing
"Your order shipped! Use SAVE10 for 10% off next time" is a Marketing template. One promotional sentence changes the category, which changes the price and means the message won't reach US numbers at all (63049). Keep utility templates purely transactional, and send promotions separately.
:::

Sort these the way Meta most likely would:

:::widget whatsapp-category
:::

### 3.3 Content types on WhatsApp
| Content type | In window | Out of window |
|---|---|---|
| `twilio/text` | Allowed | Needs approval |
| `twilio/media` | Allowed | Needs approval |
| `twilio/quick-reply` | Allowed | Needs approval |
| `twilio/call-to-action` | Approval may be needed, depending on buttons | Needs approval |
| `twilio/card`, `whatsapp/card` | Approval may be needed, depending on buttons | Needs approval |
| `twilio/list-picker` | Allowed | **Not supported** |
| `twilio/location` | Allowed | **Not supported** |
| `twilio/carousel` | Needs approval | Needs approval |
| `twilio/catalog` | Allowed | Needs approval |
| `twilio/pay` | Allowed | Needs approval |
| `twilio/flows`, `whatsapp/flows` | Needs approval | Needs approval |
| `whatsapp/authentication` | Needs approval | Needs approval |

- **Buttons:** titles up to 25 characters on WhatsApp. Standard templates allow up to 5 quick replies and 2 URL buttons (August 2024 changelog). No variables in quick-reply buttons on business-initiated templates, and no `wa.me` links in buttons.
- **API-only types:** location, pay and flows can only be created through the API, not the Template Builder.
- **Call-to-action extras:** `REQUEST_CONTACT_INFO` asks a username-only user for their phone number (Chapter 9). `VOICE_CALL` and `VOICE_CALL_REQUEST` are for calling (Chapter 14).
- **Flows:** `twilio/flows` are built in Twilio (up to 10 screens). `whatsapp/flows` are built in Meta and referenced by `flow_id`. Both need an approved Utility or Marketing template, and neither is HIPAA or PCI eligible.

### 3.4 Approval and statuses
- **Statuses:** Unsubmitted → Received → Pending → **Approved** or **Rejected**. Approved templates can later be **Paused** or **Disabled**.
- **Review time:** ⚠️ **CONFLICT.** "Most within minutes" (templates tutorial), "up to 24 hours" (content-types page), "up to 48 hours" (Help Center). Plan for 48.
- **Pausing:** negative user feedback pauses a template for **3 hours**, then **6 hours**, and the third time it's **disabled permanently**. Sends to a paused or disabled template fail.
- **Alerts:** 63040 rejected, 63041 paused, 63042 disabled, 63046 approved (a warning-level notice).
- **Event Streams:** since July 27, 2026, `com.twilio.messaging.template.approval.updated` delivers status and category changes in real time (Chapter 19).

**Rules that cause most rejections:**
- Names: lowercase letters, numbers and underscores only.
- Variables: sequential from `{{1}}`, never adjacent, never at the start or end of the body.
- No more than 2 consecutive newlines or 4 consecutive spaces.
- No more than 10 emojis.
- No `wa.me` links. No gambling-sounding words ("raffle", "win a prize").
- Vague or duplicate content. Media headers need a sample.
- You can't edit a submitted template. A deleted template's name can't be reused for **30 days**.
- Limit: **6,000 translations** per account (the old 250 and 1,500 limits are gone).

Check a draft before you submit it. The starting draft breaks most of the rules:

:::widget whatsapp-template
:::

### 3.5 Direct Send (public beta)
- **Utility templates only.** Meta reviews them *after* sending instead of before.
- Submit the approval request with `direct_send=true`, and optionally `send_ttl_seconds` (30–43,200).
- Supports text, media (since December 4, 2026), up to 2 URL buttons and 10 quick replies. No emojis.
- Meta decides who's eligible. Errors to watch: **63041** (paused), **63056** (not available for the account), **63121** (name conflict).
- Priced the same as Utility.

:::console Content templates
- **Legacy Console:** **Messaging → Content Template Builder**. In the new Console, search for **Content Template Builder**.
- **What to look at:**
  - each template's **WhatsApp approval status** and **category** (it can differ from what you requested)
  - templates named `verify_auto_created`: Verify made these. Don't edit, duplicate or delete them (Chapter 10)
  - the template's types: one `HX` can carry WhatsApp, SMS and RCS variants
- **Quality and pausing:** Meta's **WhatsApp Manager → Message templates** shows each template's quality.
:::

:::quiz
Q: Your template shows "Approved" but its category is now Marketing, though you submitted it as Utility. What happened, and what changes?
A: Meta re-categorized it, which it may do at any time. It's now priced as Marketing, US (+1) numbers won't receive it (63049), and it counts toward Meta's per-user marketing frequency caps. Rewrite it as a purely transactional template if it's really Utility.
Q: Name three body rules that commonly get templates rejected.
A: Any three of: non-sequential variables; adjacent variables; a variable at the start or end; more than 2 consecutive newlines or 4 consecutive spaces; more than 10 emojis; `wa.me` links; gambling-sounding words; vague or duplicate content.
Q: A template was paused for the second time. What happens if it gets another wave of negative feedback?
A: It's disabled permanently. Pauses run 3 hours, then 6 hours, then the template is deactivated. You'd need a new template.
:::

## Quiz: Part I review

Five questions on Chapters 1–3.

:::exam
MC: What does Twilio sell for WhatsApp?
- [ ] The WhatsApp Business app
- [x] The WhatsApp Business Platform, as a Meta Business Solution Provider
- [ ] Both the Business app and the Platform
- [ ] Its own WhatsApp-compatible network
EXPLAIN: Twilio resells only the Business Platform (formerly the WhatsApp Business API). The consumer app and the Business app aren't on Twilio.
REF: 1

FILL: The customer service window lasts ___ hours from the user's latest inbound message.
ANSWER: 24 | twenty-four | twenty four
EXPLAIN: Each inbound message restarts the 24 hours. Outside it, you can only send approved templates.
REF: 2

MC: Since April 1, 2025, what happens if you paste an approved template's text into `Body` and send it outside the window?
- [ ] Twilio matches it to the template and delivers it
- [x] It fails with 63016
- [ ] It's delivered as a marketing message
- [ ] It's queued until the customer replies
EXPLAIN: Body matching and Legacy WhatsApp Templates reached end of life on April 1, 2025. Out of window, send `ContentSid` and `ContentVariables`.
REF: 3

MULTI: Which can you send inside an open window without Meta approval? Select all that apply.
- [x] Free-form text
- [x] An image
- [x] A quick-reply Content template
- [ ] A carousel
EXPLAIN: In-window text, media and most interactive templates need no approval. Carousels and coupon codes always need approval.
REF: 3

MC: A template says "Your order shipped! Use SAVE10 for 10% off your next order." Which category will Meta most likely assign?
- [ ] Utility
- [x] Marketing
- [ ] Authentication
- [ ] Service
EXPLAIN: Mixed utility and marketing content counts as Marketing.
REF: 3
:::

---

# Part II: Set up

## Chapter 4: Try it first: the Sandbox

**Why it matters:** production senders need Meta's business review, which takes days to weeks. The Sandbox lets a developer send and receive WhatsApp messages in minutes, on a shared Twilio number.

### 4.1 How it works
- A shared number, **+1 415 523 8886**, with the Twilio logo.
- Each user joins by sending `join <your-code>` to it. That opens a 24-hour window.
- The **Sandbox session expires 3 days after joining**. Users must send `join` again.
- Activate it in the **legacy Console** only. The new Console doesn't have the Sandbox. Trial accounts there use **Try out WhatsApp** instead.

### 4.2 Limits
- You can only message users who have joined. Anyone else fails with **63015**.
- Throughput: about **1 message every 3 seconds**. No load testing.
- Only **3 pre-approved templates** (appointment reminder, order notification, verification code). No custom templates outside the window.
- It may be restricted in some countries, for example Brazil and Indonesia.
- Trial accounts get **100 free WhatsApp messages**. After that, Sandbox messages are billed at standard rates.
- **On a WhatsApp trial**, Twilio Functions, Proxy and TwiML Bins aren't supported, direct TwiML replies aren't supported, and only Twilio-provided ContentSids can be sent.

:::nugget The Sandbox is for wiring, not for testing scale or approval
Use it to prove webhooks, status callbacks, button payloads and your code paths. It tells you nothing about template approval, display-name review, messaging limits or throughput. Those only exist on a real sender, so start the real registration in parallel (Chapter 5).
:::

:::console Sandbox
- **Legacy Console:** **Messaging → Try it out → Send a WhatsApp message**. The page shows your `join` code and the pre-approved templates.
- **Sandbox settings:** the **When a message comes in** and **Status callback URL** fields. Point them at a request bin (for example webhook.site) to see what Twilio sends.
- **New Console (trial accounts):** **Try out WhatsApp**.
- **What to look at:** who has joined, and when their 3 days run out.
:::

:::quiz
Q: A tester joined the Sandbox on Monday. On Friday your sends to them fail with 63015. Why?
A: The Sandbox session expires 3 days after joining. They need to send `join <code>` again.
Q: Can you test your own custom marketing template on the Sandbox?
A: Not outside the window. The Sandbox has only three pre-approved templates. Custom templates need a real sender and Meta approval.
:::

## Chapter 5: Register a production sender

**Why it matters:** this is the critical path for every WhatsApp project. Business Verification can take weeks, and a display-name rejection quietly caps a number at 250 business-initiated messages a day.

### 5.1 Prerequisites
- An **upgraded** (paid) Twilio account.
- **Admin access** to a Meta Business Portfolio. You can create one during sign-up.
- A phone number that:
  - can receive an SMS or voice call for the OTP (Twilio or non-Twilio)
  - **isn't already registered on WhatsApp**: check with a `wa.me/<number>` link, your contacts, or error **63110**
  - isn't IVR-only or outbound-only
- Meta allows only **10 registration attempts per number per rolling 72 hours** (Meta 133016, Twilio 20249).

### 5.2 Self Sign-up, step by step
1. In the Console, open the WhatsApp senders page and choose **Create new sender**.
2. Pick the number, then **Continue with Facebook**. Meta's **Embedded Signup** opens in a popup.
3. In the popup: select or create the **Business Portfolio**, create a **new WABA**, and fill in the business profile (display name, category, optional description and website).
4. For a non-Twilio number, enter the OTP sent by SMS or voice.
5. Back in Twilio, the sender goes online. Twilio says creating a sender takes about an hour.

**Gotchas**
- Keep both windows open, use the same browser, and don't share the popup URL.
- A Twilio number that only has voice: route the OTP call through the voicemail Twimlet to email.
- **Don't select a WABA created outside Twilio.** If the business already has one with another provider, create a new one for Twilio. For a full move from another BSP, see 5.6.
- Every additional sender must reuse the **same portfolio and WABA**, or you get an error such as **63101**.

:::nugget Start Business Verification on day one
Without verification, a portfolio is capped at 2 numbers and a 250-user messaging limit, and can't request a green check or WhatsApp calling. Verification is free, but it can take "several weeks" (Verify's docs say 1–2 weeks on average). It's the longest pole in most WhatsApp projects, so kick it off before any code is written.
:::

### 5.3 Number and WABA caps
| Portfolio state | Limit |
|---|---|
| Unverified | Max **2** numbers |
| Verified | **20** numbers; 50 by support ticket; more on appeal |
| Verified | 20 WABAs |
| Official Business Account | Up to 1,000 WABAs |
| Onboarded before January 2023 | Exempt |

⚠️ **CONFLICT:** the key-concepts page says WhatsApp "sets no limit on how many WABAs a business can own", which contradicts the 20 and 1,000 caps above.

### 5.4 Business Verification, display names and the green check
**Business Verification**
- Free, and **not** the same thing as the paid "Meta Verified" subscription.
- Needed to move to production limits, go past 2 senders, enable calling and request an OBA.

**Display name**
- Meta reviews the name after registration. Rejections come back as **63060**: personal names, unrelated brands, odd formatting or mismatched branding. Twilio can't retrieve Meta's reason.
- **A rejected name caps the number at 250 business-initiated messages per 24 hours**, and Meta may disconnect it.
- **Since November 18, 2026**, you can change the name yourself in the Console or the Senders API, without a ticket:
  - Only a name that's **Approved** or **Rejected** can be changed, not one that's Pending.
  - Allow at least 30 minutes for the result.
  - ⚠️ **CONFLICT:** an older profile doc says changes are allowed "once every 30 days" by ticket. Whether a 30-day limit still applies isn't documented.

**How the name shows to users** (priority order): the user's saved contact name, then the verified or OBA name, then the username, then the phone number.

**Official Business Account (OBA, green check)**
- Granted per sender, at Meta's sole discretion. It needs a verified business, 2FA, and press or independent coverage of a notable brand. Facebook or Instagram verification doesn't help.
- Benefits: green checkmark, business name instead of the number, and clickable links ("known sender").
- Apply in **WhatsApp Manager → Phone numbers → Official business account → Submit request**.

### 5.5 Keep the sender alive
- Meta **locks senders with no traffic for about 30 days**. Sends then fail with **63051**.
- Fix: re-register through Self Sign-up or the API. Prevention: send at least one message every 30 days on every sender.

### 5.6 Migrating in
| From | What to do |
|---|---|
| WhatsApp or WhatsApp Business app | Delete the app account first. The number can't go back to the app |
| Another BSP or Meta's Cloud API directly | Verified portfolio, approved source WABA with a payment method, **2FA turned off**. Re-register in a **new** Twilio WABA under the **same portfolio** |
| Another Twilio account | Through Support. Requires a verified business |

- **What carries over:** display name, messaging tier, quality rating, OBA status and templates.
- **Templates are duplicated and re-reviewed**, so some may come back REJECTED. Template quality shows UNKNOWN for 24 hours.
- The data-localization region must match. Errors to know: **63059** (number now in a different WABA), **63112** (2FA still on, or the WABA is disabled or pending verification).

:::console Register a sender
- **New Console:** **Communications → Numbers & senders → WhatsApp** tab → **Create new sender**. **Legacy Console:** **Messaging → Senders → WhatsApp senders → Create new sender**.
- **Meta side:** **business.facebook.com → Security Center** for Business Verification status, and **WhatsApp Manager → Phone numbers** for display-name status and OBA requests.
- **What to look at:** the sender's status, its display-name review status, and which portfolio and WABA it sits in (every sender in the account must share them).
:::

:::quiz
Q: A new sender's display name was rejected. What's the practical impact, and what can you do?
A: The number is capped at 250 business-initiated messages per 24 hours and may be disconnected. Since November 18, 2026, you can change the name yourself in the Console or Senders API (it must be Approved or Rejected, not Pending), following Meta's display-name guidelines.
Q: Why might a sender that worked fine in January fail with 63051 in March?
A: Meta locks senders with no traffic for about 30 days. Re-register it, and send at least one message every 30 days in future.
Q: A customer is moving from another BSP. What carries over, and what's the risk with templates?
A: Display name, tier, quality, OBA status and templates carry over. Templates are duplicated and re-reviewed, so some can come back rejected. Template quality reads UNKNOWN for 24 hours.
:::

## Chapter 6: Messaging limits, quality and throughput

**Why it matters:** WhatsApp has two different ceilings, and customers mix them up. *Messaging limits* cap how many people you can start conversations with each day. *Throughput* caps how fast you can send. Both fail with the same error code, 63018.

### 6.1 Messaging limits
- **What's counted:** unique users you message **outside** a customer service window in a rolling 24 hours. Replies inside an open window don't count.
- **Since October 7, 2025, the limit belongs to the business portfolio**, not to each number. Every sender shares it. Existing portfolios inherited their highest number's limit, and new numbers get the portfolio's limit immediately.
- **Tiers:** **250 → 2,000 → 10,000 → 100,000 → Unlimited**.
- **Leaving 250** takes one of two scaling paths, then a Meta quality review:
  - complete **Business Verification**, or
  - deliver **2,000 out-of-window messages to unique users within 30 days**, using high-quality templates.
- **Above 2,000:** Meta moves you up one tier **within 6 hours** (it used to be 24) if quality is high and you used **at least half your limit in the last 7 days**.
- **Over the limit:** sends fail with **63018**. New conversations can start as active ones end.
- Twilio can't raise a limit or change a quality rating.

⚠️ Older material (including the Japanese Help Center article) still shows the pre-2025 model: per-number tiers of 250 / **1K** / 10K / 100K counted in "business-initiated conversations". The 1K tier no longer exists.

:::nugget The limit is shared by the whole portfolio
Adding numbers no longer adds capacity. Since October 2025, ten senders in one portfolio share one messaging limit. To reach more people, raise the tier (verify, keep quality high, use at least half the limit) rather than adding numbers. More senders only help with *throughput*.
:::

### 6.2 Quality rating
- Based on the **last 7 days** of user feedback, weighted toward recent days: blocks, reports, mutes, archives, and the reasons users give when they block.
- Low quality stops tier upgrades and pauses templates.
- What improves it, per Meta: message only opted-in users, personalize, avoid open-ended "welcome" messages, and watch frequency.
- ⚠️ **Undocumented:** exactly what happens to the tier when quality drops since the October 2025 portfolio change. Twilio's current article doesn't say.

### 6.3 Throughput
- **80 MPS per sender** by default. Text and media share one queue.
- **Text-only up to 400 MPS on request.** Media stays at 80.
- Excess messages queue for up to **10 hours**. Anything that would push the queue past that is rejected.
- To go beyond one sender's throughput, put several WhatsApp senders in a **Messaging Service** pool (Chapter 8).
- Throughput drops with large media, slow media URLs, and heavy inbound traffic on the same sender. Open a ticket before a big event.

⚠️ **CONFLICT:** the Messaging booklet quotes a Help Center figure of 10 MPS text and 1.5 MPS media. The current WhatsApp docs and the queue table say 80 MPS. Use 80.

### 6.4 Marketing frequency caps
- Separately from all of the above, **Meta caps how many marketing templates each user receives**, based on that user's engagement and how full their inbox is.
- Marketing templates sent inside an open window don't count.
- Blocked sends fail with **63049**. Don't retry immediately; back off with increasing intervals. Twilio can't lift the cap.
- Two levers help: accepting Meta's **Marketing Messages API** terms (Meta reports up to 9% better marketing delivery, with no code change), and **Max Price** bidding (Chapter 16).

| Ceiling | Measured as | Error | Who can change it |
|---|---|---|---|
| Messaging limit | Unique users outside a window per 24 h, per portfolio | 63018 | Meta (tier upgrades) |
| Throughput | Messages per second per sender | 63018 | Twilio (400 MPS text on request) |
| Marketing cap | Marketing templates per user | 63049 | Nobody; back off |
| US marketing block | Any marketing template to +1 | 63049 | Nobody; use SMS |

:::console Limits and quality
- **Twilio Console:** the WhatsApp senders page shows each sender's messaging limit and quality. The Senders API exposes it as `messaging_limit` (it reflects the portfolio).
- **WhatsApp Manager:** **Account tools → Messaging limits** for the portfolio limit and quality history.
- **Marketing Messages API terms:** **WhatsApp Manager → Overview → Alerts**.
- **What to look at:** current tier, quality rating, and whether last week's usage was at least half the limit (needed for the next upgrade).
:::

:::quiz
Q: A customer added three more WhatsApp numbers to send a bigger campaign, but still hits 63018 at the same point. Why?
A: Since October 7, 2025, messaging limits are per business portfolio, so all senders share one limit. Extra numbers add throughput, not messaging-limit capacity. They need a higher tier.
Q: What are the two ways to move up from the 250 tier?
A: Complete Meta Business Verification, or deliver 2,000 out-of-window messages to unique users in 30 days with high-quality templates. Meta then reviews quality before scaling.
Q: 63018 can mean two different things. What are they?
A: Throughput (over 80 MPS per sender) or the portfolio's messaging limit (too many unique users outside a window in 24 hours). It can also mean too many messages to one user.
:::

## Chapter 7: ISVs: Tech Provider, Embedded Signup and the Senders API

**Why it matters:** a software platform that offers WhatsApp to its own customers can't click through Self Sign-up for each one. Meta requires the ISV to become a **Tech Provider** and embed Meta's signup in the ISV's own app.

### 7.1 The model
1. The ISV joins Meta's **Tech Provider program** and embeds **Embedded Signup (ESU)** in its app. Twilio's own Self Sign-up is an ESU too.
2. The ISV's customer picks a number (chosen **before** ESU starts), then creates or selects their portfolio and WABA in the ESU popup.
3. The ISV registers the sender through Twilio's **Senders API**. It makes no Meta API calls itself.

- The program is free. Meta bills Twilio, not the ISV.
- **Onboarding cap:** 200 new customers per rolling 7 days.

### 7.2 Becoming a Tech Provider
**Prerequisites:** the ISV's own WhatsApp sender (via Self Sign-up), a verified portfolio, and 2FA.

**Part 1: the Meta app**
- Create a **new** Meta app: use case "Other", type "Business". Don't put "WhatsApp" in the name or icon.
- Add the WhatsApp product, and accept the Tech Provider terms as an "Independent Tech Provider".
- Request advanced access to `whatsapp_business_messaging` and `whatsapp_business_management`. Each needs a screen recording, with no audio.
- App Review, then **Access Verification** (about 5 business days).

**Part 2: the Twilio Partner Solution**
- Open a Twilio support ticket with the app set to **Live** and its App ID.
- Twilio sends a Partner Solution request within 1–2 business days. Accept it and save the **Partner Solution ID**.
- Parts 1 and 2 together typically take **3–4 weeks**.
- Known gap: the Partner Solution can't yet be added to WABAs created through Twilio Self Sign-up ("future release").

**Part 3: Embedded Signup v4**
- Login variation "WhatsApp Embedded Signup", products **Cloud API** plus **Marketing Messages API**.
- Load the Facebook SDK and call `FB.login` with your `config_id` and `extras.setup.solutionID`. Capture `waba_id` and `phone_number_id` from the FINISH event.
- ESU v4 went GA on **September 30, 2026**, because Meta deprecated older versions. **Configuration IDs created before v4 must be recreated.**
- v4 removed `only_waba_sharing`, so Twilio SMS numbers now need an OTP during ESU. Capture it through the number's **SmsUrl**, not the WhatsApp sender's webhook.

### 7.3 Subaccounts and the Senders API
- **One subaccount per customer business**, with exactly one WABA each. WhatsApp doesn't allow different businesses' senders in the same WABA.
- The Senders API went GA on **November 19, 2025**. It creates, verifies, fetches, updates and deletes senders.
- Call it **with the subaccount's credentials**:

```bash title="Register a sender in a customer's subaccount"
curl -X POST https://messaging.twilio.com/v2/Channels/Senders \
  -u $SUBACCOUNT_API_KEY:$SUBACCOUNT_API_SECRET \
  -H "Content-Type: application/json" \
  -d '{
    "sender_id": "whatsapp:+15551230000",
    "configuration": { "waba_id": "123456789012345" },
    "profile": { "name": "Owl Outfitters" }
  }'
# Add webhook settings too (status callbacks are POST only). Check field names in the Senders API reference.
# Returns an XE... SID with status OFFLINE. Poll it until it's ONLINE.
```

- `configuration.waba_id` is needed for the **first** sender only. The account-to-WABA mapping then persists until every sender is deleted.
- Registration is **asynchronous**. Poll the `XE…` sender until it's `ONLINE`.
- Errors you'll meet:
  - **63102:** the account is already linked to another WABA. Delete all its senders or use a new subaccount.
  - **63103:** a payment method can't be assigned (for example, a WABA made elsewhere). Create a new WABA in Twilio.
  - **63104:** the WABA has the maximum number of phone numbers.

⚠️ The API overview page still says ISVs "request to have WhatsApp numbers registered by Twilio's Operations team". That's stale; the Tech Provider docs make it self-service through the Senders API.

:::nugget Pick the number before Embedded Signup starts
ESU returns only a `phone_number_id`, not the number you meant. If the customer picks or types a number inside the popup, you can't reliably match it back. Assign the Twilio number first, pass it into the flow, and capture its OTP on that number's SmsUrl.
:::

:::console ISV setup
- **Meta:** **developers.facebook.com → My Apps** for the app, permissions and App Review. **Business Settings** for the Partner Solution request.
- **Twilio:** **Account → Subaccounts** to create one per customer. Each subaccount's WhatsApp senders page then shows only that customer's senders.
- **What to look at:** that each subaccount has exactly one WABA, and which ESU configuration ID your app uses (it must be v4).
:::

:::quiz
Q: Why does an ISV need one subaccount per customer business for WhatsApp?
A: Twilio maps one account or subaccount to exactly one WABA, and WhatsApp doesn't allow different businesses' senders in the same WABA. Linking a second WABA fails with 63102.
Q: An ISV's ESU flow broke in October 2026 after working for a year. What's the likely cause?
A: Meta deprecated older Embedded Signup versions, and ESU v4 went GA on September 30, 2026. Configuration IDs created before v4 must be recreated, and v4 removed `only_waba_sharing`.
Q: The Senders API returned status OFFLINE. Is that an error?
A: No. Registration is asynchronous. Poll the XE sender until it's ONLINE.
:::

## Quiz: Part II review

Five questions on Chapters 4–7.

:::exam
MC: How long does a Sandbox session last after a user sends `join`?
- [ ] 24 hours
- [x] 3 days
- [ ] 7 days
- [ ] Until the account is upgraded
EXPLAIN: The Sandbox session expires 3 days after joining, and messages to users who haven't joined (or whose join expired) fail with 63015.
REF: 4

MULTI: What does a portfolio need Business Verification for? Select all that apply.
- [x] Registering more than 2 numbers
- [x] Enabling WhatsApp Business Calling
- [x] Requesting an Official Business Account
- [ ] Using the Sandbox
EXPLAIN: Unverified portfolios are capped at 2 numbers and can't get the 2,000 limit needed for calling or request an OBA. The Sandbox needs none of this.
REF: 5

FILL: Since October 7, 2025, messaging limits belong to the business ___, not to each number.
ANSWER: portfolio | business portfolio
EXPLAIN: All senders in the portfolio share one limit, so adding numbers doesn't add messaging-limit capacity.
REF: 6

MC: A sender hasn't sent anything for about a month and now fails with 63051. What fixes it?
- [ ] Wait 24 hours
- [ ] Raise the messaging limit
- [x] Re-register the sender
- [ ] Re-approve its templates
EXPLAIN: Meta locks senders after about 30 days without traffic. Re-register through Self Sign-up or the Senders API.
REF: 5

MC: An ISV's customer types a new number into the Embedded Signup popup. What's the problem?
- [ ] ESU can't create WABAs
- [x] ESU returns only a phone_number_id, so the ISV can't reliably match it to the number
- [ ] The number must be a toll-free number
- [ ] Nothing; that's the recommended flow
EXPLAIN: Assign the number before ESU starts. ESU only returns `phone_number_id`.
REF: 7
:::

---

# Part III: Build

## Chapter 8: Sending and receiving with Programmable Messaging

**Why it matters:** this is the core API that everything else builds on. If you know the Messages API for SMS, you already know 80% of it. This chapter covers the other 20%.

### 8.1 Addressing
- Use the normal Messages API with **`whatsapp:` on both sides**: `From=whatsapp:+15551230000`, `To=whatsapp:+15557654321`.
- A mismatch (one side prefixed, the other not) fails with **21910**.
- You can also send `To=whatsapp:CC.<BSUID>` to a username-only user (Chapter 9).

```python title="Free-form reply inside the window"
msg = client.messages.create(
    from_="whatsapp:+15551230000",
    to="whatsapp:+15557654321",
    body="Thanks! Your refund was processed today.",
    media_url=["https://example.com/receipt.pdf"],      # optional, one item per message
    status_callback="https://example.com/twilio/status",
)
```

### 8.2 Receiving: the inbound webhook
Same format as SMS (form-encoded POST), with `whatsapp:` addresses, plus WhatsApp-specific fields:

| Field | What it holds |
|---|---|
| `ProfileName` | The user's WhatsApp profile name |
| `WaId` | Usually the phone number without the `+` |
| `ButtonText`, `ButtonPayload` | Which quick-reply button was tapped (also used for calling permission) |
| `MessageType` | For example `interactive` |
| `Forwarded`, `FrequentlyForwarded` | Forwarding flags |
| `MediaUrl0`, `MediaContentType0` | The media item |
| `OriginalRepliedMessageSid`, `OriginalRepliedMessageSender` | The message being replied to (if it was sent in the last 7 days) |
| `ExternalUserId`, `ParentExternalUserId`, `Username` | Username identity (Chapter 9) |
| `ReferralBody`, `ReferralHeadline`, `ReferralSourceId`, `ReferralSourceType`, `ReferralSourceUrl`, `ReferralMedia*`, `ReferralNumMedia`, `ReferralCtwaClid` | Click-to-WhatsApp ad details. `ReferralCtwaClid` feeds Meta's Conversions API |

```python title="Reply to a button tap (Flask + TwiML)"
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse

app = Flask(__name__)

@app.post("/whatsapp/inbound")
def inbound():
    payload = request.form.get("ButtonPayload")         # set when a quick-reply button was tapped
    name = request.form.get("ProfileName", "there")
    resp = MessagingResponse()
    if payload == "confirm":
        resp.message(f"Thanks {name}, you're confirmed.")
    else:
        resp.message("Reply with a button above, or type HELP.")
    return str(resp)                                     # in-window, so free-form is fine
```

- TwiML replies are fully supported (not on a WhatsApp *trial*; see Chapter 4).
- **Validate the `X-Twilio-Signature` header**, as with SMS webhooks.

### 8.3 Statuses
- `queued → sent → delivered → read`, or `failed` / `undelivered`.
- **`read` is WhatsApp-specific** (RCS has it too). It's sent when the user opens the message and has read receipts on.
- The Health Score's **Read Receipt Rate** ignores reads within 1 second of delivery as bot activity.

:::nugget "read" is the best signal you'll get
SMS stops at `delivered`, and even that can be soft. WhatsApp tells you when the message was opened. Store `read` timestamps from status callbacks: they show which templates people actually engage with, which matters for quality ratings and for marketing frequency caps.
:::

### 8.4 Media and text
- **One media item per message.** No caption or filename for documents.
- **Formats:**
  - images JPG/JPEG/PNG (WEBP for stickers only)
  - audio OGG (Opus, outbound), AMR, 3GP, AAC, MPEG
  - documents PDF, DOC, DOCX, PPTX, XLSX
  - video MP4 (H.264 + AAC), and contacts as vCard
- The `Content-Type` header served at `MediaUrl` must match the file.
- **Size:** ⚠️ **CONFLICT.**
  - The media guidance and accepted-MIME pages say 20 MB total, with images at 5 MB.
  - The API overview, error 11751, and the Conversations and Flex limits say 16 MB.
  - Older TwiML tutorials say 5 MB.
  - Plan for **16 MB**, and 5 MB for images.
- **Text:** the Twilio API takes up to 1,600 characters. A Help Center article gives 1,024 for non-template messages and 550 for templates (with 10 emojis). That may be dated, so check before quoting.
- Links in free-form messages render previews.

### 8.5 Typing indicators (public beta)
- `POST https://messaging.twilio.com/v3/Indicators/Typing.json` with `channel=whatsapp` and the inbound message's `messageId` (SM or MM SID).
- It shows "typing…" for up to 25 seconds or until your reply arrives, and it **also marks the inbound message as read**.
- Not HIPAA or PCI eligible.

```bash title="Show a typing indicator while your bot thinks"
curl -X POST https://messaging.twilio.com/v3/Indicators/Typing.json \
  -u $TWILIO_ACCOUNT_SID:$TWILIO_AUTH_TOKEN \
  --data-urlencode "channel=whatsapp" \
  --data-urlencode "messageId=SMxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

### 8.6 Messaging Services
- WhatsApp senders can sit in a Messaging Service's **sender pool** next to SMS numbers. A WhatsApp sender is chosen **only** when `To` starts with `whatsapp:`. A WhatsApp `To` with no WhatsApp sender in the pool fails with 21910.
- A pool of WhatsApp senders lets you go beyond 80 MPS per sender.
- To pin a specific sender but keep service features, pass `MessagingServiceSid` **and** `From`.
- **Sticky Sender** applies to WhatsApp since November 17, 2026.
- **Advanced Opt-Out** applies STOP-style keywords to WhatsApp senders (Chapter 17). It can't see or change blocks.
- **Fallback URL:** Twilio calls it with `ErrorCode` and `ErrorUrl` when your main webhook fails.
- **Bulk Messaging** (Comms API) supports WhatsApp Content templates in beta since August 14, 2026, with WhatsApp→SMS and RCS→WhatsApp fallback.

:::console Sender webhooks and Messaging Services
- **Sender webhooks:** open the sender on the WhatsApp senders page (Chapter 1 card). Set **Webhook URL for incoming messages**, the **Fallback URL** and the **Status callback URL**. If the sender is in a Messaging Service, the service's **Integration** settings decide which webhook wins.
- **Messaging Services:** **Communications → Messaging → Services** (new) or **Messaging → Services** (legacy) → **Sender Pool → Add Senders → WhatsApp number**.
- **Logs:** **Monitor → Logs → Messaging**, filtered to a WhatsApp sender. Each message shows its status (including `read`) and the Request Inspector.
:::

:::quiz
Q: Your send fails with 21910. What's the first thing to check?
A: The `whatsapp:` prefix. It has to be on both `From` and `To`. If you're sending through a Messaging Service, check that the pool contains a WhatsApp sender.
Q: Which inbound field tells you a user tapped your "Confirm" quick-reply button?
A: `ButtonPayload` (with `ButtonText` holding the visible label). Branch on the payload, not the text.
Q: A customer wants more than 80 MPS on WhatsApp. What are the two options?
A: Request up to 400 MPS for text-only traffic (media stays at 80), or pool several WhatsApp senders in a Messaging Service. Neither raises the portfolio messaging limit.
:::

## Chapter 9: Usernames and BSUIDs

**Why it matters:** since mid-2026, WhatsApp users can hide their phone number behind a username. Any code that assumes "a WhatsApp user is a phone number" (CRM lookups, regexes, Flex screen pops, Segment identity) can break **silently**.

### 9.1 What a BSUID is
- A **Business-Scoped User ID**: one ID per (portfolio, user) pair, from Meta.
- Format `whatsapp:CC.<id>`, where CC is a country code and the ID is up to 128 alphanumeric characters (140 characters at most with the prefix).
- **Regenerated if the user changes their phone number.**
- **Only valid inside its own portfolio.** A BSUID from another portfolio fails.
- A **Parent BSUID** (`CC.ENT.<id>`, field `ParentExternalUserId`) works across linked portfolios. Request it from Support with the subject "Parent BSUID Request". Every portfolio must be verified with a 100K+ messaging limit and no active policy violations, and you need at least 2 linked portfolios.

### 9.2 Where it shows up
**Programmable Messaging webhooks**

| Situation | `From` / `To` | `ExternalUserId` |
|---|---|---|
| Phone number known | E.164 number | BSUID |
| Phone number hidden | **BSUID** | BSUID |

- `Username` is informational only. Never route on it.
- **Event Streams** fields are `externalUserId` and `parentExternalUserId`. You must **upgrade to the latest schema version** to receive them.
- The same rules apply to WhatsApp **calls**.

**Conversations (classic) and Flex**
- There's **no `From` and no `ExternalUserId`** in the Conversations model.
- `MessagingBinding.Address` and `Author` hold `whatsapp:+1555…` if a phone pairing exists, otherwise `whatsapp:US.ABC123…` (since July 20, 2026).
- E.164 parsing, phone regexes, phone-keyed CRM lookups and display formatting "fail silently" on BSUIDs rather than throwing an error.

**Studio**
- Messaging triggers may carry `From=whatsapp:US.ABC…` plus `ExternalUserId`. Sessions still work, but update downstream lookups.
- Conversations triggers: use `{{trigger.conversation.MessagingBinding.Address}}` and `{{trigger.conversation.Author}}`.

### 9.3 What still needs a phone number
- **Authentication templates** (one-tap, zero-tap and copy-code), so **Verify over WhatsApp can't reach a username-only user** (Chapter 10).
- Sender registration.
- To ask a username-only user for their number, use a call-to-action with **`REQUEST_CONTACT_INFO`**.

### 9.4 The contact book
- Meta stores the phone ↔ BSUID pair after any exchange, so a user who once shared their number keeps showing up by number.
- It's per portfolio. Since **March 16, 2026** it can be turned off, which **permanently deletes** the stored pairs.

### 9.5 Rollout
| Date | Event |
|---|---|
| Feb 18, 2026 | Twilio changelog warns BSUID handling is needed from June 2026 |
| Mar 16, 2026 | Contact-book opt-out available |
| Jun 3 | Inbound webhooks start carrying `ExternalUserId` |
| Late Jun 2026 | Users can request usernames |
| Jul 7, 2026 | Twilio support for usernames GA |
| Jul 13 / Jul 29 | Rollout groups 1 and 2 (e.g. Ghana, Nepal; Colombia, Malaysia, Singapore) |
| Sep 2026 | Worldwide activation planned (an estimate) |

- **Outbound to BSUIDs** follows Meta's country-by-country rollout. **The US waits for GA.** Whether the September worldwide activation happened isn't documented, so check the key-concepts page.
- ⚠️ Not documented: what the older `WaId` field contains for username-only users.

:::nugget Key your customer records on more than the phone number
Store `ExternalUserId` next to the phone number on every inbound message, and treat the BSUID as its own identifier type. Then a username user is still recognizable, a number change doesn't orphan the history, and Segment or CRM matching doesn't silently create a second customer.
:::

:::quiz
Q: A Flex customer's CRM screen-pop stopped finding some WhatsApp customers in August 2026, with no errors. What's a likely cause?
A: Username users. In Conversations and Flex, `MessagingBinding.Address` and `Author` can hold a BSUID (`whatsapp:US.…`) instead of a phone number. Phone-keyed lookups fail silently on it.
Q: Can you send a Verify WhatsApp OTP to a username-only user?
A: No. Authentication templates (copy-code, one-tap, zero-tap) still need a phone number. Fall back to SMS, or use `REQUEST_CONTACT_INFO` to ask for the number.
Q: Your Event Streams sink doesn't show `externalUserId`. Why?
A: The subscription is on an older schema version. BSUID fields appear only on the latest version.
:::

## Chapter 10: Verify over WhatsApp

**Why it matters:** WhatsApp is often cheaper and more reliable than SMS for OTPs abroad, and it isn't exposed to SMS pumping. But since 2024 it needs your own sender, so it inherits all of Part II.

### 10.1 Setup
- **Since March 1, 2024, you must bring your own WhatsApp sender.** Verify's shared "generic sender" was retired to comply with Meta policy.
1. Register a sender through Self Sign-up (Chapter 5).
2. Put it in a **Messaging Service**.
3. In the Verify Service, open the **WhatsApp** channel settings and pick that Messaging Service.
- Verify then **auto-creates Meta's copy-code authentication templates in 71 languages**. They appear in the Template Builder as `verify_auto_created`.
  - Check they're **Approved** before the first send.
  - **Don't duplicate, edit or delete them.**
- English is used if the requested locale doesn't exist. The optional security-disclaimer and expiration-warning parameters aren't supported. The templates page labels the feature **Public Beta**.

```python title="Send and check a WhatsApp OTP"
v = client.verify.v2.services("VAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
v.verifications.create(to="+15557654321", channel="whatsapp")    # plain E.164, no whatsapp: prefix
# ... the user types the code into your app ...
check = v.verification_checks.create(to="+15557654321", code="482913")
print(check.status)                                               # "approved" when it matches
```

- The code is the same across channels, so a user who asked for WhatsApp and then SMS can type either.

### 10.2 How it differs from Verify SMS
- **Fraud Guard doesn't apply.** It protects only the SMS channel. WhatsApp isn't exposed to telecom toll fraud, which is one reason to offer it.
- No per-country blocking and no carrier routing.
- **India:** WhatsApp OTPs to India automatically fall back to SMS.
- **WhatsApp → SMS "Optimal Channel Selection":** a no-code fallback that tries WhatsApp first in chosen countries. It's a **limited pilot**, enabled through Sales. Your UI should say "message" rather than "WhatsApp" for it to work.
- Not available for Verify in China.
- **No BSUIDs:** username-only users can't be verified over WhatsApp.
- Errors arrive directly in the API response: **63018** (sender's messaging limit reached) and **63008** (no Messaging Service configured).

### 10.3 Pricing
- $0.05 per successful verification, **plus Meta's authentication fee per template sent** ($0.0034 for the US, per Verify's pricing page).
- Since July 1, 2025, Meta bills per template, so **every resend costs another Meta fee**, and attempts can be billed even when the user never completes the verification.
- The October 1, 2026 Meta changes don't affect Verify pricing.
- ⚠️ **CONFLICT:** localized (es-MX, pt-BR) use-case pages show $0.0147 and say WhatsApp is billed "only when delivery is confirmed". They look stale.

:::nugget Use a separate sender for OTP
If a user blocks your marketing sender, they also stop getting your one-time passcodes from it. Keep authentication on its own sender, in its own Messaging Service, so a block or a quality drop on marketing traffic can't lock people out of their accounts.
:::

:::console Verify WhatsApp channel
- **Console:** **Identity → Verify → Services** → your service → **Verification channels** tab → **WhatsApp → Edit**, then choose the Messaging Service. (Legacy Console: the service's **WhatsApp** tab.)
- **Templates:** Content Template Builder, filtered to `verify_auto_created`. Check that the languages you need are Approved.
- **What to look at:** which Messaging Service and sender Verify uses, and whether that sender also carries marketing traffic.
:::

:::quiz
Q: A customer set `channel=whatsapp` and gets error 63008. What's missing?
A: The Verify Service has no WhatsApp Messaging Service configured. Since March 2024 you must attach your own sender through a Messaging Service in the service's WhatsApp channel settings.
Q: Why might WhatsApp OTP bills rise after July 2025 even though volumes stayed flat?
A: Meta moved to per-message pricing, so every resend is a separately billed authentication template. Users tapping "resend" now cost more.
Q: Does Fraud Guard protect WhatsApp verifications?
A: No. Fraud Guard protects only SMS. WhatsApp isn't exposed to telecom-network toll fraud in the same way.
:::

## Chapter 11: Conversations (classic), Studio and Functions

**Why it matters:** many WhatsApp deployments aren't raw Messages API calls. They're Studio bots or Conversations threads, and each layer has its own WhatsApp quirks.

### 11.1 Conversations (classic)
- "Conversations" was renamed **Conversations (classic)**. The name "Conversations" now covers Orchestrator, Memory and Intelligence (Chapter 13). Classic has no deprecation banner.
- **Participants:** the `whatsapp:` prefix goes on **both** `MessagingBinding.Address` and `MessagingBinding.ProxyAddress`. SMS participants in the same conversation use plain E.164.
- Each address + proxy pair can be in **only one active conversation** at a time.

```python title="Add a WhatsApp participant and send a template"
conv = client.conversations.v1.conversations.create(friendly_name="Order 4821")
conv.participants.create(
    messaging_binding_address="whatsapp:+15557654321",        # the customer
    messaging_binding_proxy_address="whatsapp:+15551230000",  # your WhatsApp sender
)
conv.messages.create(
    content_sid="HXxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",            # Body and MediaSid are ignored when this is set
    content_variables=json.dumps({"1": "Joe"}),
)
```

- **Autocreation:** an Address Configuration (`type=whatsapp`) auto-creates a conversation for new inbound messages and hands off to a **webhook**, **Studio** (with retries) or the default.
- **The window, twice:** with two WhatsApp participants, *both* must message in before free-form works to each.
- **Content types:** text, media, location, quick-reply, call-to-action, list-picker and card are supported. Carousel, catalog, pay, flows and `whatsapp/authentication` fail with **50542**. `whatsapp/card` and `whatsapp/flows` were added on July 31, 2026, per the changelog. You can't send authentication templates through Conversations.
- **Limits:** 50 non-chat participants per conversation (50418/50422). One media item per WhatsApp message, 16 MB. Body up to 1,600 characters.
- **Delivery receipts:** `delivered` means the WhatsApp app accepted the message. It stays `sent` if the phone is off. `read` is supported.
- **Pricing:** a per-MAU fee on top of WhatsApp fees.

**Gotchas**
- **A WhatsApp PDF arrives as two messages**: the filename, then the file. A Studio "Incoming Conversation" trigger fires on the first, so the PDF never gets processed.
- A Chat participant's message with several media items **plus text** reaches WhatsApp as one media item, and **the text is dropped**.
- ⚠️ **CONFLICT:** the overview says WhatsApp location messages aren't supported. Error 50542 and the rich-content tutorial list `twilio/location` as supported.

### 11.2 Studio
- **Triggers:**
  - **Incoming Message:** wire the sender's incoming-message webhook to the flow. One active execution per contact.
  - **Incoming Conversation:** a Conversations Address with `AutoCreation.Type=studio`. Media sending isn't supported in this mode.
  - **REST API:** for outbound notifications. A contact with an active execution returns 409.
- **Send Message** and **Send & Wait for Reply:** set Message Type to **Content template** and enter the `HX` SID and variables. "Send message from" can be a number, a Messaging Service or an OTT address.
- Button taps come back as `{{widgets.<name>.inbound.ButtonPayload}}`. Branch on it in a **Split**.
- Send & Wait defaults to 3,600 s. Keep it to 4 hours or less; an execution can't live past 30 days.
- Only one image is accessible on WhatsApp (`MediaUrl{N}` indexing doesn't apply).

### 11.3 Functions
- No WhatsApp-specific features. Functions are either the webhook that returns `MessagingResponse` TwiML, or glue code on Conversations webhooks.
- Not supported on a WhatsApp **trial**.

:::console Studio and Conversations
- **Studio:** **Studio → Flows** (both Consoles). In the flow, check the trigger and each Send widget's **Message Type** and content SID.
- **Conversations Addresses:** in the legacy Console, **Conversations → Manage → Addresses** (search "Addresses" in the new Console). Each WhatsApp address shows its integration: webhook, Studio or default.
- **What to look at:** whether a WhatsApp sender is wired to *both* a Studio flow and a Conversations Address. Pick one path per sender.
:::

:::quiz
Q: A Studio flow on a Conversations trigger never processes PDFs customers send on WhatsApp. Why?
A: A WhatsApp PDF arrives as two messages: the filename, then the file. The Incoming Conversation trigger fires on the first, so the flow sees only the filename.
Q: Which WhatsApp content types fail in Conversations (classic) with 50542?
A: Carousel, catalog, pay, flows and `whatsapp/authentication`. (`whatsapp/card` and `whatsapp/flows` were added in July 2026, per the changelog.) Send those through Programmable Messaging instead.
Q: Two WhatsApp users are in one conversation. Only one has messaged in. Can you send free-form to both?
A: No. Each must have an open window. Free-form works only to the participant who has messaged in, so use a template for the other.
:::

## Chapter 12: WhatsApp in Flex

**Why it matters:** WhatsApp is one of the most-requested contact-center channels, and the agent experience has gaps customers should hear about before go-live, not after.

### 12.1 How it's wired
- WhatsApp is a native channel in **Flex Conversations** (Flex UI 2.x), built on Conversations plus the **Interactions API**.
- Accounts created after May 26, 2022 are on Flex Conversations automatically.
- **Legacy Flex messaging (Programmable Chat, Flex Flows, Flex UI 1.x) reached end of life on June 1, 2026.** Pages that still call Flex WhatsApp "Beta" are stale.
- **HIPAA:** WhatsApp in Flex is **not** a HIPAA-eligible service.

### 12.2 Set up a WhatsApp address
1. Make sure the sender exists and is online (Chapter 5). The Sandbox works for testing.
2. Add a **Conversations Address**: type **WhatsApp**, pick the sender.
3. Choose the integration: **Studio** (the default "Messaging Flow", which routes with Send to Flex) or **Webhook** (your code creates the Interaction).
- The legacy "Task" integration type isn't supported. Use Studio or a webhook.
- To migrate a legacy address, delete it and recreate it as a Conversations Address. Only do this for addresses without production traffic.

### 12.3 Templates from the agent's side
- **Content Template Browser:** lets agents pick an approved template and fill its variables. It needs **Flex UI 2.17.0+**, and it works **on the WhatsApp channel only**. Turn it on in the Opt-in features (GA tab).
- **Programmatic:** the `SendRichContentMessage` action (`contentSid`, `contentVariables`), Flex UI 2.13.0+, WhatsApp only. The docs warn the message "appears in all active conversations in the channel".
- Flex UI 2.16.x reached end of life on October 31, 2026, so in practice the floor is **2.17+**.
- ⚠️ Not documented: what the Flex composer does once the 24-hour window closes (disabled, warning, or templates only). Agents typing free-form after the window get **63016**.

### 12.4 Outbound from Flex
- `POST https://flex-api.twilio.com/v1/Interactions` with a channel of `type: "whatsapp"` and **`initiated_by: "agent"`**, plus routing properties.
- The first message must be a **template** unless the customer's window is open.

```js title="Agent-initiated WhatsApp interaction (Node)"
await client.flexApi.v1.interaction.create({
  channel: {
    type: "whatsapp",
    initiated_by: "agent",
    participants: [{ address: "whatsapp:+15557654321", proxy_address: "whatsapp:+15551230000", type: "whatsapp" }],
  },
  routing: { properties: { workspace_sid: "WSxxx", workflow_sid: "WWxxx", queue_sid: "WQxxx", worker_sid: "WKxxx",
    attributes: { customerName: "Joe", customerAddress: "whatsapp:+15557654321" } } },
});
// Then post the first message (a ContentSid template) to the conversation the interaction created.
```

### 12.5 Known gaps to raise early
- **No WhatsApp profile name** in Flex Conversations (Programmable Messaging webhooks have `ProfileName`; Flex doesn't show it).
- **Voice notes:** inbound OGG/Opus shows "file type is not supported". Agents must download them. Agents can't record voice notes. Flex Insights doesn't store them.
- **Attachments:** one per message, 16 MB, types jpg, jpeg, png, amr, mp3, mp4, pdf, heic and oga. **Text and an image can't go in the same message.** Flex is stricter than WhatsApp (no docx or xlsx, for example).
- **BSUIDs** in `MessagingBinding.Address` break phone-keyed screen pops (Chapter 9).
- **Click-to-WhatsApp referral data** isn't documented in the Conversations payload, so assume Flex doesn't get it.
- **Flex Insights** has no WhatsApp-specific documentation. Confirm task-channel labeling with the Flex team.

:::console Flex WhatsApp
- **Addresses:** **Flex → Channel management → Messaging → Conversations Addresses** tab → **Add new Address** → type WhatsApp.
- **Template browser:** **Flex → Contact center settings → Opt-in features → GA** tab → **Content Template Browser**.
- **What to look at:** the Flex UI version (2.17+ for the browser), each address's integration (Studio or webhook), and any leftover addresses on the **Legacy** tab.
:::

:::quiz
Q: A healthcare customer wants WhatsApp in Flex for patient messages covered by HIPAA. What do you tell them?
A: WhatsApp in Flex isn't a HIPAA-eligible service and shouldn't be used for HIPAA-covered workflows. Use an eligible channel for those.
Q: Agents can't find the template picker. What two things do you check?
A: Flex UI is 2.17.0 or later, and the Content Template Browser is turned on under Opt-in features. It also only appears on the WhatsApp channel.
Q: Name two WhatsApp gaps in the Flex agent experience.
A: Any two of: no WhatsApp profile name; inbound voice notes can't be played inline and agents can't record them; one attachment per message with no text alongside; BSUIDs instead of phone numbers for username users; no documented behavior when the window closes.
:::

## Chapter 13: The AI products: Orchestrator, Memory, Intelligence, Agent Connect

**Why it matters:** Twilio's newer "Conversations" stack treats WhatsApp as a first-class channel, but each layer has its own identity and media rules.

### 13.1 Conversation Orchestrator
- WhatsApp is **Available** with both **passive** (capture rules) and **active** (API) ingestion.
- Configure `channelSettings.WHATSAPP` with `statusTimeouts` and `captureRules`, for example `{"from":"whatsapp:+18005550100","to":"*"}` **plus the reverse**. Make rules bidirectional.
- The registered WhatsApp number is treated as the **agent**.
- Text and template messages are captured. **Media isn't added to the conversation.**
- **Grouping:** the default (`GROUP_BY_PARTICIPANT_ADDRESSES_AND_CHANNEL_TYPE`) puts WhatsApp and SMS from the same person in separate conversations. `GROUP_BY_PROFILE` is recommended for production. **The grouping type can't be changed** after the configuration is created.

### 13.2 Conversation Memory
- Every memory store has four reserved identity rules: email, **whatsapp**, phone and chat. You can't create a custom trait called `whatsapp`.
- Because whatsapp and phone are separate identifiers, **the same person on SMS and WhatsApp can become two profiles** unless you load both onto one profile in advance.
- ⚠️ **CONFLICT:** the identity-resolution page lists whatsapp next to phone at priority 3. The key-terms page omits whatsapp.

### 13.3 Conversation Intelligence
- The new Conversation Intelligence analyzes WhatsApp **only through Orchestrator**. Media isn't captured, so operators see text only.
- Don't confuse it with **Conversation Intelligence (classic)**, where messaging through Conversations (including WhatsApp) is a **private beta**.

### 13.4 Twilio Agent Connect (TAC)
- GA (May 2026). A self-hosted Python/TypeScript SDK for connecting your own LLM agent.
- WhatsApp needs `TWILIO_WHATSAPP_NUMBER=whatsapp:+1…`. It shares the `/webhook` route with SMS, RCS and Chat, fed by Orchestrator, and `context.channel == "whatsapp"`.
- Outbound: `initiate_outbound_conversation(to="whatsapp:+1…", message="…")`.
- ⚠️ **Doc gap:** the outbound examples send free-form text with no mention of the window. A cold outbound WhatsApp would fail with 63016. Use a template unless the window is open.
- Not PCI compliant and not HIPAA eligible.

### 13.5 Retired and renamed
- **AI Assistants** (Developer Preview) was **retired in July 2026**; its endpoints return 404. Migrate to TAC.
- **Programmable Chat** is deprecated, and Autopilot is long retired.
- Don't confuse these with the **Intelligent Discovery AI Assistant**, a Console troubleshooting bot (public beta) that can query WhatsApp failures from the last 30 days.
- **AI providers** themselves (general-purpose AI assistants) pay Meta for every outbound non-template message (Chapter 16).

:::nugget The same person can become two customers
SMS identifies people by phone; WhatsApp by its own identifier, which may be a BSUID. In Memory, Orchestrator and Segment, that means one human can split into two profiles. Decide the identity strategy up front: pre-load both identifiers on one profile, and group conversations by profile.
:::

:::quiz
Q: In Orchestrator, a customer's SMS and WhatsApp threads show up as separate conversations. Why, and can you change it?
A: The default grouping is by participant addresses and channel type, so the channels stay separate. `GROUP_BY_PROFILE` would merge them, but grouping can't be changed after the configuration exists, so it needs a new configuration.
Q: What's wrong with TAC's sample for outbound WhatsApp?
A: It sends free-form text, which fails with 63016 unless the customer's 24-hour window is open. A cold outbound needs an approved template.
:::

## Chapter 14: WhatsApp Business Calling

**Why it matters:** WhatsApp calls are VoIP calls inside WhatsApp, on Programmable Voice. They're cheap and global, but they can't touch the phone network, and outbound has strict permission rules.

### 14.1 Enabling it
- GA on Programmable Voice since **July 15, 2025**.
- **Prerequisites:** Business Verification and a portfolio messaging limit of **at least 2,000**. Without them the configuration won't save (error 37002).
- Attach a **TwiML App SID** to the sender: the sender's **Voice Endpoint Configuration** in the Console, or `configuration.voice_application_sid` in the Senders API. Set it to null to turn calling off.
- The call icon, business hours and callback permission are set **only in WhatsApp Manager**.

### 14.2 Inbound (user calls you)
- The user taps the call icon, or a `VOICE_CALL` button in a card or call-to-action template (Utility or Marketing, needs approval; private beta in some regions).
- Route to Flex with a TwiML Bin using `<Enqueue workflowSid="…">`, or point the TwiML App at a Studio flow.

### 14.3 Outbound (you call the user)
1. **Ask permission** with a `VOICE_CALL_REQUEST` call-to-action template. It must be the only button. It needs no approval unless you customize the text, and it can't open a window, so send an approved template first if you need one.
2. The answer arrives on the **messaging** webhook: `Body=VOICE_CALL_REQUEST`, `ButtonPayload` ACCEPTED or REJECTED, and `CallPermissionIsPermanent` (true, or false for 7 days).
3. Place the call:

```xml title="Outbound WhatsApp call in TwiML"
<Response>
  <Dial callerId="whatsapp:+15551230000">
    <WhatsApp>+15557654321</WhatsApp>
  </Dial>
</Response>
```

- Or use the Calls API with `From=whatsapp:+…` and `To=whatsapp:+…`.
- **Permission requests:** at most 1 per 24 hours and 2 per 7 days. **4 consecutive missed calls revoke the permission.** Rate limits return 37004.
- **Not available from business numbers in the US, Canada, Egypt, Nigeria, Türkiye or Vietnam** (37007).
- ⚠️ **CONFLICT:** the calling doc allows 100 connected calls per user per 24 hours. Error page 37006 says 5 calls per 24 hours, for up to 7 days.

### 14.4 Limits and pricing
- Up to **1,000 concurrent calls per sender**.
- **No bridging to the PSTN**, in either direction. Those calls are rejected.
- Twilio charges $0.005/min in and out. Meta's fee is $0 inbound, and outbound runs about $0.0095–$0.0127/min by region.

:::console WhatsApp calling
- **Twilio Console:** the WhatsApp sender → **Voice Endpoint Configuration** → choose the TwiML App.
- **TwiML Apps:** **Voice → Manage → TwiML Apps** (legacy) to create the app and its Voice URL.
- **WhatsApp Manager:** the phone number's **Call settings** for the call icon, business hours and callback permission.
:::

:::quiz
Q: A US business wants to call customers on WhatsApp from its US sender. Can it?
A: Not outbound. Business-initiated calls aren't available from US, Canadian, Egyptian, Nigerian, Turkish or Vietnamese business numbers (37007). Inbound calls from users work.
Q: Can an agent transfer a WhatsApp call to a customer's mobile number?
A: No. WhatsApp calls can't be bridged to the PSTN in either direction.
:::

## Chapter 15: Segment and Engage

**Why it matters:** this is where WhatsApp meets the customer-data side. It's also where the docs are thinnest, so know what's documented and what isn't.

### 15.1 Sending WhatsApp from Segment
- The **Twilio Messaging** destination (Actions, public beta) is the main documented path. Its one action, **Send message**, can be triggered by events, audiences or journeys.
  - Auth: Account SID plus a Standard API key.
  - Fields: To (E.164), sender type (phone number or Messaging Service), **Content Template SID** and variables (or an inline template), Validity Period (1–14,400 s, default 4 h), and Send At.
  - The page says all WhatsApp messages "must use approved Content Templates" outside an active window.
  - **Not documented:** whether it adds the `whatsapp:` prefix, how it handles BSUIDs, and whether it checks Engage subscription status.
- **Journeys v2** has no native "Send WhatsApp" step. Use **Send to Destination** with the Twilio Messaging destination or a Destination Function.
- ⚠️ **CONFLICT:** the Engage intro says you can send "an SMS, email, or WhatsApp campaign with Engage Channels". The Engage Settings page lists only the SendGrid and Twilio SMS setups.
- Classic Journeys were deprecated on June 25, 2026 and keep running until about mid-2027.

### 15.2 Getting WhatsApp data into Segment
- **Engage Events source:** WhatsApp Message Queued, Accepted, Sending, Sent, Failed, Delivered, Undelivered, Receiving, Received and **Read**, plus Channel and Group Subscription Updated.
- **Event Streams → Segment sink:** Twilio messaging status events arrive as `track` calls. This covers WhatsApp sent through Programmable Messaging.
- **Consent:** the Segment Profiles destination's Send Subscriptions action has a **WhatsApp Subscription Status** field (true, false or did_not_subscribe). It's global only, with no group subscriptions. Nothing documents an automatic link between that status and Meta's own opt-outs.

### 15.3 Identity
- Unify has no default WhatsApp identifier. `phone` is a custom externalID you add yourself.
- `whatsapp:+15557654321` and `+15557654321` won't match unless you normalize them.
- **BSUIDs will never match a phone identifier.** Add them as their own custom externalID.
- Event Streams must be on the latest schema version to carry `externalUserId`.

:::quiz
Q: A marketer wants a "Send WhatsApp" step in a Journeys v2 journey. What do you tell them?
A: There's no native step. Use Send to Destination with the Twilio Messaging destination (public beta) and an approved Content Template, or a Destination Function.
Q: Why might Segment create duplicate profiles for WhatsApp users?
A: Unify has no WhatsApp identifier by default. `whatsapp:+1…` won't match `+1…` unless it's normalized, and a BSUID never matches a phone number. Treat BSUIDs as their own externalID.
:::

## Quiz: Part III review

Five questions on Chapters 8–15.

:::exam
MC: A send fails with 21910. What's the most likely cause?
- [ ] The window is closed
- [x] The `whatsapp:` prefix is on one side but not the other
- [ ] The template was paused
- [ ] The portfolio limit was reached
EXPLAIN: Both `From` and `To` need the `whatsapp:` prefix. A WhatsApp `To` through a Messaging Service with no WhatsApp sender also gives 21910.
REF: 8

MULTI: Which still require the user's phone number rather than a BSUID? Select all that apply.
- [x] Copy-code authentication templates
- [x] Verify over WhatsApp
- [ ] Free-form replies in an open window
- [ ] Marketing templates
EXPLAIN: Authentication templates (copy-code, one-tap, zero-tap) and therefore Verify need a phone number. Other messages can go to `whatsapp:CC.<BSUID>`.
REF: 9

MC: Since March 1, 2024, what does Verify need to send WhatsApp OTPs?
- [ ] Nothing; Verify has a shared WhatsApp sender
- [x] Your own WhatsApp sender in a Messaging Service
- [ ] A short code
- [ ] A Conversations Address
EXPLAIN: The generic sender was retired. Attach your own sender's Messaging Service in the Verify Service's WhatsApp channel settings.
REF: 10

FILL: In Flex, the Content Template Browser needs Flex UI version 2.___ or later.
ANSWER: 17 | 17.0 | 2.17
EXPLAIN: The browser needs 2.17.0+, and it works only on the WhatsApp channel.
REF: 12

MC: Which is true of WhatsApp Business Calling?
- [ ] Calls can be transferred to a PSTN number
- [ ] US business numbers can call users
- [x] Outbound calls need the user's permission first
- [ ] It needs no Business Verification
EXPLAIN: Outbound needs a VOICE_CALL_REQUEST permission. There's no PSTN bridging, no outbound from US numbers, and you need a 2,000 limit, which means verification.
REF: 14
:::

---

# Part IV: Operate

## Chapter 16: Pricing

**Why it matters:** Meta changed WhatsApp pricing in July 2025 and again in October 2026. Older decks, blogs and even some Twilio pages still describe the old models. Get this wrong and the business case is wrong.

### 16.1 Two fees on every message
- **Twilio: $0.005 per message, inbound or outbound** (pricing page, current as of September 2026). Failed messages cost $0.001.
- **Meta: a per-message fee by category and country**, passed through by Twilio "without adding any additional fees".
- Other products add their own fees on top: Conversations a per-MAU fee, Flex per seat or per active user hour (with messaging under fair use), Verify per successful verification plus Meta's authentication fee.
- The Messaging **Engagement Suite** (link shortening, click tracking, scheduling) is $0.015 per message, with the first 1,000 free each month.

### 16.2 How Meta's model changed
| Date | Change |
|---|---|
| Jun 1, 2023 | **Conversation-based** pricing: one fee per 24-hour conversation, by category |
| Nov 1, 2024 | Service conversations became free |
| **Jul 1, 2025** | **Per-message pricing.** Marketing and authentication charged per template. Utility charged only *outside* the window. Volume tiers introduced |
| **Oct 1, 2026** | **Service messages charged** after the first **1,000 per month per business number**. **Utility templates charged inside the window too.** Verify pricing unchanged |
| Nov 17, 2026 | **Max Price** GA for marketing templates |

**Today (December 2026):** every template has a Meta fee, and so does every service message after the first 1,000 a month per number. The only Meta-free traffic is that first 1,000 and the free entry point window.

⚠️ **CONFLICT:** the key-concepts page, a Help Center article and the pricing-page calculator still say utility templates are free inside the window. That stopped on October 1, 2026, so those pages are stale.

:::nugget "Conversations" aren't the billing unit any more
Since July 2025 Meta bills per message, not per 24-hour conversation. A customer who remembers "one fee covers the whole day" will under-budget, especially for OTP resends (each one billed) and, since October 2026, chatty support threads (service messages after 1,000 a month).
:::

### 16.3 What costs what
| Category | Meta fee | Notes |
|---|---|---|
| Marketing | Per message | Not deliverable to US (+1) numbers (63049). Reference rates (Oct 2026): North America $0.0250, Brazil $0.0625, India $0.0118, UK $0.0635, Germany $0.1365, Netherlands $0.1597, Other $0.0604 |
| Utility | Per message, in or out of window | From $0.0034 (Twilio pricing page floor) |
| Authentication | Per message | From $0.0034. Higher **Authentication-International** rates apply if the business is based in another country *and* sent 750,000+ auth templates there in 30 days |
| Service (free-form) | Per message after 1,000/month/number | Since Oct 1, 2026 |
| Free entry point | $0 for 72 hours | After a Click-to-WhatsApp ad or Page button, if you reply within 24 h |

- **Volume tiers** are per category and per destination country, reset monthly, and Twilio passes the discount through. Twilio doesn't publish the thresholds; it points to Meta's rate cards.
- **Billing clock:** Twilio counts in UTC and Meta in Pacific Time, so month-end counts can differ by about 8 hours.
- **AI providers** (general-purpose AI assistants, LLM platforms) pay Meta for every outbound non-template message, even inside the window.

### 16.4 Max Price (marketing)
- Set a `bid_amount` on a marketing template (API only). Meta charges a clearing price at or below your bid, and Twilio says it **lifts the marketing frequency caps**.
- Bids are in the smallest currency unit × 1,000, so $0.05 is `5000`. ⚠️ **CONFLICT:** the docs' table header says "per 1,000 deliveries", which doesn't match the formula.
- **USD only** for now (BRL, EUR, GBP, AUD and MXN later; JPY not at all). Your Twilio account currency must match the WABA's, and it can't be changed later.
- You must accept Meta's **Marketing Messages API** terms. Errors: **63062** (terms not accepted), **63063** (currency), **63065** (country).
- Bid edits: up to 100 per hour (2,400 a day) on approved templates. None while Pending.
- The **Message Cost Estimate API** returns delivery and cost bounds per 1,000 users over 1, 7, 14 or 28-day look-backs.

Estimate a month. Change the mix and the market, then tick the US box to see what the marketing block does:

:::widget whatsapp-cost
:::

:::quiz
Q: A support team replies free-form to about 50,000 messages a month on one number. What changed for them on October 1, 2026?
A: Service messages became chargeable after the first 1,000 a month per business number, so about 49,000 replies now carry a Meta fee, as well as Twilio's $0.005 each.
Q: Is a utility template sent inside an open window free?
A: Not any more. It was free from July 2025, but since October 1, 2026 utility templates are charged inside the window too. Some docs pages still say otherwise.
Q: What's the only way to get Meta-free messaging beyond the first 1,000 service messages?
A: A free entry point: a user arriving from a Click-to-WhatsApp ad or Facebook Page button, answered within 24 hours, opens a 72-hour window with no Meta fees on any message type. Twilio's fee still applies.
:::

## Chapter 17: Policy, opt-in and opt-out

**Why it matters:** WhatsApp is stricter than SMS on who may use it and quieter about opt-outs. A customer used to STOP handling can end up messaging people who blocked them, and losing the WABA.

### 17.1 Who can use it
- Businesses must follow the **WhatsApp Business Solution Terms**, the **Business Messaging Policy** and the **Commerce Policy**. Meta reviews both the business and the use case.
- **Allowed:** notifications, customer care, 2FA, marketing.
- **Forbidden use case:** newsletters and content-subscription messaging.
- **Forbidden verticals:** adult content, alcohol, dating, gambling, tobacco, animal sales, currency, defense, digital subscriptions and digital content, drugs (including cannabis), weapons, ammunition and explosives. Telemedicine is allowed, except in France.
- **Forbidden countries:** Crimea, Cuba, Iran, North Korea, Syria (the calling doc adds Donetsk and Luhansk).
- **Government entities** must first go through their Meta Public Policy contact and use their own Twilio account, not an integrator's.
- Commerce Policy rejections are common in restricted verticals. If a business can't get a WABA, SMS is the fallback.

### 17.2 Opt-in
- It must be **explicit and active**: the user enters their number or ticks a box, for example.
- It must say what kind of messages they'll get, and you must keep records. Twilio and Meta can ask for proof.
- Messaging without opt-in leads to blocks, a falling quality rating and WABA suspension.

### 17.3 Opt-out
- **The native opt-out is the user blocking you.** You get no notification and no list of blocked users. You only see failures (**63014**, blocked by the user).
- **Twilio's default account-wide STOP handling doesn't apply to WhatsApp.**
- Keyword opt-out works only if the sender is in a **Messaging Service with Advanced Opt-Out** turned on. Your keywords then apply to WhatsApp too.
  - Advanced Opt-Out is off by default, and **once on, only Support can turn it off**.
- **Marketing opt-out at Meta:** a user can opt out of a business's marketing. Sends fail with **63050**, so stop until they opt back in. (63033 is the older code.)
- ⚠️ Not documented: whether the Consent Management API covers WhatsApp. Its docs list RCS, SMS and MMS.

:::nugget On WhatsApp, "unsubscribe" looks like a block
There's no STOP by default, and users who are done with you usually just block. That doesn't raise an opt-out event; it lowers your quality rating, which can pause templates and stall tier upgrades. Give people an easy way out (a "Stop these updates" quick-reply button, plus Advanced Opt-Out keywords) so they leave without blocking.
:::

:::quiz
Q: A customer migrating from SMS assumes STOP works on WhatsApp "like it does today". Does it?
A: Not by default. Twilio's default STOP handling doesn't apply to WhatsApp. Keywords only work if the sender is in a Messaging Service with Advanced Opt-Out turned on, and the native opt-out is the user blocking you.
Q: Can a media company use WhatsApp to send a daily news digest to subscribers?
A: No. Newsletter and content-subscription messaging is a forbidden use case under WhatsApp's policies.
:::

## Chapter 18: Error codes and troubleshooting

**Why it matters:** WhatsApp errors are 63xxx codes that map to Meta's own codes. Twilio's error-code-mapping page translates them (for example, Meta 470 → 63016, Meta 471 and 429 → 63018).

### 18.1 The codes you'll actually see
| Code | Meaning | What to do |
|---|---|---|
| **63016** | Outside the 24-hour window; or a template sent in `Body`; or a list-picker/location out of window | Send an approved template with `ContentSid` |
| **63018** | Over 80 MPS per sender; or portfolio messaging limit reached; or too many messages to one user | Throttle, use a sender pool, request 400 MPS, or raise the tier |
| **63049** | Meta didn't deliver a marketing template: US recipient, or frequency cap | SMS/MMS for US; back off elsewhere; MM API terms; Max Price |
| **63050** | User opted out of your marketing | Stop until they opt back in |
| **63024** | Not a WhatsApp user, hasn't accepted the terms, or an old app | Clean the list or fall back to SMS |
| **63003** | Invalid destination | Check the number |
| **63014** | Blocked by the user | Stop messaging them |
| **63015** | Sandbox: not joined, or the join expired after 3 days | `join` again |
| **63013** | Policy violation | Review the content and use case |
| **63027 / 63028** | Template missing for that language / wrong number of variables | Check the locale and `ContentVariables` |
| **63032** | User is in a Meta experiment | Skip them |
| **63040 / 63041 / 63042** | Template rejected / paused / disabled | Fix or create a new variant |
| **63051** | Sender or WABA locked: 30 days idle, policy, or wrong 2FA PIN | Re-register; Support can appeal |
| **63052** | Warning: legacy template used | Move to Content templates |
| **63053** | Template still syncing (up to 10 min) | Wait, then retry |
| **63060** | Display name rejected | Follow Meta's naming guidelines, resubmit |
| **63101 / 63102 / 63103 / 63104** | WABA ID, mapping, payment or number-cap problems | See Chapter 7 |
| **63110** | Number already registered on WhatsApp | Delete the app account first |
| **63112** | WABA or portfolio disabled, verification pending, or 2FA left on during re-registration | Check Meta's Security Center |
| **63120** | Meta Business Account locked | Contact Meta |
| **21910** | `whatsapp:` prefix mismatch, or no WhatsApp sender in the pool | Fix the addressing |
| **20249** | More than 10 registration attempts in 72 h | Wait |

### 18.2 A troubleshooting order
1. **Find the code.** The message in **Monitor → Logs → Messaging**, or **Monitor → Logs → Errors**.
2. **Window or template?** For 63016, check when the customer last messaged in. Also check that you sent `ContentSid` without `Body`.
3. **Limits?** For 63018, check throughput (MPS) and then the portfolio limit in WhatsApp Manager.
4. **Marketing?** For 63049, check whether the recipient is +1, then the template's *current* category.
5. **Sender health?** For 63051 or 63112, check the sender's status and WhatsApp Manager's alerts.
6. **Identity?** If a lookup silently found no customer, check whether the address was a BSUID.
7. The Console's **Intelligent Discovery AI Assistant** (public beta) can query WhatsApp failures from the last 30 days.

:::nugget A failure that "worked yesterday" is usually a category or a clock
When a template that used to deliver starts failing, check two things before anything else: did Meta re-categorize it to Marketing (63049 for US numbers, frequency caps elsewhere), and did your flow drift outside the 24-hour window (63016)? Both change without anyone touching the code.
:::

:::quiz
Q: Messages to Brazil fail with 63049, but the same template reaches some users. What's going on?
A: Meta's per-user marketing frequency cap. It depends on each user's engagement and inbox, so some users get it and others don't. Back off with increasing intervals, and consider the Marketing Messages API terms or Max Price.
Q: You get 63016 on a send that uses `ContentSid`. What else could cause it?
A: The content type: `twilio/list-picker` and `twilio/location` can't be sent outside the window. Also check that `Body` wasn't sent alongside, and that the template is approved for WhatsApp.
:::

## Chapter 19: Monitoring and events

**Why it matters:** Meta changes template categories and statuses on its own schedule. If you're not listening, you'll find out from failed sends.

### 19.1 Event Streams
- `com.twilio.messaging.message.*` status events cover WhatsApp (sinks: Webhook, Kinesis, Segment).
- **`com.twilio.messaging.template.approval.updated`** (since July 27, 2026) fires on template **status** and **category** changes, with type `status_update` or `category_update`.
- Upgrade subscriptions to the latest schema to get `externalUserId` and `parentExternalUserId`.
- The Bulk Messaging (Comms) API has its own `com.twilio.comms-api.message.read` event.

### 19.2 Insights and Health Score
- **Messaging Insights** (Monitor → Insights → Messaging) has no WhatsApp-specific dashboard or documented channel filter.
- The **Health Score for Messaging** includes a **Read Receipt Rate** for WhatsApp, RCS and Messenger, and its Compliance subscore counts 63016, 63018, 63049, 63050, 63051 and 63112.

### 19.3 What to alert on
- Template **category changes** (to Marketing) and **pauses** (63041). Use the template approval events.
- A rising rate of 63018 (limit) and 63049 (marketing cap).
- Any 63051 or 63112: a sender or WABA problem.
- Senders with no traffic for ~25 days, before Meta's 30-day lock.

:::console WhatsApp monitoring
- **Event Streams:** **Data → Event Streams** (new) or **Event Streams → Manage** (legacy). Subscribe to message status events and **template approval updates**, on the latest schema version.
- **Logs and errors:** **Monitor → Logs → Messaging** and **Monitor → Logs → Errors**.
- **Alarms:** **Monitor → Alerts → Alarms** (new) or **Monitor → Alarms** (legacy), for example on 63016 or 63049 spikes.
- **WhatsApp Manager:** **Account tools → Messaging limits** and **Message templates** for Meta's view of quality.
:::

:::quiz
Q: How can you find out that Meta re-categorized a template, before sends start failing?
A: Subscribe to `com.twilio.messaging.template.approval.updated` in Event Streams. It fires with type `category_update` when Meta changes a template's category.
:::

## Quiz: Part IV review

Five questions on Chapters 16–19.

:::exam
MC: What's Twilio's own per-message fee for WhatsApp (as of September 2026)?
- [ ] Nothing; Twilio only passes through Meta's fee
- [x] $0.005 per message, inbound or outbound
- [ ] $0.005 outbound only
- [ ] $0.0034 per message
EXPLAIN: Twilio charges $0.005 per message in either direction, plus Meta's fee at cost. Failed messages cost $0.001.
REF: 16

FILL: Since October 1, 2026, service messages are free for the first ___ per month per business number.
ANSWER: 1000 | 1,000 | one thousand
EXPLAIN: After that, Meta charges per service message. Utility templates are also charged inside the window again.
REF: 16

MC: A user stopped wanting your messages. What's the most likely signal you'll see?
- [ ] A STOP message, handled automatically by Twilio
- [ ] An opt-out webhook from Meta
- [x] Failures with 63014 after they block you, and a lower quality rating
- [ ] Nothing ever changes
EXPLAIN: Blocking is WhatsApp's native opt-out, and there's no notification. Twilio's default STOP handling doesn't apply unless you use Advanced Opt-Out.
REF: 17

MULTI: Which errors can mean "you hit a limit"? Select all that apply.
- [x] 63018
- [x] 63049
- [ ] 63015
- [ ] 63110
EXPLAIN: 63018 is throughput or the messaging limit. 63049 includes Meta's marketing frequency cap. 63015 is the Sandbox join; 63110 is a number already on WhatsApp.
REF: 18

MC: Which Event Streams event tells you a template's category changed?
- [ ] com.twilio.messaging.message.failed
- [x] com.twilio.messaging.template.approval.updated
- [ ] com.twilio.comms-api.message.read
- [ ] There's no event; poll the Content API
EXPLAIN: Since July 27, 2026, template approval events cover both status and category updates.
REF: 19
:::

---

# Part V: Capstone

## Chapter 20: Capstone: your first WhatsApp conversation in 30 minutes

**What you'll do:** use the WhatsApp Sandbox to see every concept in this book on your own phone: the window, free-form and media messages, a pre-approved template, a quick-reply button and its payload, and the `read` status. Nothing here registers a sender or touches Meta.

**You need:** an upgraded Twilio account (some steps aren't allowed on a trial), the Twilio CLI logged in (`twilio login`), `jq`, a phone with WhatsApp, and a free request bin from webhook.site.

### Step 1: Join the Sandbox (3 min)
1. In the **legacy Console**, open **Messaging → Try it out → Send a WhatsApp message**.
2. From your phone's WhatsApp, send the `join <code>` message it shows to **+1 415 523 8886**.

```bash title="Save your details"
export SANDBOX="whatsapp:+14155238886"
export ME="whatsapp:+15557654321"           # your WhatsApp number, E.164, with the prefix
export BIN="https://webhook.site/your-unique-id"
```

:::checklist Checkpoint: joined
- [ ] The Sandbox replied to your `join` message on WhatsApp
- [ ] `twilio profiles:list` shows your account as the active profile
:::

### Step 2: Point the webhooks at your bin (3 min)
1. In **Sandbox settings**, set **When a message comes in** and **Status callback URL** to your `$BIN` URL, then save.
2. Send "hello" to the Sandbox from your phone.
3. In webhook.site, open the inbound request and find `From` (with `whatsapp:`), `ProfileName`, `WaId` and any `ExternalUserId`.

:::checklist Checkpoint: inbound seen
- [ ] The inbound request shows `whatsapp:` addresses and your `ProfileName`
- [ ] You can explain why your "hello" just opened (or restarted) a 24-hour window
:::

### Step 3: Free-form, inside the window (5 min)

```bash title="Send free-form text and an image"
twilio api:core:messages:create --from "$SANDBOX" --to "$ME" \
  --body "Hi from the booklet capstone. Your window is open, so this needs no template." \
  --status-callback "$BIN"

twilio api:core:messages:create --from "$SANDBOX" --to "$ME" \
  --media-url "https://demo.twilio.com/owl.png" --status-callback "$BIN"
```

- Open both messages on your phone. In webhook.site, watch each status arrive: `sent`, `delivered`, then **`read`**.

```bash title="Check a message's status"
twilio api:core:messages:fetch --sid SMxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx -o json | jq -r '.[0].status'
```

:::checklist Checkpoint: statuses
- [ ] You saw a `read` status callback after opening the message
:::

### Step 4: A pre-approved template (5 min)
1. On the Sandbox page, find the pre-approved templates (appointment reminder, order notification, verification code). Copy one's **Content SID** (`HX…`) and note its variables.
2. Send it with `ContentSid`, and no `Body`:

```bash title="Send a template with ContentSid"
twilio api:core:messages:create --from "$SANDBOX" --to "$ME" \
  --content-sid HXxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx \
  --content-variables '{"1":"12/1","2":"3pm"}' \
  --status-callback "$BIN"
```

- This is exactly what you'd send outside the window on a real sender. In the Sandbox, only these three templates are allowed out of window.

### Step 5: A quick-reply button (8 min)
In-window quick replies need a Content template but **no approval** (Chapter 2). Create one in your account:

```bash title="Create a quick-reply content template"
curl -s -X POST https://content.twilio.com/v1/Content \
  -u $TWILIO_ACCOUNT_SID:$TWILIO_AUTH_TOKEN -H "Content-Type: application/json" \
  -d '{
    "friendly_name": "capstone_quick_reply",
    "language": "en",
    "types": { "twilio/quick-reply": {
      "body": "Did this booklet help you understand WhatsApp?",
      "actions": [ { "title": "Yes", "id": "yes" }, { "title": "Not yet", "id": "not_yet" } ]
    } }
  }' | jq -r .sid
```

```bash title="Send it, then tap a button on your phone"
twilio api:core:messages:create --from "$SANDBOX" --to "$ME" \
  --content-sid HXyourquickreplysid --status-callback "$BIN"
```

- Tap a button. In webhook.site, the inbound request has `ButtonText` and **`ButtonPayload`** (`yes` or `not_yet`). That's what your code branches on.
- If the Sandbox rejects your own template, note the error code and skip this step. The Sandbox limits custom templates.

:::checklist Checkpoint: buttons
- [ ] The inbound webhook shows `ButtonPayload` for the button you tapped
- [ ] Your tap also restarted the 24-hour window
:::

### Step 6: Read the logs like a pro (4 min)
1. Open **Monitor → Logs → Messaging** and filter to the Sandbox number.
2. Open one message. Find its status history, any error, and the **Request Inspector** showing the status callbacks to your bin.
3. Re-run the window simulator in Chapter 2 and predict what Step 3 would have done 25 hours after your last message (63016).

### Step 7: Clean up (2 min)

```bash title="Delete the test template"
curl -X DELETE https://content.twilio.com/v1/Content/HXyourquickreplysid \
  -u $TWILIO_ACCOUNT_SID:$TWILIO_AUTH_TOKEN
```

- Clear the Sandbox webhook fields if you won't use them again. Your Sandbox session ends on its own after 3 days.

:::checklist Checkpoint: done
- [ ] Sent free-form, media, a template and a quick reply
- [ ] Saw `read`, `ProfileName` and `ButtonPayload` in real webhooks
- [ ] Deleted the test template
:::

**What the Sandbox couldn't show you:** template approval, display-name review, messaging limits, quality ratings and real throughput. Those exist only on a production sender (Chapters 5–6).

## Final exam

Twelve questions across the whole book. Aim for 10 or more correct before you lead a customer session.

:::exam
MC: A customer's last message arrived 30 hours ago. What can you send them?
- [ ] Anything; the window is still open
- [ ] Free-form text, but not media
- [x] Only an approved template, with ContentSid
- [ ] Nothing until they message again
EXPLAIN: The window closed 24 hours after their last message. Approved templates can still be sent; free-form fails with 63016.
REF: 2

MC: Which is true of the customer service window?
- [ ] An approved template opens it
- [x] Each new message from the customer restarts its 24 hours
- [ ] It lasts 72 hours for every user
- [ ] It applies only to marketing messages
EXPLAIN: Only inbound messages open or extend it. The 72 hours applies only to free entry points (Click-to-WhatsApp ads and Page buttons).
REF: 2

MULTI: Which commonly get a template rejected? Select all that apply.
- [x] Two variables next to each other
- [x] The body ending with a variable
- [x] A wa.me link
- [ ] Using {{1}} as the first variable
EXPLAIN: Variables must be sequential from {{1}}, not adjacent, and not at the start or end. wa.me links are rejected.
REF: 3

FILL: A new, unverified business portfolio starts with a messaging limit of ___ unique users per 24 hours.
ANSWER: 250 | two hundred fifty | two hundred and fifty
EXPLAIN: Tiers are 250, 2,000, 10,000, 100,000 and unlimited. Business Verification is one way off 250.
REF: 6

MC: Why doesn't adding more numbers raise a customer's messaging limit?
- [ ] Each number starts at 250
- [x] Since October 2025, the limit is shared across the whole business portfolio
- [ ] Twilio caps accounts at one number
- [ ] Meta limits customers to two numbers
EXPLAIN: The portfolio's limit is shared by all its senders. More numbers add throughput only.
REF: 6

MC: An ISV onboards its 50th customer business. How many WABAs and subaccounts should it have?
- [ ] One WABA shared by all customers in the parent account
- [x] One subaccount per customer, each with exactly one WABA
- [ ] One subaccount with 50 WABAs
- [ ] One WABA per sender
EXPLAIN: One Twilio account or subaccount maps to one WABA, and different businesses can't share a WABA.
REF: 7

MC: A Flex screen-pop stopped matching some WhatsApp customers, with no errors. What's the likely cause?
- [ ] The 24-hour window
- [x] BSUIDs in MessagingBinding.Address for username users
- [ ] The Flex UI version
- [ ] A paused template
EXPLAIN: Username users can appear as `whatsapp:CC.<BSUID>`. Phone-keyed lookups fail silently.
REF: 9

MC: What does Verify need for WhatsApp OTPs today?
- [ ] Twilio's shared Verify sender
- [x] Your own sender, attached through a Messaging Service
- [ ] A Conversations Address
- [ ] A Flex license
EXPLAIN: The generic sender was retired on March 1, 2024. Verify then auto-creates authentication templates in 71 languages.
REF: 10

MULTI: Which are true of WhatsApp in Flex? Select all that apply.
- [x] It isn't HIPAA eligible
- [x] The Content Template Browser needs Flex UI 2.17+
- [x] Flex doesn't show the customer's WhatsApp profile name
- [ ] Agents can record and send voice notes
EXPLAIN: Agents can't record voice notes, and inbound voice notes can't be played inline.
REF: 12

MC: A US business wants to place outbound WhatsApp calls from its US sender. What happens?
- [ ] It works after the user grants permission
- [x] It's not available for US business numbers (37007)
- [ ] It works but costs more
- [ ] It's bridged to the PSTN instead
EXPLAIN: Business-initiated calls aren't available from US, Canadian, Egyptian, Nigerian, Turkish or Vietnamese numbers. Inbound user calls work.
REF: 14

MC: Which statement about pricing is current as of December 2026?
- [ ] Utility templates inside the window are free
- [ ] Meta charges once per 24-hour conversation
- [x] Service messages are charged after 1,000 a month per business number
- [ ] Marketing templates are free in the US
EXPLAIN: Since October 1, 2026, service messages after 1,000 a month and in-window utility templates carry Meta fees. Marketing doesn't reach US numbers at all.
REF: 16

MC: Does Twilio's default STOP handling opt a WhatsApp user out?
- [ ] Yes, the same as SMS
- [x] No, only with Advanced Opt-Out on a Messaging Service
- [ ] Only for marketing templates
- [ ] Only in the Sandbox
EXPLAIN: The default STOP handling doesn't apply to WhatsApp. Advanced Opt-Out keywords do, once enabled, and only Support can turn it off.
REF: 17
:::

## Appendix A: Numbers cheat sheet

| Item | Value |
|---|---|
| Customer service window | 24 h from the user's **latest** message |
| Free entry point window | 72 h (reply within 24 h of a Click-to-WhatsApp ad or Page button) |
| Sandbox | +1 415 523 8886; session 3 days; ~1 msg / 3 s; 3 templates; 100 free trial messages |
| Messaging-limit tiers | 250 → 2,000 → 10,000 → 100,000 → Unlimited (per portfolio since Oct 7, 2025) |
| Tier upgrade | Within 6 h; needs ≥50% usage in 7 days and high quality |
| Rejected display name | 250 business-initiated messages / 24 h |
| Numbers per portfolio | 2 unverified; 20 verified (50 by ticket) |
| Registration attempts | 10 per number per 72 h |
| Inactivity lock | ~30 days without traffic (63051) |
| Throughput | 80 MPS per sender; 400 text on request; queue 10 h |
| Template pauses | 3 h, then 6 h, then disabled |
| Template translations | 6,000 per account |
| Deleted template name reuse | After 30 days |
| Button title | 25 characters |
| Media | One item per message; 16 MB (see Appendix C) |
| Twilio fee | $0.005 per message in or out; $0.001 failed |
| Free service messages | 1,000 / month / business number (since Oct 1, 2026) |
| Meta utility / auth floor | $0.0034 |
| Verify | $0.05 per success + Meta auth fee per template |
| Calling | 1,000 concurrent calls per sender; $0.005/min Twilio; needs 2,000 limit |
| Call permission requests | 1 per 24 h, 2 per 7 days; revoked after 4 missed calls |
| Parent BSUID | ≥2 linked portfolios, each verified with ≥100K limit |
| Conversations (classic) | 50 non-chat participants; body 1,600 chars |
| Flex template browser | Flex UI 2.17.0+ |
| ISV onboarding | 200 new customers per 7 days; Tech Provider setup 3–4 weeks |

## Appendix B: Timeline 2023–2026

| Date | Change |
|---|---|
| Jun 1, 2023 | Conversation-based pricing by category |
| Mar 1, 2024 | Verify WhatsApp needs your own sender |
| Jul 17, 2024 | New accounts can't use Legacy WhatsApp Templates |
| Aug 8, 2024 | Carousels; more buttons (5 quick replies, 2 URL) |
| Sep 4, 2024 | Content templates no longer need a Messaging Service |
| Nov 1, 2024 | Service conversations free |
| Apr 1, 2025 | Legacy templates and `Body` matching end (63016); US marketing block starts (63049) |
| Jul 1, 2025 | Per-message pricing |
| Jul 15, 2025 | WhatsApp Business Calling GA |
| Sep 28, 2025 | Full WhatsApp Flows |
| Oct 7, 2025 | Messaging limits move to the portfolio |
| Oct 22, 2025 | Typing indicators (public beta) |
| Nov 19, 2025 | Senders API GA |
| Dec 8, 2025 | Marketing Messages API terms improve delivery |
| Feb 18, 2026 | BSUID readiness notice |
| Mar 16, 2026 | Contact-book opt-out available |
| Jun 1, 2026 | Programmable Chat for Flex (legacy Flex WhatsApp) end of life |
| Jun 14, 2026 | V3 Typing Indicator API |
| Jul 2026 | AI Assistants retired |
| Jul 7, 2026 | Usernames supported |
| Jul 20, 2026 | BSUIDs in Conversations fields |
| Jul 27, 2026 | Template approval events in Event Streams |
| Jul 31, 2026 | `whatsapp/card` and `whatsapp/flows` in Conversations (classic) |
| Aug 14, 2026 | Bulk Messaging supports WhatsApp templates (beta) |
| Sep 2026 | Usernames worldwide (planned) |
| Sep 30, 2026 | Embedded Signup v4 GA |
| Oct 1, 2026 | Service messages charged after 1,000; in-window utility charged |
| Oct 31, 2026 | Flex UI 2.16.x end of life |
| Nov 17, 2026 | Max Price GA; Sticky Sender for WhatsApp |
| Nov 18, 2026 | Display-name changes self-service |
| Dec 4, 2026 | Direct Send supports media |

## Appendix C: Conflicts in the docs

Check these before quoting them to a customer.

| Topic | What the docs say |
|---|---|
| Utility inside the window | Free (key-concepts, a Help Center article, pricing calculator) vs charged (pricing page body, Oct 2026 notice). The Oct 2026 notice is latest |
| Media size | 16 MB (API overview, 11751, Conversations, Flex) vs 20 MB (media guidance, MIME page) vs 5 MB (TwiML tutorials) |
| Template review time | Minutes vs 24 h vs 48 h |
| Messaging Service for Content templates | "Required" (tutorial table) vs optional since Sep 2024 (changelog, examples) |
| WABAs per business | No limit (key-concepts) vs 20 / 1,000 (API overview) |
| Messaging tiers | 250/2K/10K/100K per portfolio (current) vs 250/1K per number (Japanese article, older material) |
| WhatsApp throughput | 80 MPS (WhatsApp docs) vs 10 MPS text / 1.5 media (older Help Center) |
| Display-name changes | Self-service (Nov 2026) vs "once every 30 days by ticket" (older doc) |
| Calls per user | 100 per 24 h (calling doc) vs 5 per 24 h for 7 days (37006) |
| Verify US auth fee | $0.0034 (pricing page) vs $0.0147 (localized pages) |
| Conversations location | Not supported (overview) vs `twilio/location` supported (50542, tutorial) |
| `whatsapp/card` in Conversations | Unsupported (50542) vs added Jul 31, 2026 (changelog) |
| Max Price bid units | Smallest unit × 1,000 vs "per 1,000 deliveries" |
| Engage WhatsApp | "WhatsApp campaign with Engage Channels" (intro) vs SendGrid and SMS only (Settings) |
| Memory identifier priority | whatsapp at priority 3 (identity resolution) vs not listed (key terms) |
| Agent Connect outbound | Free-form examples with no window caveat |

**Not documented anywhere we found:** quality-downgrade behavior since the Oct 2025 portfolio change; whether the US marketing block has ended; what `WaId` holds for username users; whether usernames reached worldwide activation; the Flex composer's behavior after the window closes; Flex Insights WhatsApp labeling; Meta's volume-tier thresholds.

## Appendix D: Source index

**WhatsApp core:** /docs/whatsapp, /api, /key-concepts, /best-practices-and-faqs, /sandbox, /self-sign-up, /migrate-numbers-and-senders, /tutorial/whatsapp-business-account, /api/senders, /register-senders-using-api, /direct-send, /guidance-whatsapp-media-messages, /api/error-code-mapping, /api/events, /api/typing-indicators-resource, /api/message-cost-estimate-resource, /tutorial/send-whatsapp-notification-messages-templates, /tutorial/message-template-approvals-statuses

**ISV:** /docs/whatsapp/isv/tech-provider-program, /integration-guide, /faq, /isv/register-senders

**Content API:** /docs/content/content-types-overview, /flows, /whatsapp-flows, /whatsappcard, /twiliocard, /twiliolist-picker, /create-and-send-your-first-content-api-template, /using-content-templates-with-studio

**Messaging:** /docs/messaging/guides/webhook-request, /accepted-mime-types, /services, /tutorials/advanced-opt-out, /features/consent-api, /features/messaging-insights, /features/twilio-health-score-for-messaging, /bulk-messaging/events

**Verify and Lookup:** /docs/verify/whatsapp, /whatsapp/byo, /verification-templates, /preventing-toll-fraud/sms-fraud-guard, /docs/lookup/v2-api

**Conversations, Studio, AI:** /docs/conversations-classic (overview, using-whatsapp-conversations, address-configuration-resource, conversations-limits, delivery-receipts, send-rich-content-messages-with-conversations), /docs/studio/widget-library/send-message and /send-wait-reply, /docs/conversations/orchestrator/concepts, /memory/identity-resolution, /intelligence, /agent-connect

**Flex:** /docs/flex/conversations, /admin-guide/setup/conversations (manage-conversations-whatsapp-addresses, content-templates, leave-and-pause, migrate-from-legacy-messaging), /developer/conversations (send-outbound-messages-via-sms-and-whatsapp, send-content-template, limits), /flex-ui-eol-reference

**Voice:** /docs/voice/whatsapp-business-calling, /twiml/whatsapp

**Segment:** /docs/segment/engage, /engage/settings, /engage/journeys, destinations actions-twilio-messaging and actions-segment-profiles, sources engage-events and twilio-event-streams, /unify/identity-resolution/externalids, /docs/events/segment-quickstart

**Pricing and Help Center:** twilio.com/en-us/whatsapp/pricing and /verify/pricing; help.twilio.com articles 360024008153 (limits), 360037672734 (cost), 53100480177819 (Oct 2026 pricing), 30304057900699 (Jul 2025 pricing), 34591224178331 (marketing limits), 13550552351771 (template changes), 13755712105499 (OBA), 360017773294 (rules), 360039737753 (templates), 360039737793 (policy), 57698950899227 (BSUIDs), 52479775091099 (Flex voice notes), 11011261407771 (Flex Conversations)

**Changelog (2024–2026):** WhatsApp pricing, Max Price, Marketing Messages API, ESU v4, Senders API, Business Calling, usernames and BSUIDs, display-name update, Sticky Sender, Direct Send media, Bulk Messaging templates, template approval events, typing indicators, legacy templates, carousels and buttons
