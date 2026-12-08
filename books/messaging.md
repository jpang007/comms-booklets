---
id: messaging
storage: pmb
order: 1
icon: ✉
short: Programmable Messaging
hero: Programmable Messaging,<br>end to end
blurb: From how a text crosses carrier networks, to 10DLC registration, account architecture, monitoring and deliverability. Built from Twilio's four-milestone onboarding guide and ~80 linked docs.
search_hints: 30007|sticky
---
# Programmable Messaging: the onboarding book

Built 2026-12-07 from Twilio's [Messaging Onboarding guide](https://www.twilio.com/docs/messaging/onboarding), its four milestone pages, and about 80 linked docs, Help Center articles and error pages.

**How to use it**
- Work through it one chapter at a time. Each chapter has knowledge nuggets, code you can run, gotchas, and a self-check with answers.
- **Find it in the Console** cards show where each feature lives, in both the new and legacy Twilio Console, according to the docs. The interactive tools (segment calculator, campaign checker, throughput calculator) are the hands-on part, and the Chapter 20 capstone is a 30-minute CLI exercise.
- ⚠️ **CONFLICT** marks places where Twilio's own docs disagree. Don't quote those numbers to a customer without checking them.
- Help Center articles (help.twilio.com) were read through Twilio's doc search, so a few are excerpts rather than full reads.
- Code samples use the official SDKs (`twilio` for Node and Python). Check parameter names against the current SDK reference before using them in production.
- **Reading the raw file?** It's also the source for `messaging.html`. Blocks fenced with `:::` (nuggets, quizzes, Console cards, checklists, widgets) show up as cards there. Rebuild with `python3 build.py`.

---

## Contents

**Part I: Foundations** (onboarding Milestone 1)
1. How SMS actually works
2. Segments, encoding and what a message costs
3. The message lifecycle

**Part II: Sender strategy** (Milestone 2)

4. Choosing a sender
5. Parent account setup and Trust Hub
6. A2P 10DLC
7. Toll-free verification
8. Short codes
9. International: alphanumeric IDs, regulatory bundles, other channels

**Part III: Build** (Milestone 3)

10. Account architecture
11. Messaging Services, feature by feature
12. Sending and receiving: the API and webhooks
13. Consent, opt-out and HELP
14. Data configuration

**Part IV: Operate** (Milestone 4)

15. Throughput and queueing
16. Monitoring: Insights, Health Score, Alarms
17. Error codes and troubleshooting
18. Deliverability and carrier filtering
19. Fraud: SMS pumping

**Part V: Capstone**

20. Capstone: a messaging program in 30 minutes

**Quizzes:** a 5-question review after each of Parts I–IV, plus a 12-question final exam after the capstone. They mix multiple choice, select-all-that-apply and fill-in-the-blank questions.

Appendix A: Numbers cheat sheet · Appendix B: Conflicts in the docs · Appendix C: Source index

---

# Part I: Foundations

## Chapter 1: How SMS actually works

**Why it matters:** almost every customer problem (filtering, "delivered but not received", slow sends) comes back to how carriers move messages. Learn this model first.

### 1.1 A2P vs P2P
- **P2P** (person-to-person) is people texting each other.
- **A2P** (application-to-person) is a business sending through software. **All Twilio traffic is A2P**, even when it goes out on an ordinary local number.
- Both run on the same carrier networks, but carriers regulate A2P much more strictly. That stricter treatment is why registration, filtering and throughput caps exist.

:::nugget Every Twilio message is A2P
A customer saying "but it's just a normal phone number" doesn't change anything. To US carriers, any message sent through Twilio is application-to-person and must be registered. This one fact explains most of Part II.
:::

### 1.2 The path of a message
1. Your app sends `POST /Messages` to Twilio. The response is the initial status (`queued` or `accepted`).
2. Twilio **queues** the message and releases it at the sender's throughput (MPS, Chapter 15).
3. Twilio hands it to the upstream carrier or SMSC (short message service center) over **SMPP**, the protocol carriers use with each other. Status becomes `sending`, then `sent` once the carrier accepts it.
4. The carrier delivers it to the handset and sends back a **delivery receipt (DLR)**. Status becomes `delivered` or `undelivered`.

```text title="The path of one message"
Your app ──POST──▶ Twilio API ──▶ Twilio queue (MPS-limited)
                                     │
                                     ▼  SMPP
                              Carrier / SMSC ──▶ Handset
                                     │
                 DLR (delivered / undelivered) ◀──┘
                                     │
Your status callback ◀── Twilio ◀────┘
```

**Where the DLR comes from (US/CA):**

| Sender | DLR source |
|---|---|
| 10DLC long code | Carrier |
| Toll-free | Handset |
| Short code | Handset |

**SMPP DLR states:** DELIVRD, UNDELIV, EXPIRED, DELETED, ACCEPTD, UNKNOWN, REJECTD. Status callbacks include `RawDlrDoneDate`, the carrier's timestamp in YYMMDDhhmm format.

> ⚠️ **DLRs are tentative.** A phone that's switched off can still show `delivered`. Carriers sometimes report *filtered* messages as `delivered` on purpose so spammers can't reverse-engineer their filters. A rising "delivered but not received" rate can be hidden filtering.

:::nugget "Delivered" means "a carrier said so"
On 10DLC the receipt comes from the carrier, not the phone. Treat `delivered` as a strong signal, not proof. When delivery matters (OTP, fraud alerts), measure a downstream action instead: the code was entered, or the link was clicked.
:::

### 1.3 MMS
1. The sender wraps the media in a MIME-like package and sends it to the carrier's **MMSC**, a store-and-forward server.
2. The MMSC relays it to the recipient carrier's MMSC, which checks what the device can handle and may transcode the content.
3. The handset gets an SMS notification and downloads the content.
4. If the device can't do MMS, it gets an SMS with a link instead.

**Twilio MMS coverage:**
- US and Canada long codes and toll-free numbers.
- US short codes, which need a one-time enablement fee and reach major carriers only.
- Australian long codes.
- Everywhere else, use the **MMS Converter** (Chapter 11).

### 1.4 The rules
- **TCPA:** the US law on consent.
- **CTIA Messaging Principles & Best Practices:** the industry rules carriers enforce.
- **Twilio Messaging Policy and Acceptable Use Policy (AUP):** Twilio's own rules.
- **Country SMS guidelines:** https://www.twilio.com/en-us/guidelines/sms. Every country is different.

### 1.5 Use-case categories
Twilio groups use cases into **promotional, notifications, verifications (OTP), care and commerce**. The use case drives almost everything downstream:
- one-way vs two-way
- which sender type
- how many Messaging Services
- which 10DLC campaign type

> 💡 **For OTP, recommend Verify.** It needs no A2P registration and no sender provisioning, works across channels, and includes Fraud Guard.

:::quiz
Q: Why does a customer's "normal-looking" local number still need registration?
A: All Twilio traffic is A2P. US carriers require every A2P sender on a 10-digit long code to be registered through A2P 10DLC (a Brand and a Campaign), however ordinary the number looks.
Q: A toll-free message shows `delivered`, but the user says it never arrived. Give two possible explanations.
A: (1) The receipt is tentative. The phone may have been off, or the message dropped after the handoff. (2) Hidden filtering: carriers sometimes report filtered messages as delivered so spammers can't probe their filters. Also check the handset itself (storage, blocked senders, roaming).
Q: What does the MMSC do, and what happens when the device can't do MMS?
A: The MMSC is the carrier's store-and-forward server. It receives the media, relays it between carriers, checks the device's capabilities and transcodes if needed. If the device can't do MMS, it gets an SMS with a link to the content.
:::

---

## Chapter 2: Segments, encoding and what a message costs

**Why it matters:** customers are billed per **segment**, and throughput is counted in segments. A single emoji can double the bill and halve the effective throughput.

### 2.1 The physical limit
One SMS carries **140 bytes**.

| Encoding | Bits per char | Single SMS | Per segment when split | Max body |
|---|---|---|---|---|
| GSM-7 | 7 | **160** | **153** | 1,600 chars |
| UCS-2 | 16 | **70** | **67** | 1,600 chars (UCS-2 effectively ~700) |
| US/CA toll-free, split | – | – | **152** GSM-7 / **66** UCS-2 | |
| RCS (UTF-8) | – | not segmented; billed per 160 in the US | – | 1,600 |

**Concatenation:** when a message is split, each part carries a **User Data Header (UDH)** that tells the phone how to reassemble the parts. The UDH costs 7 characters per segment, which is why 160 becomes 153. A 161-character message is **2 segments**: 153 + 8.

### 2.2 The GSM-7 trap
- GSM-7 is a 128-character set, **not ASCII**. It includes some Greek capitals, accented and Nordic letters, ¡ and ¿.
- **Extension characters count as 2.** These are `^ { } [ ] ~ | € \`. Each needs an escape character first.
- **One non-GSM character switches the whole message to UCS-2.** Common culprits: an emoji, a smart quote (“ ”), an em dash (—), a non-breaking or Unicode space, Chinese or Korean text.
- **Smart Encoding** (a Messaging Service setting) swaps smart quotes, long dashes and Unicode spaces for GSM equivalents. It does **not** convert emoji or non-Latin scripts.

**Try it yourself.** Paste a message into the calculator below. In the booklet it runs live. Then add an emoji or a “smart quote” and watch the segment count jump.

:::widget segment-calculator
:::

This is the logic behind the calculator, simplified. It's useful for a pre-send check in a customer's pipeline:

```js title="segments.js"
const GSM7 =
  "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?" +
  "¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà";
const GSM7_EXT = "^{}\\[~]|€\f"; // each costs 2 (ESC + char)

function countSegments(text, { tollFree = false } = {}) {
  const chars = [...text];
  const isGsm = chars.every(c => GSM7.includes(c) || GSM7_EXT.includes(c));
  if (isGsm) {
    const units = chars.reduce((n, c) => n + (GSM7_EXT.includes(c) ? 2 : 1), 0);
    const per = tollFree ? 152 : 153;
    return { encoding: "GSM-7", units, segments: units <= 160 ? 1 : Math.ceil(units / per) };
  }
  const units = text.length; // UTF-16 code units: emoji count as 2
  const per = tollFree ? 66 : 67;
  return { encoding: "UCS-2", units, segments: units <= 70 ? 1 : Math.ceil(units / per) };
}

countSegments("Your order shipped!");     // GSM-7, 1 segment
countSegments("Your order shipped! 🎉");  // UCS-2, still 1 (22 units)
```

:::nugget One character switches the whole message
Encoding applies to the whole message, never to part of it. A 300-character GSM-7 message is 2 segments. Add one “smart quote” and it becomes a 300-character UCS-2 message: 5 segments. That's 2.5× the cost and 2.5× the throughput, all from one character pasted out of Google Docs.
:::

### 2.3 What a bill is made of
1. A **sender fee**: monthly number rental, or the short code lease.
2. **Per-segment price**, outbound and inbound.
3. **Carrier fees**, passed through.
4. **Registration fees** where they apply: 10DLC brand, vetting and monthly campaign fees (Chapter 6), short code setup and lease (Chapter 8).

**Rule of thumb:** keep SMS **under 320 characters**, which is 2 GSM-7 segments.

### 2.4 Tools
- [Message Segment Calculator](https://twiliodeved.github.io/message-segment-calculator/): shows the encoding, segment count and the characters forcing UCS-2.
- Console message logs show the encoding and segment count of every sent message.
- The `num_segments` field on every Message resource.

### Gotchas
- Copying text from Word or Google Docs adds smart quotes, which forces UCS-2 and doubles the cost.
- A 3-segment message uses 3 units of throughput.
- Link Shortening falling back to the long URL, or the MMS Converter adding a link, can push a message into another segment.

:::quiz
Q: A 150-character message containing “smart quotes”: how many segments, with and without Smart Encoding?
A: Without it, the smart quotes force UCS-2. 150 characters is more than 70, so ⌈150/67⌉ = 3 segments. With Smart Encoding, the quotes become straight quotes, so it's GSM-7 and 150 ≤ 160 = 1 segment.
Q: Why is a split segment 153 characters and not 160?
A: Each part of a split message carries a User Data Header (6 bytes ≈ 7 GSM-7 characters) so the phone can put the parts back together. 160 − 7 = 153.
Q: A customer adds one 🎉 to a 140-character promo. What happens to cost and throughput?
A: The emoji forces UCS-2, and the message is now 142 code units, more than 70. That's ⌈142/67⌉ = 3 segments instead of 1: 3× the cost, and 3× the throughput used per message.
:::

:::console Segment counts in the message logs
- **New and legacy Console:** **Monitor → Logs → Messaging**.
- **What to look at:**
  - The list shows each message's direction, status and **number of segments**.
  - Click a message's date to open **Message Details**: delivery steps (queued, then sent to the carrier), any errors or warnings, and the **Request Inspector** with the HTTP requests behind it.
- **Hands-on:** predict segment counts with the calculator above, then compare with real messages in the logs.
:::

---

## Chapter 3: The message lifecycle

**Why it matters:** every delivery report, data pipeline and troubleshooting call starts from status and error code.

### 3.1 Status paths
```text title="Status state machine"
No Messaging Service:
  queued → sending → sent → delivered | undelivered → (read)
                    ↘ failed

With a Messaging Service:
  accepted | scheduled → queued → sending → sent → delivered | undelivered → (read)
             ↘ canceled             ↘ failed
```

**Initial status:**
- `queued`: no Messaging Service, or a service plus `From`.
- `accepted`: a service with no `From`. Twilio still has to pick the sender.
- `scheduled`: a scheduled message.

| Status | Meaning |
|---|---|
| `accepted` | Messaging Service received it; sender not chosen yet |
| `scheduled` | Waiting for `SendAt` |
| `queued` | Waiting in Twilio's outbound queue |
| `sending` / `sent` | Being handed to the carrier / carrier accepted |
| `delivered` | DLR confirmed (tentative, see 1.2) |
| `undelivered` | DLR said no. Often **30007** (filtered), or the handset was unavailable |
| `failed` | Never left Twilio: queue overflow (30001), opt-out (21610), suspension, media error |
| `read` | RCS or WhatsApp only, with read receipts on |
| `canceled` | Scheduled message canceled |
| `receiving` / `received` | Inbound only |

**How to read error codes:**
- **2XXXX** codes usually mean the API rejected the request (HTTP 400) or the message is `failed`.
- **3XXXX and 6XXXX** codes usually come from a carrier DLR and mean `undelivered`.
- **With a Messaging Service**, some errors that would normally return a 400 are accepted first and then marked `failed` later. Monitor callbacks, not just API responses.

### 3.2 Callback rules
- **No callback is sent for the initial status.** Store it from the API response.
- Messaging Service sends get an extra `queued` callback.
- **Callbacks can arrive out of order.** Rank statuses rather than trusting the last one received.
- Expect roughly **2 callbacks per message**: 10M messages give about 20M callbacks.

Because callbacks arrive out of order, never let a later-arriving but "earlier" status overwrite a final one:

```js title="status-rank.js"
// Higher rank wins. Final states share a rank, so the first one stored is kept.
const RANK = {
  accepted: 0, scheduled: 0,
  queued: 1, sending: 2, sent: 3,
  delivered: 4, undelivered: 4, failed: 4, canceled: 4,
  read: 5,
};

function shouldUpdate(currentStatus, incomingStatus) {
  return (RANK[incomingStatus] ?? -1) > (RANK[currentStatus] ?? -1);
}

shouldUpdate("delivered", "sent"); // false: a late "sent" must not undo "delivered"
shouldUpdate("delivered", "read"); // true
```

:::nugget Store the first status yourself
Twilio never sends a callback for the initial status (`accepted`, `queued` or `scheduled`). If the pipeline only listens to callbacks, the first state never lands in the warehouse. Write the SID and status from the create response first, then let callbacks move it forward.
:::

:::quiz
Q: What's the difference between `failed` and `undelivered`? Give one error code for each.
A: `failed` means the message never left Twilio, for example 30001 (queue overflow) or 21610 (opted out). `undelivered` means a carrier receipt came back negative after handoff, for example 30007 (filtered) or 30003 (unreachable handset).
Q: Why might your database never record `accepted` unless you store it yourself?
A: Twilio doesn't send a callback for the initial status. It only comes back in the API response to the create call.
Q: You get a `delivered` callback, then a `sent` callback. Which is the true state?
A: `delivered`. Callbacks can arrive out of order, so rank statuses and never downgrade a final state.
:::

---

## Quiz: Part I review

Five questions on Chapters 1–3. Answer them all, then submit to see your score and the explanations.

:::exam
MC: On a US 10DLC long code, where does the delivery receipt (DLR) come from?
- [ ] The recipient's handset
- [x] The carrier
- [ ] The Campaign Registry (TCR)
- [ ] Twilio's queue
EXPLAIN: For 10DLC the DLR comes from the carrier. Toll-free and short code receipts come from the handset. That's one reason `delivered` is a strong signal, not proof.
REF: 1

FILL: Once a GSM-7 message is split into several parts, each segment holds ___ characters.
ANSWER: 153
EXPLAIN: Each part carries a User Data Header (about 7 GSM-7 characters) so the phone can put the parts back together: 160 − 7 = 153. On US/CA toll-free it's 152.
REF: 2

MULTI: Which of these characters switch the whole message to UCS-2? Select all that apply.
- [x] 🎉 (an emoji)
- [x] “ (a smart quote)
- [x] — (an em dash)
- [ ] € (the euro sign)
- [ ] @ (the at sign)
EXPLAIN: Emoji, smart quotes and em dashes aren't in GSM-7, so one of them forces the whole message to UCS-2. € is a GSM-7 *extension* character: it costs 2 units but keeps the message in GSM-7. @ is in the basic GSM-7 set.
REF: 2

MC: You send with a `MessagingServiceSid` and no `From`. What status comes back in the API response?
- [ ] queued
- [x] accepted
- [ ] sending
- [ ] scheduled
EXPLAIN: With a Messaging Service and no `From`, the message starts as `accepted` while Twilio picks a sender, then moves to `queued`. No callback is sent for that first status, so store it from the response.
REF: 3

MULTI: Which statements about status callbacks are true? Select all that apply.
- [x] They can arrive out of order
- [x] No callback is sent for the initial status
- [ ] They're sent as JSON
- [ ] Twilio guarantees the `delivered` callback arrives last
- [x] Expect roughly two callbacks per message
EXPLAIN: Callbacks are form-encoded POSTs (not JSON), can arrive out of order, and skip the initial status. Plan for about 2 per message, so 10M messages means about 20M callbacks.
REF: 3
:::

---

# Part II: Sender strategy

## Chapter 4: Choosing a sender

**Why it matters:** the onboarding guide warns that "a poor sender choice can delay launches and add avoidable costs." Some registrations take 8–12 weeks, so this is the decision to make first.

### 4.1 The three qualifying questions
1. **Use case:** OTP, notifications, marketing, two-way conversation?
2. **Recipient location:** this decides which rules apply and which senders exist.
3. **Behavior:** one-way or two-way? Steady or bursty? What volume?

### 4.2 Comparing the options

| | 10DLC long code | Toll-free | Short code | Alphanumeric ID | Intl long code |
|---|---|---|---|---|---|
| Format | +1 NPA-NXX-XXXX | +1 800/833/844/855/866/877/888 | 5–6 digits (US) | ≤11 characters | Local format |
| Where | US (CA allowed but filtered) | US, CA | 14 countries; one per country | ~186 countries, **not US/CA** | ~190 countries |
| Registration | Brand + Campaign (TCR) | Toll-Free Verification | Carrier application | Required in 53 countries | Regulatory bundle |
| Timeline | Brand: minutes; campaign: up to 5 business days (more with manual review) | ~3 business days (3–5) | **8–12 weeks** ⚠️ | Instant to ~16 days | Varies |
| Default MPS | By Trust Score: 3.75–225 | 3 (more via Sales) | 100 | 10 | 10, fixed per number |
| Two-way | Yes | Yes | Yes | **No** | Yes |
| Voice | Yes | Yes | No | No | Usually |
| Cost | Low | Low | High | Usually free | Varies |

### 4.3 Rules of thumb
- **OTP or 2FA only:** Verify.
- **Bursty, high-volume marketing in the US:** short code. It has the most throughput, and carriers pre-vet it, so it sees the least filtering.
- **Medium US volume without the short code wait:** a verified toll-free number (High-Throughput TF goes to 25+ MPS through Sales), or Standard 10DLC with a high Trust Score.
- **Canada:** only short codes and toll-free are approved A2P routes. Long-code A2P to Canada gets filtered.
- **Branded one-way messages outside the US/CA:** alphanumeric sender ID.
- **Two-way outside the US/CA:** an in-country long code, a short code, or WhatsApp.
- **SMS restricted or expensive in a country:** consider WhatsApp.
- **Never "snowshoe".** Spreading the same traffic across many numbers to gain throughput gets filtered. Under Account Based Throughput it doesn't add throughput anyway (Chapter 15).

:::nugget Start the slow registrations first
Short codes take 8–12 weeks, and you pay the lease while you wait. If a short code is even a possibility, start the application in week 1 and launch on toll-free or 10DLC in the meantime. Sender choice is the decision that sets the onboarding timeline.
:::

:::nugget A decision tree that fits on a sticky note
OTP? Use **Verify**. US/CA burst marketing? **Short code**. US/CA steady volume? **Toll-free or 10DLC**. Outside US/CA, one-way and branded? **Alphanumeric ID**. Outside US/CA, two-way? **In-country long code or WhatsApp**.
:::

### 4.4 Forbidden everywhere in the US/CA, on every sender type
- **SHAFT** (sex, hate, alcohol, firearms, tobacco), except with age gating where it's allowed
- cannabis
- third-party lead generation and affiliate marketing
- high-risk financial services: payday loans, third-party loans, student loans, crypto, stock tips. Crypto businesses are limited to 2FA and transactional messages.

:::quiz
Q: A retailer sends flash-sale blasts to 2M US subscribers. What sender, and what timeline risk?
A: A short code, for 100+ MPS and the least filtering. The risk is the 8–12 week approval, during which the customer is already paying. Start the application immediately and bridge with toll-free or 10DLC, sending slower blasts in the meantime.
Q: A Canadian bank wants appointment reminders. Which senders are allowed?
A: Toll-free or a Canadian short code. Canadian carriers don't treat long-code A2P as an approved route and filter it.
Q: A UK brand wants one-way delivery alerts that show its name. What sender, and what opt-out problem does it create?
A: An alphanumeric sender ID. It's one-way, so recipients can't reply STOP. The brand has to offer another opt-out route, such as a link, an app setting, or a separate number.
:::

---

## Chapter 5: Parent account setup and Trust Hub

**Why it matters:** every registration in Chapters 6–9 depends on a properly set-up parent account with an approved Trust Hub profile.

### 5.1 A "fully configured parent account"
The docs never define the phrase. Putting the pieces together, it means all of the following:
1. A **paid** account. Trials can't do toll-free verification or alphanumeric IDs.
2. **2FA enforced**, either on every login or every 30 days. This is required on paid accounts.
3. Users with **least-privilege roles** and notification preferences.
4. **API keys** rather than the Auth Token (Chapter 10).
5. An approved **Trust Hub Primary Business Profile** that identifies the account as **Direct** or **ISV**.
6. **Geo Permissions** locked to the countries the customer actually sends to.
7. Subaccounts and Messaging Services (Chapters 10–11).
8. Status callbacks and alerting (Chapters 14 and 16).

### 5.2 Trust Hub profiles

| Profile | What it unlocks | Notes |
|---|---|---|
| **Primary Business** | Full 10DLC, toll-free, short code, alphanumeric IDs, international, branded voice (SHAKEN/STIR, CNAM) | **Console only, never the API.** Needs legal name matching official records, address, authorized rep, website, social profile URL, **government ID plus selfie** |
| **Primary Individual** | Sole Proprietor 10DLC, international, unbranded voice | |
| **Secondary** | One per end customer of an ISV | Needs an approved Primary Business profile; can be created through the API |

- **Review time:** "up to 48 hours", or "72+ hours" according to the 10DLC guide. You can start Brand registration in parallel.
- An approved profile **does not** certify compliance.
- **New accounts without an approved Primary Business profile are capped at 20,000 messages/day** across all sender types.

:::nugget Trust Hub is the root of the tree
Brands, toll-free verifications, short codes and alphanumeric registrations all depend on the Primary Business profile. If it's wrong (a legal name that doesn't match the IRS record, a dead website), every registration built on it fails or scores badly. Get it exactly right on day 1.
:::

### 5.3 Geo Permissions
- New accounts can send only to their sign-up country. Enable each other country explicitly.
- **Console only**, by account Owners or Admins. Changes take effect immediately. Blocked sends get **21408**.
- "High risk" countries require you to acknowledge the risk of SMS pumping.
- **Subaccounts inherit** the parent's settings by default, and can opt out of inheriting. Accounts in an Organization don't inherit from each other.
- Changes are audited through Monitor events (`sms-geographic-permissions.*`).
- Geo Permissions are the **first line of defense against SMS pumping** (Chapter 19).

:::nugget Geo Permissions: default deny
The right default is "only the countries we actually serve." Every extra enabled country is exposure to SMS pumping fraud, and it's free to keep them off. Treat enabling a country as a change request with a reason.
:::

:::console Account security, profiles and Geo Permissions
- **Geo Permissions:** **Messaging → Settings → Geo Permissions**. Only Account Owners and Admins can change them, and there's no API. High-risk countries need a risk acknowledgement.
- **Audit who changed them:** **Monitor → Insights → Audit → Audit Event Logs**, filtered on `sms-geographic-permissions.*`.
- **Trust Hub profiles:** **Account → Customer Profiles**. That's where the Primary Business Profile is created, and only there.
:::

:::quiz
Q: Why can't an ISV automate creating its own Primary profile?
A: Primary profiles can only be created in the Console. They need ID and selfie verification of an authorized representative. Only Secondary profiles (one per ISV customer) can be created through the API.
Q: A new account is stuck at 20K messages/day. What's the likely cause?
A: It doesn't have an approved Trust Hub Primary Business profile. Accounts without one are capped at 20,000 messages a day across all sender types.
Q: A subaccount needs to send to a country the parent has blocked. What do you change?
A: Either enable the country on the parent (subaccounts inherit it), or turn off inheritance for that subaccount and enable the country only there. Owners and Admins do this in the Console. There's no API for Geo Permissions.
:::

---

## Chapter 6: A2P 10DLC

**Why it matters:** this is the most common US sender and the most common cause of launch delays and support tickets.

### 6.1 The model
- **Who registers:** anyone sending A2P to the US from a +1 10-digit number, hobbyists included. Toll-free and short codes are outside 10DLC.
- **What's registered:** a **Brand** (who is sending) and one or more **Campaigns** (the use case, opt-in, opt-out and HELP). The registry is **TCR** (The Campaign Registry).
- **How numbers attach:** each Campaign is linked to one **Messaging Service**. Every 10DLC number in that service's sender pool is registered to the campaign.
- **Unregistered traffic is blocked with 30034.**

```text title="10DLC object model"
Trust Hub Customer Profile (Primary, or Secondary for ISV customers)
  └── Brand  (EIN, legal name, address → Trust Score)
        └── Campaign  (use case, samples, message flow)  ── 1:1 ──  Messaging Service
                                                                     └── Sender pool: 10DLC numbers
```

### 6.2 Brand types

| | Sole Proprietor | Low-Volume Standard | Standard |
|---|---|---|---|
| Who | US/CA individual with **no EIN** | Has an EIN; **<6,000 segments/day** | Has an EIN; more volume |
| Brand fee (one-time) | $4.50 | $4.50 | $4.50 + $41.50 secondary vetting = **$46** |
| Campaign vetting (one-time, **non-refundable**) | $15 | $15 | $15 |
| Monthly campaign fee | $2 | $1.50 (Low Volume Mixed) to $10 | ~$10, varies by use case |
| Campaigns per brand | 1 | Up to 5 | Up to 5 (more with a reason) |
| Numbers per campaign | **1** | Many | Many |
| T-Mobile daily cap | 1,000 | 2,000 | 2,000–200,000 by Trust Score |

- TCR fees went up on **Aug 1, 2025**: brand $4 → $4.50, vetting $40 → $41.50, appeal $10 → $11, plus Authentication+ at $12.50 per retry for public companies. ⚠️ Some Help Center pages still show the old numbers.
- Monthly campaign fees start at approval and continue until the campaign is deleted.

### 6.3 Trust Score, throughput and daily caps
Standard brands get a **Trust Score from 0 to 100** from secondary vetting.

| Trust Score | Total SMS MPS (AT&T / T-Mobile / Verizon each) | MMS MPS per carrier | T-Mobile daily cap |
|---|---|---|---|
| 75–100 | **225** (75 each) | 40 | 200,000 |
| 50–74 | 120 (40 each) | 20 | 40,000 |
| 25–49 | 12 (4 each) | 5 | 10,000 |
| 1–24 | 12 (4 each) | 5 | 2,000 |
| 0 (Low-Volume Standard) | 12 | 5 | 2,000 |
| Low Volume Mixed campaign, any score | 3.75 (1.25 each) | 5 | 2,000 |

- **MPS belongs to the campaign** and is shared across all of its numbers. Adding numbers adds nothing.
- Minor carriers: US Cellular follows your rate up to 8 MPS. Others get 1 MPS per number.
- **The T-Mobile daily cap is per EIN, across every brand, account and provider.** A customer that also sends through another vendor shares the cap. Going over gives **30023**. The cap resets at **midnight Pacific**.
- **Trust Scores don't change on their own.** Low scores usually come from data that doesn't match IRS records or from a small business footprint. To appeal, email 10dlc-onboarding@twilio.com with the IRS EIN letter. The appeal fee is $11.
- Special use cases with their own fees and throughput: charity ($3/mo), emergency, K-12, political (needs a Campaign Verify token for an unlimited T-Mobile cap), agents/franchise ($30/mo, 1 MPS per number), proxy, social. Verified government entities get unlimited T-Mobile volume.

:::nugget The Trust Score is set at submission
Trust Scores don't improve with good behavior. They're calculated from the brand data you submit. The biggest lever is making the legal name, EIN and address match the IRS record **exactly**, before submitting. Afterward your only route is an appeal with the EIN letter.
:::

:::nugget The T-Mobile cap follows the EIN, not the account
A customer using Twilio and another SMS vendor shares one T-Mobile daily cap across both. If they hit 30023 while their Twilio volume looks low, ask what else is sending under that EIN.
:::

### 6.4 Registration step by step (direct brand)
1. **Gather data.** It must match the IRS/EIN record exactly: legal name, address, EIN. This is the single biggest factor in Trust Score.
2. **Primary Customer Profile** in Trust Hub (Chapter 5). This is done once.
3. **Brand.** Go to Trust Hub, then Registrations, then A2P Brands.
   - Public for-profit companies need 2FA through `brand_contact_email` (since Oct 17, 2024).
   - Results usually come back in minutes.
   - `IN_REVIEW` means manual review, which takes 7+ business days.
   - The other statuses are `APPROVED`, `FAILED` (with a reason) and `SUSPENDED`.
4. **Campaign.** Choose the brand, a Messaging Service and the use case. Provide:
   - a description
   - the **message flow** (the CTA, or call to action)
   - 2–5 sample messages
   - opt-in, opt-out and HELP keywords and replies
   - privacy policy and terms URLs

   Vetting takes **up to 5 business days**. Open a ticket after 10.
5. **Numbers.** **Add every number to the Messaging Service before submitting.** After approval, number registration can take up to 24 hours. Sends fail with **30035** until it finishes. Don't remove and re-add numbers, because that restarts registration.

Check registration status from code instead of clicking through the Console. This is useful for ISVs with many brands:

```python title="check_10dlc.py"
import os
from twilio.rest import Client

client = Client(os.environ["TWILIO_API_KEY"], os.environ["TWILIO_API_SECRET"],
                os.environ["TWILIO_ACCOUNT_SID"])

brand = client.messaging.v1.brand_registrations("BNxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx").fetch()
print("Brand:", brand.status)          # PENDING | APPROVED | FAILED | IN_REVIEW ...

for campaign in client.messaging.v1.services("MGxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx") \
                                    .us_app_to_person.list():
    print("Campaign:", campaign.sid, campaign.campaign_status)
```

**Sole Proprietor specifics:**
- One campaign and one number. If the pool has more than one number, Twilio registers **a random one**.
- An OTP goes to a real US/CA mobile (not a CPaaS number), and must be answered within **24 hours**.
- Reuse limits across all of TCR: email ≤10, address ≤10, mobile ≤3.

### 6.5 What makes a campaign get approved
**Message flow / CTA is the #1 rejection reason.** It must show:
- **how** the user opts in, with no pre-checked boxes
- the brand name
- message frequency
- "Msg & data rates may apply"
- how to get help and how to stop
- links to terms and privacy

Reviewers click the links. An opt-in behind a login needs hosted screenshots. A verbal opt-in needs the script.

```text title="A message flow that passes"
Customers opt in on our checkout page at https://example.com/checkout by
checking an unchecked box labeled: "Text me order updates from Acme Shoes.
Msg frequency varies. Msg & data rates may apply. Reply HELP for help, STOP
to cancel. See Terms (https://example.com/sms-terms) and Privacy
(https://example.com/privacy)." Screenshot: https://example.com/optin.png
```

**Other requirements:**
- The privacy policy must say mobile data is **not shared** with third parties for marketing.
- The terms must cover: program name, rates disclosure, frequency, support contact, HELP/STOP, a privacy link, and "carriers are not liable for delayed or undelivered messages."
- Consent can't be a condition of purchase.
- **Mixed campaigns** cover 2–5 sub-use cases. Each needs its own samples and opt-in.
- Common rejections:
  - vague descriptions
  - samples without opt-out language
  - **public URL shorteners** (bit.ly)
  - a website TCR can't verify
  - a brand, description, samples and flow that don't match each other

**Granular rejection codes:**
- **30907** website
- **30908** privacy policy
- **30909** incomplete CTA
- **30910** not English
- **30911** duplicate sample text
- **30898** more than 5 brands per EIN
- **30883 / 30884 / 30897** prohibited content. **These can't be resubmitted.**

:::nugget Reviewers click every link
Campaign vetting is done by a person who opens your URLs. A privacy page that 404s, an opt-in behind a login with no screenshot, or a website for a different business is an instant rejection. Before submitting, open every link yourself in an incognito window.
:::

### 6.6 ISVs
**Hierarchy:** the ISV's Primary profile (Console only), then a **Secondary profile per customer**, then a **Brand per customer** (each with its own fee and Trust Score), then Campaigns.

**Architectures:**
- **Preferred (#1):** a subaccount per customer and a Messaging Service per use case.
- **Compatible but risky (#2, #4):** shared subaccount or no subaccounts. One bad customer can get the whole primary account suspended.
- **#3, #5, #6 are incompatible.** Restructure them to #1.

**Gotchas:**
- Register the **customer's** business details and website, never the ISV's. This is the top ISV rejection cause, for both 10DLC and toll-free.
- Restructuring into subaccounts **resets Twilio-managed opt-out lists**. Export them first.
- Use the API for many customers and the Console for a few. `SkipAutomaticSecVet=true` skips secondary vetting per brand.

:::quiz
Q: A customer sends order confirmations and weekly promos from one number. How many campaigns, and of what type?
A: Either one Mixed campaign covering both sub-use cases (each with its own samples and opt-in), or, cleaner, two Messaging Services with two campaigns (Account Notifications and Marketing). Two campaigns cost more but give each its own MPS, number pool and reporting.
Q: A Trust Score came back at 42. What throughput does that give, why did it probably happen, and what do you do?
A: 12 MPS total and a 10,000/day T-Mobile cap. The usual cause is brand data that doesn't match the IRS record, or a small business footprint. Fix the data and appeal with the IRS EIN letter ($11). For more volume, consider toll-free or a short code.
Q: A customer added 3 numbers to a Sole Proprietor campaign. Two get 30034. Why?
A: Sole Proprietor allows exactly one number. Twilio registers one at random and the rest stay unregistered, which gives 30034. Remove the extra numbers or upgrade to a Standard brand.
Q: A customer hits 30023 every afternoon, but their Twilio volume is under the cap. What's going on?
A: The T-Mobile daily cap is per EIN across all providers and brands. Another vendor, or another brand on the same EIN, is using part of it. The cap resets at midnight Pacific.
:::

**Draft a campaign in the checker.** It starts with a weak submission, the kind that gets rejected. Fix it until every check passes, or load the passing example to compare. It tests against Twilio's documented field limits and pre-submission checklist, and writes the API call for you:

:::widget campaign-checker
:::

:::console A2P 10DLC registration
- **Guided registration:** **Messaging → Regulatory Compliance → Onboarding**. It walks through Customer Profile, then Brand, then Campaign, and its first questions (business location, tax ID) decide the brand type.
- **Status of registrations:** **Messaging → Regulatory Compliance → Brands** and **→ Campaigns**. The API equivalent is the campaign's `campaign_status`.
- **Customer Profiles (Trust Hub):** **Account → Customer Profiles**. Primary profiles can only be created here, not through the API.
- **Get notified instead of checking:** Event Streams has an A2P collection of registration events (brand, campaign and number status). See the card in Chapter 14.
- **Hands-on:** draft the submission in the campaign checker above. Don't submit registrations with made-up details; brand registration also charges fees.
:::

---

## Chapter 7: Toll-free verification

### 7.1 The basics
- Toll-free covers 800, 833, 844, 855, 866, 877 and 888.
- **Since Jan 31, 2024, unverified toll-free numbers are fully blocked** from sending to the US/CA, with error **30032**, and you are still charged.
- There's no brand or campaign: just one verification per number. It's free.
- **Default 3 MPS.** High-Throughput Toll-Free (25+ MPS) is available through Sales.
- The carrier **also** enforces STOP on toll-free (Chapter 13).

### 7.2 Process
**Prerequisites:**
- A **paid** account.
- An approved Primary or Secondary profile.
- In the new Console, select "Business / Nonprofit / Sole Proprietor" when buying, or toll-free numbers won't appear.

**Submit through either:**
- the Console: "Finish setting up your number", or Regulatory Information, then Verify
- the API: `POST https://messaging.twilio.com/v1/Tollfree/Verifications`

**Key fields:**
- `BusinessName`, `BusinessWebsite`, `NotificationEmail`
- `UseCaseCategories` and `UseCaseSummary`
- `ProductionMessageSample`
- `OptInType`: VERBAL, WEB_FORM, PAPER_FORM, VIA_TEXT, MOBILE_QR_CODE or IMPORT
- `OptInImageUrls`, which must be **publicly hosted**
- `MessageVolume`
- The **business registration number, authority and country**. These are required for every business type except Sole Proprietor. Authorities include EIN, CBN, CRN, VAT and others.

```python title="submit_tfv.py (abridged)"
verification = client.messaging.v1.tollfree_verifications.create(
    tollfree_phone_number_sid="PNxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    business_name="Acme Shoes Inc",            # the END business, not the ISV
    business_website="https://acmeshoes.com",
    notification_email="compliance@acmeshoes.com",
    use_case_categories=["ACCOUNT_NOTIFICATIONS"],
    use_case_summary="Order and shipping updates for customers who opt in at checkout.",
    production_message_sample="Acme Shoes: your order #1234 shipped. Reply STOP to opt out.",
    opt_in_type="WEB_FORM",
    opt_in_image_urls=["https://acmeshoes.com/sms-optin.png"],   # must be public
    message_volume="10,000",
    # also required unless SOLE_PROPRIETOR: business type, registration number, authority, country
    # ...plus business address and contact fields
)
print(verification.sid, verification.status)   # PENDING_REVIEW

# Later: poll it, or subscribe to the toll-free verification events in Event Streams
v = client.messaging.v1.tollfree_verifications(verification.sid).fetch()
print(v.status, getattr(v, "rejection_reason", None))
```

**Review:**
- Takes about 3 business days.
- API statuses: `PENDING_REVIEW`, then `TWILIO_APPROVED` or `TWILIO_REJECTED`.

### 7.3 Rejections
- A rejection opens a **7-day edit window** for priority resubmission (`edit_allowed`, `edit_expiration`). After that it expires (**30437**) and goes back into the normal queue.
- **Can't be resubmitted:** spam (30442), deceptive marketing (30470), credit repair (30467), SHAFT (30455).
- **Fixable:**
  - **30445 / 30472:** business can't be verified. The name, website and email domain don't match, or an ISV submitted its own details.
  - 30495: volume too high for the use case.
  - 30493: terms missing.
  - 30509: opt-in URL can't be reached.
  - 30547: CTA has no opt-out.
- A disclosure in the terms **does not** satisfy one required in the CTA. They have separate error codes.
- **Deleting** a verification can't be undone and puts you at the back of the queue. Resubmit instead whenever you can. Deleting is the only option after a "not resubmittable" rejection.

:::nugget The 7-day window
A rejected toll-free verification gets priority review if it's edited and resubmitted within 7 days. After that it goes to the back of the normal queue. Build the habit: rejection email in the morning, fix submitted by end of day.
:::

### 7.4 Gotchas
- **Ported toll-free numbers must be verified again.** Verification doesn't transfer between providers, and submitting before the port completes gives **30447**.
- Moving a number between subaccounts also means resubmitting (Chapter 10).
- 527 political organizations need a Campaign Verify token, and ISVs need one per political customer.
- Toll-free segments are 152/66 characters, not 153/67.
- Don't put more than one toll-free number in a Messaging Service pool. That's snowshoeing.

:::console Toll-free verification status
- **New Console:** **Trust Hub → Trust Hub → Registrations** tab. Rejected requests show **Edit & resubmit** there, within the 7-day priority window.
- **Legacy Console:** **Phone Numbers → Manage → Active numbers** → the toll-free number → **Regulatory Information**.
- **Status meanings:**

| Status | What the number can do |
|---|---|
| Not verified | Restricted |
| Verification in progress | Pending |
| Approved | Verified |
| Rejected | Pending if resubmittable; Blocked if not; Restricted after 7 days |

- **Buying a toll-free number (new Console):** **Communications → Numbers & senders → Phone Numbers → Set up a new phone number**. Choose **Business / Nonprofit / Sole Proprietor**, or toll-free numbers won't be offered.
:::

:::quiz
Q: Toll-free verification was rejected 5 days ago. What should the customer do, and why does the timing matter?
A: Fix the issue and resubmit today. They have 2 days left of the 7-day edit window, which gets priority review. After that it expires (30437) and joins the normal queue. Don't delete and recreate it, which goes to the back of the line.
Q: An ISV's verification failed with 30445. What's the most likely mistake?
A: The ISV submitted its own business details, website or email domain instead of the end customer's, so the business can't be verified.
Q: A customer is porting toll-free numbers from another provider. What should they plan for?
A: Re-verifying every number, because verification doesn't transfer. They can only submit after the port completes (otherwise 30447). Unverified numbers are blocked (30032), so expect a gap of about 3 business days or more. Have a backup sender ready.
:::

---

## Chapter 8: Short codes

### 8.1 Facts
- 5–6 digits in the US (3–7 elsewhere). Available in **14 countries**. Twilio manages carrier approval in the US, UK and Canada.
- **100 MPS** by default; more for a fee. Supports SMS and MMS.
- Random, vanity or self-leased.
- The US and Canada each need **their own** short code.

### 8.2 Timeline
1. Twilio review: 1–2 weeks.
2. Payment.
3. Carrier review: 6–10 weeks.

The total is **8–12 weeks**. ⚠️ Different docs say 6–10, 8–10 and 8–12. You can't use the code while approval is pending.

### 8.3 US costs

| Item | Cost |
|---|---|
| Setup | $1,000 (+$500 MMS) |
| Random lease | $3,000/quarter or $11,000/year |
| Vanity lease | $4,500/quarter or $16,500/year |
| Self-leased | $1,500/quarter |
| Per message | ~$0.0079 SMS out / $0.0075 in; MMS $0.02 / $0.01; plus carrier fees |
| Canada | $3,000 setup + $3,000/quarter |
| UK | $5,000/quarter |

**Billing gotchas:**
- You pay **before** the code goes to carriers, and keep paying while approval drags on.
- Renewal is charged 2 weeks before the lease date.
- You can't pay from your Twilio balance.

### 8.4 The application
**The CTA mockup is mandatory.** It can be a web page, signage or a verbal script. It must show:
- the program name and description
- **"Message and data rates may apply"**, worded exactly. Writing "standard" gets rejected.
- message frequency
- HELP and STOP instructions
- links to the terms and privacy policy

**Program types:**
- Single-message (2FA, receipts): needs "1 msg/request" plus another channel.
- Recurring: needs frequency plus HELP/STOP.

Carriers have broad discretion and may reject "competitive" use cases. The rulebook is the **CTIA Short Code Monitoring Handbook**.

:::nugget Get the wording exactly right
"Message and data rates may apply" passes. "*Standard* message and data rates may apply" gets rejected in the US. Short code reviewers check the CTA wording exactly, so copy it word for word.
:::

### 8.5 Running a short code
- **Twilio does not handle STOP or HELP on short codes by default.** The customer must handle them, or turn on Advanced Opt-Out (Chapter 13).
- **Carrier audits:** high-severity findings (prohibited content, no valid opt-in, ignoring STOP) mean **immediate suspension**. Twilio usually gives about a week to fix findings, and 2 business days for opt-out fixes. **Restoring a suspended short code takes 30+ days.**
- Add long codes to the same pool so **Short Code Reroute** covers small carriers that don't support short codes (30006).

:::quiz
Q: A customer says "we'll launch on a short code in 4 weeks." What do you tell them, and what should they use in the meantime?
A: Plan for 8–12 weeks. Twilio review takes 1–2 weeks and carriers 6–10. They can't send on the code until it's approved, and they're billed meanwhile. Bridge with a verified toll-free number or 10DLC.
Q: A CTA says "Standard message and data rates may apply." Will it pass?
A: No. In the US the wording must be exactly "Message and data rates may apply". The word "standard" gets it rejected.
Q: Why is enabling Advanced Opt-Out on a short code a compliance risk?
A: Advanced Opt-Out overrides the keywords and responses in the approved short code application. If they don't match exactly, the program no longer matches what carriers approved, which is an audit finding.
:::

---

## Chapter 9: International

### 9.1 Alphanumeric sender IDs
- **Not available in the US or Canada.** Supported in about 186 countries; **53 require pre-registration** (up to about 16 days). The rest are "dynamic": use it straight away.
- **One-way only.** Recipients can't reply, so **STOP doesn't work**. You must offer another opt-out route, and explicit opt-in is still required.
- **Format:** at most 11 characters, made of ASCII letters, digits and spaces (some symbols allowed), with **at least one letter**. Some carriers enforce a minimum length.
- **Default 10 MPS.**
- Paid accounts only. Enable it in Messaging, then Settings, then General, and add it to a Messaging Service. Register it through Trust Hub, then Registrations, then Alphanumeric Sender IDs.
- **Pool behavior:**
  - The service uses the alphanumeric ID automatically where it's supported, unless there's a short code for that country.
  - Elsewhere it falls back to a number in the pool.
  - It takes priority **even when it has a backlog, and never falls back** to a long code because of load.

### 9.2 Regulatory bundles (international numbers)
**What they are:**
- A **Regulation** is the rule set for one country, number type and end-user type.
- A **Bundle** holds the End-User, Supporting Documents and Address that satisfy it.
- The "end user" is whoever **answers the call or receives the message**. That's usually the customer's business, not Twilio and not an ISV.

**Steps:**
1. Read the country guidelines.
2. Collect documents.
3. Go to Phone Numbers, then Regulatory Compliance, then Bundles, and create the bundle (it starts as a Draft).
4. Submit it. Review usually takes up to 3 business days, but can take weeks in some regions.
5. Assign the bundle to the number.
6. The number then gets a **second review**.

**Gotchas:**
- Names must match **exactly** across all documents.
- Proof of address must be under 3 months old, other documents under 1 year. No P.O. boxes or virtual addresses.
- **End-Users and Documents can't be shared** across accounts or subaccounts. ISVs repeat them per subaccount.
- Changing a number's mapping restarts review. Only Draft bundles can be deleted.
- **When regulations change:**
  - The bundle gets a `valid_until` date.
  - Use **Bundle Copies** to update it without interrupting provisioning.
  - Miss the date and the bundle becomes rejected.

### 9.3 Capabilities
- Any SMS-capable number can send one-way internationally. **Two-way needs an in-country number.**
- Numbers outside +1 can't send to the US/CA (**21612**).
- International toll-free numbers are mostly voice-only.
- International long codes run at **10 MPS per number**, and you add numbers to scale. That's the opposite of the US rule.
- Some countries have local quirks. France, for example, doesn't allow A2P on local long codes. **Always check the country guidelines.**
- **WhatsApp** is the fallback where SMS is restricted. It sends text at 10 MPS and media at 1.5 MPS (Help Center figure), or 80 messages per second (queue table). ⚠️

:::nugget "Add more numbers" depends on the country
In the US/CA, adding numbers for throughput is snowshoeing, gets filtered, and doesn't help under ABT. Internationally, long codes are fixed at 10 MPS each, so adding numbers is the *documented* way to scale. Always ask which country first.
:::

:::quiz
Q: A customer adds an alphanumeric ID to a pool used for UK two-way support. What breaks?
A: The alphanumeric ID takes priority for UK recipients, so outbound messages go out from it and customers can't reply. Two-way support breaks, and so does STOP. Use a separate Messaging Service with a UK long code for support.
Q: An ISV needs German numbers for 40 customers. How many bundles, and why?
A: At least 40, one per customer subaccount. The end user is each customer's business, and End-Users and Supporting Documents can't be shared across accounts or subaccounts.
Q: Why is "add more numbers" right for France or the UK but wrong for the US?
A: International long codes are capped at 10 MPS per number, so adding numbers is how you scale. In the US/CA, throughput is set per campaign or account (ABT), and spreading traffic across numbers is snowshoeing, which carriers filter.
:::

---

## Quiz: Part II review

Five questions on Chapters 4–9.

:::exam
MC: Which are the only approved A2P routes for messaging recipients in Canada?
- [ ] 10DLC long codes and toll-free
- [x] Short codes and toll-free
- [ ] Alphanumeric sender IDs and short codes
- [ ] Any sender, as long as it's registered with TCR
EXPLAIN: Canadian carriers treat only short codes and toll-free numbers as approved A2P routes. Long-code A2P to Canada gets filtered, and alphanumeric IDs aren't available in the US or Canada.
REF: 4

FILL: The 10DLC T-Mobile daily cap is shared across every brand, account and provider that uses the same ___.
ANSWER: EIN | tax id | tax ID number | employer identification number
EXPLAIN: The cap is per EIN. A customer also sending through another vendor under the same EIN shares one cap, which explains mysterious 30023 errors.
REF: 6

MULTI: Which of these commonly get a 10DLC campaign rejected? Select all that apply.
- [x] Sample messages that use a public URL shortener like bit.ly
- [x] Sample messages with no opt-out language
- [x] An opt-in page behind a login, with no hosted screenshots
- [ ] Linking the campaign to a Messaging Service
- [ ] A privacy policy saying mobile data isn't shared with third parties
EXPLAIN: Public shorteners, missing opt-out language and opt-ins reviewers can't see are classic rejections. A Messaging Service is *required* for 10DLC, and a privacy policy saying data **isn't** shared is exactly what reviewers want to see.
REF: 6

MC: A toll-free verification was rejected. How long does the customer have to edit and resubmit for priority review?
- [ ] 24 hours
- [ ] 3 business days
- [x] 7 days
- [ ] 30 days
EXPLAIN: There's a 7-day edit window (`edit_allowed`, `edit_expiration`). After that the request expires (30437) and goes back into the normal queue. Don't delete and recreate it.
REF: 7

MC: Why can't recipients reply STOP to an alphanumeric sender ID?
- [x] Alphanumeric sender IDs are one-way, so recipients can't reply at all
- [ ] Twilio blocks replies to protect the brand
- [ ] Only short codes support STOP
- [ ] Carriers remove the STOP keyword
EXPLAIN: Alphanumeric IDs are one-way only. Brands still need explicit opt-in and must offer another opt-out route, such as a link or an app setting.
REF: 9
:::

---

# Part III: Build

## Chapter 10: Account architecture

**Why it matters:** the architecture document is the main thing you deliver in an onboarding. It determines compliance blast radius, reporting and billing.

### 10.1 Building blocks
**Subaccounts** are child accounts that behave like standalone accounts:
- They have their own numbers, keys, spend, logs and errors.
- **A compliance violation stays inside one subaccount.** Traffic sent from the parent puts everything at risk.
- **Default cap: 1,000 per parent**, which Support can raise. ⚠️ The onboarding page says "unlimited".
- Billing rolls up to the parent's single balance. If the parent is suspended, all subaccounts are too.

**Messaging Services** are a pool of senders for one use case, throughput profile and brand. They're required for 10DLC (Chapter 11).

### 10.2 Patterns

```text title="Direct (B2C)"
Parent (admin, 2FA, Trust Hub Primary, Geo Permissions)
├── Dev subaccount
├── Staging subaccount
├── BU / Region A subaccount
│   ├── MS: Marketing      (10DLC campaign: Marketing, or a short code)
│   ├── MS: Notifications  (10DLC campaign: Account Notifications)
│   └── OTP → Verify service
└── BU / Region B subaccount ...
```

```text title="ISV (B2B)"
Parent: admin shell, NEVER sends
├── Dev, Staging subaccounts
├── Customer 1 subaccount (Secondary profile, Brand)
│   ├── MS: Use case A (Campaign)
│   └── MS: Use case B (Campaign; more fees, but its own MPS and pool)
├── Customer 2 subaccount ...
```

:::nugget The parent account never sends
Subaccounts contain compliance damage. If a carrier or Twilio acts on a violation, the damage stays in one subaccount. Traffic sent from the parent puts *everything* at risk. For ISVs, the parent is an admin shell. For direct customers, it still shouldn't be a production sender.
:::

### 10.3 Credentials

| Key type | Access | Created in |
|---|---|---|
| Main | Same as Account SID + Auth Token | Console only |
| Standard | Everything except `/Accounts` and key management | Console or API |
| Restricted | Only the permissions you grant | Keys v1 API |

- **Parent API keys can't reach subaccount resources.** The parent SID and token *can* reach subaccount v2010 resources (`/2010-04-01/...`).
- **Subdomain products** (`studio.`, `taskrouter.`, `messaging.`, and others) need subaccount credentials. **Create keys inside each subaccount.**
- Use one key per purpose or service, revoke keys you don't use, and use Restricted keys for least privilege. Keys are region-bound (US1, IE1, AU1).

Provisioning a customer subaccount with its own API key:

```python title="provision_customer.py"
import os
from twilio.rest import Client

parent = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])

# 1. Subaccount: name it after the customer's primary key in your database
sub = parent.api.v2010.accounts.create(friendly_name="cust_8841")

# 2. Key created INSIDE the subaccount (a parent key can't reach subaccount resources)
sub_client = Client(sub.sid, sub.auth_token)
key = sub_client.new_keys.create(friendly_name="cust_8841-prod-sender")
print(sub.sid, key.sid)   # store key.secret now: it's shown only once

# 3. From now on, use the subaccount key
api = Client(key.sid, key.secret, sub.sid)
```

### 10.4 Subaccount lifecycle
- **Suspended:** can't send or receive, but **numbers are still billed**.
- **Closed:** permanent. Numbers are released and data is deleted 30 days later. **Transfer any numbers you want to keep first.**
- **Number transfer:** done with the main account's credentials, by POSTing to the IncomingPhoneNumber resource with `AccountSid=<target>`.
  - **A2P, toll-free verification and Trust Hub enrollment must be resubmitted** after a transfer.
  - WhatsApp senders don't move with the number; that needs a ticket.

```python title="transfer_number.py"
# Parent credentials only. Re-register A2P / TFV afterwards!
parent.incoming_phone_numbers("PNxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx") \
      .update(account_sid="ACtarget_subaccount_sid")
```

:::quiz
Q: Sketch an architecture for an ISV with 300 customers. Where do 10DLC costs grow?
A: A parent admin shell that never sends; dev and staging subaccounts; 300 production subaccounts, each with a Secondary profile, a Brand and a Messaging Service per use case. Costs grow per customer brand ($4.50, or $46 with secondary vetting), per campaign ($15 vetting plus a monthly fee), and with every extra use-case service you add per customer.
Q: A developer's parent-account API key gets 404s on a subaccount's Messaging Service. Why?
A: Parent API keys can't reach subaccount resources, and Messaging Services live on the `messaging.` subdomain, which needs the subaccount's own credentials. Create the key inside the subaccount.
Q: A customer wants to move numbers from the parent into new subaccounts. List three things that break.
A: (1) A2P 10DLC registration must be redone. (2) Toll-free verification must be resubmitted. (3) Twilio-managed opt-out lists reset, so export them first. Trust Hub enrollment and WhatsApp senders also need attention.
:::

---

## Chapter 11: Messaging Services, feature by feature

**Limits:**
- **400 numbers per pool** by default (21714)
- **one alphanumeric ID per country**
- **10,000 services per account** (30995)
- an empty pool gives 21704
- deleting a service is permanent

| Feature | What it does | When to use it | Gotchas |
|---|---|---|---|
| **Sender pool** | Holds alphanumeric IDs, short codes, long codes, toll-free, RCS and WhatsApp senders. Priority: **RCS → short code → alphanumeric → long code / toll-free**. In Canada, toll-free beats long code. Load is spread across idle senders. | Always | ≤1 toll-free number per pool. WhatsApp is used only when `To` starts with `whatsapp:`. Passing `From` turns off auto-selection but keeps the other features. |
| **Country Code Geomatch** | Picks a sender from the recipient's country | Always on | Falls back to a US number, then any number |
| **Area Code Geomatch** | Picks a matching or overlay area code. US/CA SMS only | Local-presence use cases | Otherwise falls back to any US/CA number |
| **Sticky Sender** | Keeps the same `From` per recipient. SMS and WhatsApp, not RCS | Conversations, care | **Don't use it for OTP.** Removing a number deletes its mappings. |
| **Smart Encoding** | Swaps Unicode look-alikes for GSM-7 | Almost always | Doesn't change emoji |
| **MMS Converter** | MMS to SMS with a `p.twil.io` link (live 365 days) when the carrier can't do MMS | Any MMS program | Billed as SMS, and the link adds characters. Doesn't let a non-MMS number send media |
| **RCS fallback** | Falls back to SMS via `FallbackFrom`, or the single SMS sender in the pool | RCS programs | Must be on the same account |
| **Validity Period** | 1–36,000 s, default **36,000 (10 h)** | Time-sensitive messages such as OTP | Only applies inside Twilio; carriers can hold messages longer |
| **Scheduling** | `ScheduleType=fixed` + `SendAt`, **15 min–35 days** ahead, 500K per account | Reminders, campaigns | **Needs `MessagingServiceSid`**, or the message sends immediately. Opt-outs don't cancel scheduled messages; they fail with 21610. Part of Engagement Suite (paid) |
| **Link Shortening** | Your branded domain plus 10 characters, with click and preview webhooks | Any message with links | Needs a domain you own and Engagement Suite. Mappings last **90 days**. Rate limit 2,000 req/s (20429). On outage it sends the long URL by default |
| **Advanced Opt-Out** | Custom keywords and replies, per language and country | Multi-country, short codes | **Only Support can turn it off** (Chapter 13) |
| **Inbound handling** | Defer to the sender's webhook (default), one service-level webhook, or auto-create a Conversation | Two-way | Proxy numbers must stay on "defer" |
| **Status callback** | One delivery-status URL for the whole service | Always | A per-message `StatusCallback` overrides it |

**Sender selection, step by step:**
1. Known recipient with Sticky Sender on: use the mapped sender.
2. Otherwise: Country Code Geomatch, then Area Code Geomatch if it's on, then the priority order above.

Creating a service with sensible defaults and adding a sender:

```python title="create_service.py"
svc = api.messaging.v1.services.create(
    friendly_name="Notifications",
    status_callback="https://hooks.example.com/twilio/status",
    sticky_sender=True,
    smart_encoding=True,
    mms_converter=True,
    area_code_geomatch=True,
    validity_period=14400,              # 4 h: stale notifications are worse than none
    use_inbound_webhook_on_number=True, # "defer to sender's webhook"
)
api.messaging.v1.services(svc.sid).phone_numbers.create(
    phone_number_sid="PNxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
print(svc.sid)  # MG...
```

Scheduling a message, then canceling it:

```python title="schedule.py"
from datetime import datetime, timedelta, timezone

send_at = datetime.now(timezone.utc) + timedelta(days=1)    # 15 min to 35 days ahead
msg = api.messages.create(
    to="+15558675310",
    messaging_service_sid=svc.sid,      # REQUIRED, or it sends immediately
    body="Reminder: your appointment is tomorrow at 10am. Reply STOP to opt out.",
    schedule_type="fixed",
    send_at=send_at,
)
print(msg.status)                       # scheduled (no callback for this)

api.messages(msg.sid).update(status="canceled")   # this DOES fire a callback
```

:::nugget Sticky Sender: good for conversations, wrong for OTP
Sticky Sender keeps one number per recipient, which makes a conversation feel continuous. Twilio specifically advises **against** it for OTP and account security. Keep OTP on Verify, or at least in its own service.
:::

:::nugget Scheduling needs a Messaging Service
If you pass `ScheduleType` and `SendAt` without a `MessagingServiceSid`, the message **sends immediately**. No error, no warning. It's an easy way to text 50K people "Your appointment is tomorrow" a week early.
:::

:::quiz
Q: Why can't you schedule a message without a Messaging Service, and what happens if you try?
A: Scheduling is a Messaging Service (Engagement Suite) feature. Without a `MessagingServiceSid`, Twilio ignores the schedule and sends right away.
Q: A customer adds a UK short code to a pool that already has a UK alphanumeric ID. Which one sends?
A: The short code. Pool priority is RCS, then short code, then alphanumeric, then long code or toll-free, and alphanumeric IDs aren't used in a country where the pool has a short code.
Q: Which features cost extra (Engagement Suite)?
A: Message Scheduling and Link Shortening, with click tracking. Smart Encoding, geomatch, Sticky Sender and the MMS Converter are standard Messaging Service features.
:::

:::console Messaging Services
- **New Console:** **Communications → Messaging → Services**. **Legacy Console:** **Messaging → Services**.
- **Inside a service:**
  - **Sender Pool:** the numbers, short codes, alphanumeric IDs, RCS and WhatsApp senders, and **Add Senders**.
  - **Content Settings:** for example the **MMS Converter**.
  - **Opt-out** tab (new) or **Opt-out management** (legacy): Advanced Opt-Out keywords and replies. ⚠️ Once Advanced Opt-Out is on, only Support can turn it off.
  - **Delete Messaging Service:** permanent.
- **What to look at:** which use case each existing service serves, how many senders are in its pool, and whether a 10DLC campaign is linked to it.
:::

---

## Chapter 12: Sending and receiving

### 12.1 Send
`POST /2010-04-01/Accounts/{AccountSid}/Messages.json`, form-encoded.

**Required:**
- `To`: E.164, or `whatsapp:+…`
- `From` **or** `MessagingServiceSid` (MG…)
- `Body`, `MediaUrl` or `ContentSid` (HX…, a template, with `ContentVariables`)

```bash title="send.sh"
curl -X POST "https://api.twilio.com/2010-04-01/Accounts/$TWILIO_ACCOUNT_SID/Messages.json" \
  --data-urlencode "To=+15558675310" \
  --data-urlencode "MessagingServiceSid=MGxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" \
  --data-urlencode "Body=Acme: your order shipped. Reply STOP to opt out." \
  --data-urlencode "StatusCallback=https://hooks.example.com/twilio/status" \
  -u "$TWILIO_API_KEY:$TWILIO_API_SECRET"
```

```js title="send.js"
const twilio = require("twilio");
const client = twilio(process.env.TWILIO_API_KEY, process.env.TWILIO_API_SECRET, {
  accountSid: process.env.TWILIO_ACCOUNT_SID,
});

const msg = await client.messages.create({
  to: "+15558675310",
  messagingServiceSid: "MGxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  body: "Acme: your order shipped. Reply STOP to opt out.",
  statusCallback: "https://hooks.example.com/twilio/status",
});
await db.messages.insert({ sid: msg.sid, status: msg.status }); // "accepted": store it!
```

```python title="send.py"
msg = client.messages.create(
    to="+15558675310",
    messaging_service_sid="MGxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    body="Acme: your order shipped. Reply STOP to opt out.",
    status_callback="https://hooks.example.com/twilio/status",
)
print(msg.sid, msg.status)   # SM..., accepted
```

**Common parameters:**
- `Body`: up to 1,600 characters.
- `MediaUrl`: up to 10. JPEG, PNG and GIF up to 5 MB; other types 500 KB. **5 MB total.**
- `StatusCallback`: **no underscores allowed in the hostname.**
- `ValidityPeriod`, `SendAt` / `ScheduleType`.
- `ShortenUrls`, `SmartEncoded`, `SendAsMms`.
- `FallbackFrom`: for RCS.
- `MessageIntent`: tells Twilio whether the traffic is OTP, marketing, notifications, etc. Health Score latency benchmarks depend on it.
- `RiskCheck`: SMS Pumping Protection on or off, per message.
- `ContentRetention` / `AddressRetention`: per-message redaction.
- `ProvideFeedback`: for OTP conversion tracking.
- `MaxPrice` **has done nothing since 2024-06-03.**

**Gotchas:**
- `num_segments` is 0 on Messaging Service sends until a sender is chosen.
- `price` fills in later.
- Don't parse `error_message` text in code, because it can change.
- `DELETE` can't be undone, but bodies may remain in backups for up to 30 days.

### 12.2 Receive (inbound webhook)
**The request:** synchronous POST, form-encoded. Parameters:
- `MessageSid`, `From`, `To`, `Body`, `NumMedia`, `NumSegments`
- `MediaUrl{N}` and `MediaContentType{N}`
- geo fields, when Twilio can look them up
- `OptOutType`, only when Advanced Opt-Out is on
- WhatsApp fields: `ProfileName`, `WaId`, button and referral data

**The response:**
- Reply with TwiML: `<Response><Message>…</Message></Response>`.
- An empty `<Response/>` sends no reply. Plain text is sent back as the reply.
- **Cookies** persist per number pair for 4 hours of inactivity. Useful for simple session state.
- Inbound messages are queued at **500 msg/s per destination**. Size the webhook server for that.

```js title="inbound.js (Express)"
const express = require("express");
const twilio = require("twilio");
const { MessagingResponse } = twilio.twiml;

const app = express();
app.use(express.urlencoded({ extended: false }));

// twilio.webhook() validates X-Twilio-Signature using process.env.TWILIO_AUTH_TOKEN
app.post("/twilio/inbound", twilio.webhook(), (req, res) => {
  const { From, Body, OptOutType } = req.body;
  const twiml = new MessagingResponse();

  if (OptOutType) {
    // Advanced Opt-Out already replied. Sync your own suppression list and stay quiet.
    suppression.update(From, OptOutType);       // STOP | START | HELP
  } else {
    twiml.message(`Thanks! A teammate will reply shortly. Reply STOP to opt out.`);
    tickets.create({ from: From, body: Body });
  }
  res.type("text/xml").send(twiml.toString());
});
```

### 12.3 Status callbacks
- POST, form-encoded. Parameters: `MessageSid`, `MessageStatus`, `ErrorCode`, `RawDlrDoneDate`, plus RCS and WhatsApp extras.
- **Return a 200.**
- Precedence: the per-message `StatusCallback` overrides the service-level URL. The onboarding page also mentions number-level callbacks.
- You can add your own correlation IDs as query parameters on the callback URL.

```js title="status.js: a thin receiver"
app.post("/twilio/status", twilio.webhook(), async (req, res) => {
  const { MessageSid, MessageStatus, ErrorCode } = req.body;
  // Do NOTHING slow here: enqueue, acknowledge, and let a worker apply status-rank logic
  await queue.publish("sms-status", { MessageSid, MessageStatus, ErrorCode, at: Date.now() });
  res.sendStatus(200);
});
```

### 12.4 Webhook hardening
- **Validate `X-Twilio-Signature` with the SDK helpers.** Twilio adds new parameters without notice, so build tolerant parsers and don't hand-roll signature checks.
- **Timeouts and retries** are set with URL fragment overrides, e.g. `#rc=3&rp=5xx,rt`:

  | Setting | Default | Range |
  |---|---|---|
  | `ct`, connect timeout | 5 s | |
  | `rt`, read timeout | 15 s | |
  | `rc`, retry count | 1 | 0–5 |
  | `rp`, what to retry | connect failures only | |

  Exclude the fragment when computing the signature. Deduplicate retries on the `I-Twilio-Idempotency-Token` header.
- **Use a thin receiver:** accept the request, put it on a queue, and return 200 quickly.

```text title="Connection override example"
https://hooks.example.com/twilio/status#ct=3000&rt=5000&rc=3&rp=5xx,ct,rt
```

```python title="validate.py (Flask)"
from flask import Flask, request, abort
from twilio.request_validator import RequestValidator

app = Flask(__name__)
validator = RequestValidator(os.environ["TWILIO_AUTH_TOKEN"])   # Auth Token, not an API key

@app.post("/twilio/status")
def status():
    if not validator.validate(request.url, request.form,
                              request.headers.get("X-Twilio-Signature", "")):
        abort(403)
    enqueue(request.form.to_dict())
    return "", 200
```

:::nugget Signatures use the URL Twilio called
Signature validation uses the **exact URL Twilio requested** plus the Auth Token. Behind a load balancer or proxy, `request.url` can come out as `http://` or an internal host, and every check fails. If validation fails only in production, rebuild the public URL first.
:::

:::quiz
Q: A callback URL is `https://my_app.example.com/cb`. What's wrong?
A: The hostname contains an underscore, and Twilio doesn't allow underscores in callback hostnames. Use `my-app.example.com`.
Q: Inbound messages show in the logs but never reach the app. What do you check?
A: Whether a webhook is configured where it's needed: on the number, on the Messaging Service (the inbound setting may be "defer to sender's webhook" with no webhook on the number), or on the WhatsApp sender. Alternatively an Event Streams subscription. Then check the debugger for 11200 webhook errors.
Q: Why validate signatures with the SDK rather than a hard-coded parameter list?
A: Twilio adds parameters without notice, and the signature covers every parameter sent. A hard-coded list breaks the first time a new field appears.
:::

:::console Inbound webhooks on a number
- **New Console:** **Numbers & senders** → select the number → **Configuration details** → **Messaging** → **Edit configuration details**.
- **Legacy Console:** **Phone Numbers → Manage → Active numbers** → select the number → **Messaging Configuration** → **A message comes in**.
- **What to look at:**
  - **Configure with:** Webhook, TwiML Bin, Function, Studio Flow or Proxy Service, and the URL and HTTP method.
  - **Messaging Services:** if the number is in one, the service's integration settings decide whether this number-level webhook is used.
  - **Message logs:** in Monitor → Logs → Messaging, the message's **Request Inspector** shows the webhook request Twilio sent and the response it got back.
:::

---

## Chapter 13: Consent, opt-out and HELP

### 13.1 Consent tiers (CTIA)

| Tier | Covers | How it's given |
|---|---|---|
| Implied | Transactional messages | The user gave their number during a transaction |
| Express | Informational messages | An active opt-in |
| Express written | Marketing | Signed consent naming the brand, frequency, rates and opt-out |

**Rules that apply at every tier:**
- Consent is **per campaign** and can't be a condition of purchase.
- **Reconfirm consent at least every 18 months.**
- Process the **daily deactivation file** (numbers carriers have disconnected).

### 13.2 Default keyword handling (long code, and toll-free with caveats)
- **Opt-out keywords:** STOP, STOPALL, UNSUBSCRIBE, CANCEL, END, QUIT, REVOKE, OPTOUT.
- **Opt back in:** START, UNSTOP, YES. **Help:** HELP, INFO.
- Matching ignores case, but **only single-word replies count**. "STOP PLEASE" does nothing.
- The block works **even with no webhook configured**. Later sends get **21610**, and you **aren't charged** for them.
- **Scope:** the number, or **the whole Messaging Service** if the number is in one. If a customer sends from several numbers outside a service, they must suppress opted-out recipients on their side too.
- The inbound STOP message is billed as normal inbound. Twilio's automatic reply is free.
- **Unified cross-channel opt-out** (from Mar 16, 2026): STOP on RCS also blocks SMS and MMS from the same sender or service, and the reverse.
- **Opt-out language:** include it in the first message, then **every third message, or at least monthly**. Use a standard keyword ("Reply STOP"). "Text 2 to opt out" gets filtered.

:::nugget Keep your own suppression list
Twilio's blocklist protects the sender, but you can't view or export it. The customer needs their own copy so they can stop sending *before* the 21610, keep data consistent across channels (email in Segment, SMS in Twilio), and survive a restructure, which resets Twilio-managed opt-out lists.
:::

### 13.3 Sender-specific behavior

| Sender | STOP handling |
|---|---|
| Long code | Twilio's blocklist |
| Toll-free | Twilio **and the carrier**. Custom STOP replies aren't shown. **YES does not opt back in**; only START and UNSTOP do. |
| Short code | **Twilio does nothing by default.** The customer must handle STOP and HELP, replying even to non-subscribers, or turn on Advanced Opt-Out. |
| Alphanumeric | Users can't reply. Provide another opt-out route. |

### 13.4 Advanced Opt-Out (AOO)
**What it does:**
- Configured on a Messaging Service and applies to the whole pool, including WhatsApp and RCS. Off by default.
- Three keyword levels:
  - standard keywords
  - **language** sets (about 40)
  - **country overrides**, which **replace** the standard list for that country, so include every keyword you need there
- Twilio doesn't translate keywords. A keyword can't belong to two languages in the same country.
- **Reserved:** stop, start, unstop, help.
- Adds `OptOutType` to the inbound webhook. When it's present, Twilio has already replied, so **don't reply again**. See the inbound handler in Chapter 12.

**Gotchas:**
- **Only Support can turn it off once it's on.**
- You can't view or edit the blocklist.
- Don't put PII in auto-replies.
- On short codes it overrides the keywords in your short code application, so they must match exactly.
- On toll-free it can cause duplicate replies.

A pre-send guard that keeps scheduled and bulk sends from hitting 21610:

```python title="presend_guard.py"
def send_if_subscribed(to, body, service_sid):
    if suppression.is_opted_out(to):         # YOUR list, synced from inbound OptOutType / 21610
        return None
    try:
        return api.messages.create(to=to, body=body, messaging_service_sid=service_sid)
    except TwilioRestException as e:
        if e.code == 21610:                  # Twilio knew before we did: sync and move on
            suppression.add(to, source="twilio_21610")
            return None
        raise
```

:::quiz
Q: Marketing consent was collected as a condition of signing up. Is that compliant? What changes?
A: No. Consent can't be a condition of purchase or sign-up, and marketing needs express written consent. Make the SMS opt-in a separate, unchecked, optional box that discloses the brand, frequency, rates and how to opt out.
Q: A toll-free user texts YES after STOP and still doesn't get messages. Why?
A: On toll-free the carrier also enforces the block, and only START or UNSTOP lift it. YES doesn't work on toll-free.
Q: A customer schedules 50K reminders, and 2K recipients opt out before the send. What happens?
A: Opting out doesn't cancel scheduled messages. Those 2K fail with 21610 at send time. They aren't billed, but they add noise and look bad. Cancel scheduled messages when an opt-out arrives, or check opt-out status before scheduling.
:::

---

## Chapter 14: Data configuration

**Why it matters:** the onboarding guide asks the team to agree "where message data is stored." It's also where a Segment background is a real advantage.

### 14.1 Options compared

| Method | What it is | Strengths | Limits |
|---|---|---|---|
| **Status callbacks** | A webhook per status change | Easiest and real-time. "Highly recommended" | About 2 per message, out of order, and you store them yourself |
| **Event Streams** | Twilio's event bus, with **Webhook, Kinesis or Twilio Segment** sinks | Messaging, inbound, link click, A2P and toll-free registration, and error events. No extra cost | **Per subaccount; no rollup.** At-least-once delivery, retried for up to 4 h, out of order. Read-only (no TwiML). Max 100 sinks and 100 subscriptions |
| **Bulk Export** | Daily gzip JSONL dumps of Messages | Reconciliation and backfill | **Files deleted after 7 days.** Automatic daily export is Editions-only. 366 day-requests per UTC day. US1 only |
| **Messages API list** | Page through message records | Ad hoc lookups | 50 per page by default, 1,000 max |

**Event Streams messaging event types:**
- outbound: `com.twilio.messaging.message.{queued,sent,delivered,undelivered,failed,read}` (schema `Messaging.MessageStatus` v8)
- inbound: `com.twilio.messaging.inbound-message.received`

> 💡 **The Segment connection:** an Event Streams **Twilio Segment sink** streams message status and inbound events straight into a Segment source. From there they reach the warehouse, Engage audiences ("got undelivered 3 times", "opted out") and journeys. It's a strong architecture-doc section for any customer who also uses Segment.

Setting up Event Streams into a webhook or straight into Segment:

```python title="event_streams.py"
# Option A: webhook sink
sink = api.events.v1.sinks.create(
    description="sms-status-webhook",
    sink_type="webhook",
    sink_configuration={"destination": "https://hooks.example.com/twilio/events",
                        "method": "POST", "batch_events": False},
)

# Option B: Segment sink (events arrive in a Segment source)
seg_sink = api.events.v1.sinks.create(
    description="sms-to-segment",
    sink_type="segment",
    sink_configuration={"write_key": os.environ["SEGMENT_WRITE_KEY"]},
)

# Subscribe (per subaccount! there's no rollup). Pin schema_version in production.
api.events.v1.subscriptions.create(
    description="messaging-status",
    sink_sid=seg_sink.sid,
    types=[{"type": f"com.twilio.messaging.message.{s}"}
           for s in ("sent", "delivered", "undelivered", "failed")]
         + [{"type": "com.twilio.messaging.inbound-message.received"}],
)
```

:::nugget Event Streams doesn't roll up
Event Streams subscriptions and Alarms are both **per account**. A subscription on the parent sees nothing from subaccounts. For an ISV with 300 subaccounts, put sink and subscription creation in the same script that provisions a customer (Chapter 10).
:::

### 14.2 Logging best practice (from Twilio's guide)
1. Store the **SID and initial status** from every create response.
2. Use a **thin receiver** for callbacks that writes to a queue or store. Twilio's example is Functions writing to AWS.
3. **Poll any message not final after 12 hours.**
4. **Reconcile at least daily** against Bulk Export. Find messages whose create call returned no SID by matching on timestamp and `To`.

```python title="reconcile.py: poll messages that never reached a final state"
FINAL = {"delivered", "undelivered", "failed", "canceled", "read"}

for row in db.query("SELECT sid FROM messages WHERE status NOT IN %s "
                    "AND created_at < now() - interval '12 hours'", (tuple(FINAL),)):
    m = api.messages(row.sid).fetch()
    db.update_status(row.sid, m.status, m.error_code)   # apply status-rank logic here too
```

### 14.3 Retention and privacy
- Messaging record retention defaults to **400 days**. Setting it **under 90 days silently breaks link-click tracking**.
- **Message Redaction** (Editions) has two independent settings: body redaction, and number redaction (the last 4 digits become XXXX).
  - Unredacted data stays in production for up to 24 hours.
  - Inbound media is deleted after 24 hours.
  - Set primary **and fallback** webhooks, because a redacted inbound message can't be fetched later.
- Per message: `ContentRetention=discard` and `AddressRetention=obfuscate`.

:::quiz
Q: A customer's parent account has an Event Streams subscription, but subaccount events are missing. Why?
A: Event Streams subscriptions don't roll up. Each subaccount needs its own sink and subscription.
Q: Design a pipeline that gives marketing a daily "delivery rate by campaign" dashboard. Which methods, and where does it land?
A: Event Streams with a Segment sink (or callbacks into a queue), landing in the warehouse through Segment. Join on `messagingServiceSid` (one service per campaign) and apply status-rank logic. Reconcile daily against Bulk Export, and poll anything not final after 12 h. Build the dashboard in BI, or turn it into Engage audiences.
Q: Why do you still need daily reconciliation if callbacks are configured?
A: Callbacks can be lost (endpoint down past the retries), can arrive out of order, and never include the initial status. Some creates time out without returning a SID. Reconciliation catches all of these.
:::

:::console Event Streams
- **New Console:** **Data → Event Streams → Create Event Stream**. **Legacy Console:** **Event Streams → Manage → Create new sink**.
- **Subscriptions:** open a sink, go to the **Subscriptions** tab, then **Choose event types**. In the legacy Console it's **Create → New subscription**.
- **What to look at:**
  - **Sink types:** Webhook, Kinesis and Segment.
  - **Event types under Messaging:** message status, inbound messages, and the **A2P** registration collection.
  - **Schema versions:** each event type has its own.
- **Remember:** sinks and subscriptions are per account. ISVs set them up in each subaccount.
:::

---

## Quiz: Part III review

Five questions on Chapters 10–14.

:::exam
MC: In the recommended ISV architecture, what does the parent account do?
- [ ] Sends for small customers that don't need their own subaccount
- [x] Acts as an admin shell and never sends
- [ ] Holds every phone number so they can be shared
- [ ] Hosts one Messaging Service per customer
EXPLAIN: Subaccounts contain compliance damage. The ISV parent is an admin shell; each customer gets its own production subaccount with its own Messaging Services.
REF: 10

MULTI: A customer moves numbers from the parent into new subaccounts. What has to be redone or exported? Select all that apply.
- [x] A2P 10DLC registration
- [x] Toll-free verification
- [x] Twilio-managed opt-out lists (export them first, because they reset)
- [ ] Buying new phone numbers
- [ ] Asking Support to re-enable Geo Permissions
EXPLAIN: Numbers transfer, but A2P registration, toll-free verification and Trust Hub enrollment must be resubmitted, and managed opt-out lists reset. Geo Permissions are inherited by default, and no new numbers are needed.
REF: 10

FILL: To schedule a message, you must send it with a ___ (the parameter name). Otherwise it goes out immediately.
ANSWER: MessagingServiceSid | messaging_service_sid | messaging service sid | messaging service
EXPLAIN: Scheduling is a Messaging Service feature. Without `MessagingServiceSid`, Twilio ignores `ScheduleType` and `SendAt` and sends right away, with no error.
REF: 11

MC: A user on a toll-free number texts STOP, then later texts YES. What happens?
- [ ] They're opted back in
- [x] They stay blocked; only START or UNSTOP opt back in on toll-free
- [ ] Twilio asks them to confirm with a second YES
- [ ] The carrier opts them back in, but Twilio doesn't
EXPLAIN: On toll-free the carrier also enforces the block, and YES doesn't lift it. Only START and UNSTOP do.
REF: 13

MULTI: Which statements about Event Streams are true? Select all that apply.
- [x] Subscriptions don't roll up from subaccounts; each one needs its own
- [x] It can deliver events straight into Segment through a Segment sink
- [x] Delivery is at-least-once, and events can arrive out of order
- [ ] You can reply to inbound messages with TwiML from an Event Streams sink
- [ ] It's billed per event delivered
EXPLAIN: Event Streams is per account, read-only (no TwiML; use webhooks for that), at-least-once and unordered, and has no extra cost. The Segment sink is the bridge into the warehouse and Engage.
REF: 14
:::

---

# Part IV: Operate

## Chapter 15: Throughput and queueing

### 15.1 Core rules
- **MPS = message segments per second.** Unicode content lowers effective throughput.
- **Account Based Throughput (ABT):**
  - Limits are set at the **parent account** level, per sender type and channel, based on **historical peak** sending.
  - Subaccounts and extra numbers add nothing.
  - Example: an account limit of 100 MPS with three 75-MPS campaigns still sends 100 MPS combined.
- **There's a queue per channel and sender type** (SMS short code, SMS toll-free, MMS short code, …).
  - Each queue holds **10 hours** of segments at its MPS: **max queue = MPS × 36,000**.
  - Messages that overflow fail with **30001** when sent through a Messaging Service, or get **HTTP 429 / 20429** without one.
- Throughput is **not guaranteed** unless the customer buys Traffic Shaping or Market Throughput.
  - **Market Throughput** sets limits per destination carrier, so congestion on one carrier doesn't block the others.
  - **Multi-Tenancy** (beta) splits the parent's MPS across subaccounts. It doesn't apply to 10DLC.

### 15.2 Default rates

| From | MPS | Max queue (segments) |
|---|---|---|
| US local to other +1 countries | 1 | 36,000 |
| US/CA toll-free | 3 | 108,000 |
| International number or alphanumeric ID | 10 | 360,000 |
| 10DLC campaign | By Trust Score (Chapter 6) | MPS × 36,000 |
| Short code (US, CA, UK) | 100 | 3,600,000 |
| RCS | 100 msg/s | – |
| WhatsApp | 80 msg/s | – |

**MMS limits:**
- Toll-free: 3 per second per number, and **25 per second per parent account**.
- Short code: 30, 40 or 50 per second depending on the doc. ⚠️
- Long code: 1 per number, with an account cap of 25 or 50. ⚠️

**Throughput calculator.** Model a send before the customer runs it:

:::widget throughput-calculator
:::

```python title="send_math.py"
def plan_send(messages, segments_per_msg, mps):
    total_segments = messages * segments_per_msg
    seconds = total_segments / mps
    queue_cap = mps * 36_000                     # 10 hours of segments
    return {
        "total_segments": total_segments,
        "duration_hours": round(seconds / 3600, 2),
        "fits_in_queue": total_segments <= queue_cap,
        "overflow_segments_30001": max(0, total_segments - queue_cap),
    }

plan_send(1_000_000, 1, 120)  # 2.31 h, fits
plan_send(1_000_000, 3, 12)   # 69 h: 2.57M segments overflow → 30001
```

:::nugget Throughput is counted in segments, not messages
"120 MPS" means 120 *segments* a second. A campaign that switches to UCS-2 or runs to 3 segments cuts real message throughput by 3×, and fills the 10-hour queue 3× faster. Always calculate throughput in segments.
:::

### 15.3 Scaling decisions
- **US/CA:** to scale, upgrade the sender type (10DLC → toll-free → short code). **Don't add numbers.**
- **International:** add numbers, since each runs at a fixed 10 MPS.
- **Bursts:** pace the sends, schedule them, or set `ValidityPeriod` so stale messages are dropped rather than delivered late.
- **Latency benchmarks** (Health Score): OTP **< 10 s**, notifications and care **< 10 min**, marketing **< 2 h**. Traffic with no declared intent is held to the 10 s benchmark.

:::quiz
Q: 1M one-segment promos on a 10DLC campaign with Trust Score 60. How long does the send take, and does anything fail?
A: 120 MPS, so 1M ÷ 120 ≈ 2.3 h. The queue holds 120 × 36,000 = 4.32M segments, so it fits. But a Trust Score of 50–74 means a 40K/day T-Mobile cap, so most T-Mobile recipients fail with 30023.
Q: Same send with an emoji in it?
A: Under 70 code units, so still 1 UCS-2 segment and nothing changes. If the emoji pushes the message over 70 units, it becomes 2–3 segments: about 4.6–7 h, still inside the queue. The T-Mobile cap counts segments too, so it runs out even faster.
Q: An OTP is stuck behind a marketing blast on the same toll-free number. What's the architectural fix?
A: Separate the traffic: OTP on Verify, or on its own Messaging Service and sender, so it doesn't share a queue with marketing. Tag it with `MessageIntent`, set a short `ValidityPeriod` on OTP, and pace or schedule the marketing blast.
:::

---

## Chapter 16: Monitoring

### 16.1 Messaging Insights
Found under Monitor, then Insights, then Messaging. There are 10 global filters: time, channel, carrier, country, delivery status, Messaging Service, error code, subaccount, number, and scheduling.

| Dashboard | Use it for |
|---|---|
| **Overview** | Baseline. "Status OK" = Delivered + **Delivery Unknown** + Sent, so it overstates confirmed delivery |
| **Delivery & Errors** | Spikes: select only Failed, narrow to the spike window, look at Status Code for the top errors, follow the doc links, then open the message list |
| **Responses** | Inbound split into Other, Opt-Out, Help and Opt-in. This is the closest thing to an opt-out report: match spikes to whatever content was sent that day |
| **OTP Conversion** | Needs the Feedback API (`ProvideFeedback=true`, then post feedback). OTP messages only |
| **Scheduled** | Upcoming volume and remaining schedulable capacity |
| **Link Shortening** | Click-through rate and lifecycle. Needs Link Shortening |

Insights also includes the **AI Assistant** (ask questions in plain language) and **SMS Pumping Protection Insights** (Chapter 19).

```python title="otp_feedback.py: feeds the OTP Conversion dashboard"
msg = api.messages.create(to=phone, messaging_service_sid=OTP_SERVICE,
                          body=f"Your Acme code is {code}", provide_feedback=True)
# ...later, when the user enters the correct code:
api.messages(msg.sid).feedback.create(outcome="confirmed")
```

### 16.2 Deliverability Score (Health Score)
**How it's scored:**
- Out of 100, from 5 subscores, benchmarked against all Twilio traffic.
- Calculated daily over a 7-day window. Recommendations refresh weekly.
- There's a weekly email digest.

| Subscore | Driven by |
|---|---|
| **Sent Rate** | Invalid numbers (21211, 21614), unreachable (30003/5/6/8), content and media errors, plus any error not listed below |
| **Compliance** | 30007, 30032, 30034, 30002, rate caps (30022/23/27), 21610, 63016. **Opt-out rate under 1% is healthy; over 3% risks carrier filtering** |
| **Fraud** | 30453, 30038, 21408 and others. 30450 is excluded |
| **Latency** | 20429, 21611, 30001, 30017, 30036, measured against the benchmarks in Chapter 15 |
| **Engagement** | Link and certificate errors, read rate, click-through rate, OTP conversion. Only filled in if the customer uses those features |

:::nugget "Status OK" isn't "delivered"
The Insights overview counts Delivered + **Delivery Unknown** + Sent as "Status OK". A dashboard can look green while a carrier filters silently. For real health, look at confirmed `delivered`, the 30007 rate by carrier, and the Responses opt-out trend.
:::

### 16.3 Alarms vs Intelligent Alerts

| | **Alarms** | **Intelligent Alerts** |
|---|---|---|
| Threshold | Fixed: you set a count per 5 min, 15 min, 1 h, 12 h or 24 h (UTC buckets, **not rolling**) | Adaptive, ML-based, per subaccount **and per carrier (MNC)**, 5-minute windows |
| Errors covered | Any error or warning, or one specific code | Only 30001, 30005, 30006, 30007, 30008 |
| Notified by | Email and/or webhook (~15 s; payload has `IdempotencyToken`; values arrive as strings) | Email only. 1-hour quiet period. Impact score 0–1 (Urgent > 0.8) |
| Limits | **US1 only. No subaccount rollup**, so set them up in each subaccount | Outbound SMS only. CSV export covers the current page only |

**Use both.** A sensible starting set of alarms in each subaccount: **30007, 30034, 30032, 30001, 30023, 21610, 30450**.

```js title="alarm-webhook.js: route alarms to Slack, deduplicated"
const seen = new Set(); // use Redis or a DB table in production

app.post("/twilio/alarm", express.urlencoded({ extended: false }), async (req, res) => {
  const { IdempotencyToken, ErrorCode, CurrentValue, TriggerValue, TimePeriod, AccountSid } = req.body;
  if (seen.has(IdempotencyToken)) return res.sendStatus(200);
  seen.add(IdempotencyToken);

  // Every value arrives as a string: "12.000000"
  const current = parseFloat(CurrentValue), threshold = parseFloat(TriggerValue);
  await slack.post(`:rotating_light: ${ErrorCode} on ${AccountSid}: ` +
                   `${current} ≥ ${threshold} in ${TimePeriod}`);
  res.sendStatus(200);
});
```

**Monitor Alerts API:** `GET https://monitor.twilio.com/v1/Alerts`.
- It **only goes back 30 days**, so export or stream anything you need to keep.
- Request and response details come back only when you fetch a single alert.

```python title="export_alerts.py"
from datetime import datetime, timedelta, timezone
since = datetime.now(timezone.utc) - timedelta(days=1)
for a in api.monitor.v1.alerts.list(log_level="error", start_date=since, limit=1000):
    archive.write({"sid": a.sid, "code": a.error_code, "at": a.date_generated.isoformat(),
                   "resource": a.resource_sid, "text": a.alert_text})
```

:::quiz
Q: Why can "Status OK" look healthy while users complain?
A: It includes Delivery Unknown and Sent, not just confirmed delivered, and carriers can report filtered messages as delivered. Silent filtering and missing receipts both hide inside "OK".
Q: A parent account has alarms but missed a 30007 spike. Why?
A: Alarms don't roll up from subaccounts. The spike happened in a subaccount with no alarm of its own. Alarms are also fixed UTC buckets, so a threshold set too high can miss a spike that's spread out.
Q: Which Health Score subscore does a 4% opt-out rate hurt, and what does it risk?
A: Compliance. Under 1% is healthy, and over 3% risks carrier filtering (30007). Check the content and frequency on the days opt-outs spiked.
:::

:::console Monitoring
- **Alarms:**
  - **New Console:** **Monitor → Alerts → Alarms**. The **Manage alarms** tab lists existing alarms, and **Create alarm** makes a new one.
  - **Legacy Console:** **Monitor → Alarms → Alarm history**.
  - There's also a Monitor v2 Alarms API (up to 100 alarms per account).
- **Messaging Insights:** **Monitor → Insights → Messaging**, with the Overview, Delivery & Errors, and Responses tabs. The Overview links to the **Deliverability Score**, **Intelligent Alerts** and the **AI Assistant**.
- **Debugger errors:** **Monitor → Logs → Errors**.
- **What to look at:** whether alarms exist in *each* subaccount (they don't roll up), and the top error codes in Delivery & Errors over the last 7 days.
:::

---

## Chapter 17: Error codes and troubleshooting

### 17.1 Codes to know by heart

| Code | Meaning | First move | Billed? |
|---|---|---|---|
| **30001** | Queue overflow (10 h) | Pace sends, upgrade the sender, set Validity Period | – |
| **30003** | Handset unreachable (off, roaming, plan blocks short codes) | Retry once; Lookup. If it repeats on long code or toll-free, suspect filtering | |
| **30005** | Unknown or dead number | Check E.164 format; remove from the list | |
| **30006** | Landline, or a carrier the sender can't reach | Lookup the line type; don't retry; add long codes for Short Code Reroute | |
| **30007** | **Filtered** by Twilio or a carrier | Content, consent, links, registration (Chapter 18). Send Support 3+ SIDs if it looks like a false positive | **Yes** |
| **30008** | Unknown carrier error | Try other numbers on the same carrier, simple GSM-7 text, switch from an alphanumeric ID to a number | |
| **30023** | T-Mobile daily cap (per EIN) | Check other providers on the same EIN; improve Trust Score; Special Business Review | |
| **30032** | Unverified toll-free | Finish toll-free verification | **Yes** |
| **30034** | Unregistered 10DLC | Register; put the number in the campaign's Messaging Service; check for Sole Proprietor with extra numbers | |
| **30035** | 10DLC number registration pending | Wait up to 24 h | |
| **30450** | Blocked by SMS Pumping Protection | Check for fraud; use the Global Safe List for false positives | |
| **21408** | Geo Permissions block | Enable the country, if it's legitimate | |
| **21610** | Recipient opted out | Suppress the number; they can text START or UNSTOP | **No** |
| **21611 / 20429** | Queue full on a single `From` / rate limit | Use a Messaging Service; pace sends | |
| **21612** | Can't route from this `From` to this `To` (e.g. non-+1 number to the US, MMS where it isn't supported) | Change the sender; turn on the MMS Converter | |
| **60410** | Verify Fraud Guard block | Check Fraud Guard; Safe List | |

Clean lists before sending. Lookup's line type tells you whether a number is mobile, landline or VoIP before it becomes a 30006:

```python title="lookup.py"
n = api.lookups.v2.phone_numbers("+15108675310").fetch(fields="line_type_intelligence")
lt = n.line_type_intelligence            # {'type': 'mobile', 'carrier_name': ..., ...}
if lt and lt.get("type") in ("landline", "fixedVoip"):
    suppression.add(n.phone_number, source="lookup_landline")
```

### 17.2 Troubleshooting workflow
1. **Scope it.** In Insights, narrow by carrier, country, number, service and time. Is it one carrier, one number, one campaign, or everything?
2. **Find the top error codes** in Delivery & Errors, then Status Code.
3. **Classify them:**
   - 2XXXX: an application or config problem (fix on the customer's side)
   - 3XXXX: a carrier or compliance problem
   - 6XXXX: a channel such as WhatsApp
4. **Check what changed:** new content, new numbers, a new campaign, a volume spike, a port.
5. **Check status.twilio.com** for carrier incidents.
6. **Escalate** with **3+ recent Message SIDs** (24–48 hours old at most) to Support.

**"Delivered but not received":**
1. Check the device: power, signal, roaming, whether non-Twilio SMS arrives.
2. Test other devices on the same carrier.
3. Have the user text **INFO, then HELP, then START** to reset the handset state.
4. Consider hidden filtering (Chapter 1).

**Duplicates:**
- If the app's logs show multiple POSTs seconds apart, the app sent them.
- If there's one log entry, the carrier duplicated it.
- Duplicates from Twilio itself are "extremely rare."

:::nugget The first question in troubleshooting: "what changed?"
Filtering spikes almost always follow a change: new content, a new link domain, new numbers, a volume spike, a port. Get the customer's change log for the 48 hours before the spike before going deeper.
:::

:::quiz
Q: 30034 spikes right after a customer adds numbers. What's the likely cause?
A: The new numbers aren't registered. Either they were added to a pool that isn't linked to an approved campaign, they're still registering (30035, up to 24 h), or it's a Sole Proprietor campaign, which allows only one number.
Q: 30007 jumps on one carrier only, starting Tuesday. What do you look at first?
A: What changed on Tuesday: content, links, a new number, volume. Look at the messages filtered on that carrier, check that the content matches the registered use case, look for public URL shorteners, and check the opt-out trend. If it still looks like a false positive, send Support 3+ SIDs.
Q: Why is 30007 costly to the customer, while 21610 isn't?
A: 30007 messages were handed to the carrier and filtered there, so they're billed. 21610 messages are blocked by Twilio before sending, so they aren't.
:::

---

## Chapter 18: Deliverability and carrier filtering

**Why it matters:** this is the core of the Deliverability Consultant role, and it's very close to email deliverability thinking.

### 18.1 How carriers filter
- US/CA carriers run ML that scores messages on:
  - **volume per number over time**
  - **similarity** to other traffic
  - resemblance to known spam
  - **opt-out and complaint rates**, which weigh heavily
- **Twilio also filters** for Messaging Policy and AUP violations.
- A sudden wave of 30007 means a filter has learned a pattern in the traffic.

### 18.2 The deliverability checklist
1. **Register every sender** (10DLC, toll-free verification, short code).
2. **Get clean, provable consent.** Reconfirm every 18 months.
3. **Name the brand** in the first message.
4. **Include opt-out language** in the first message, then every 3rd message or monthly.
5. **Use branded link domains.** No public shorteners like bit.ly or TinyURL, and no obscured URLs.
6. **Don't snowshoe.** Use only as many numbers as the business genuinely needs (one per store is fine).
7. **Clean content:**
   - no unnecessary emoji, ALL CAPS or odd characters
   - proper spelling
   - avoid SHAFT and other forbidden categories
8. **Match the registration.** Content has to match the registered campaign use case. Sending marketing on a "notifications" campaign gets filtered.
9. **Watch the signals:**
   - opt-out rate (< 1% healthy, > 3% is a risk)
   - 21610 volume
   - 30007 by carrier
   - the Health Score Compliance subscore
10. **Process deactivation files** and keep lists clean (30005/30006).

```text title="Good vs filtered: the same message two ways"
✅  Acme Shoes: Your order #4821 has shipped! Track it: https://go.acmeshoes.com/t/8Kd2
    Reply STOP to opt out.

❌  🔥🔥 UR ORDER SHIPPED!!! click now >> https://bit.ly/3xYz 🔥🔥
    (no brand · public shortener · emoji + caps · no opt-out)
```

:::nugget Carrier filtering works like email filtering
Carrier ML works like mailbox-provider filtering: reputation (registration, Trust Score), complaints (STOP rate), content fingerprints, and link reputation. Most email deliverability instincts carry over directly. The table below maps them.
:::

### 18.3 Mapping email to SMS

| Email concept | SMS equivalent |
|---|---|
| SPF/DKIM/DMARC authentication | Sender registration (10DLC, toll-free verification, short code approval), Trust Hub |
| IP/domain reputation | Brand Trust Score, sender history, opt-out and complaint rates |
| Spam complaints | STOP rate, carrier complaints |
| Mailbox-provider filtering | Carrier ML filtering, 30007 |
| Dedicated IP warmup | ABT (throughput from historical peak), gradual volume ramps |
| List hygiene / bounces | 30005/30006, deactivation files, Lookup |
| Link reputation | Branded short domains; public shorteners banned |
| Seed testing | Test devices on each carrier |

:::quiz
Q: A customer's 30007 rate goes from 0.5% to 12% after a new promo. Walk through your diagnosis.
A: (1) Scope it in Insights: one carrier or all, one service or all. (2) Compare the new promo with older content: links (public shortener? new domain?), emoji and caps, whether the brand is named, opt-out language. (3) Check it fits the registered campaign use case. (4) Check the opt-out spike in Responses. (5) Check the audience source (new list, old consent). Fix the content and targeting, then send Support 3+ SIDs if it still looks like a false positive.
Q: Why does sending marketing on a "notifications" campaign hurt delivery, apart from the rules?
A: Carriers compare traffic against the registered use case. Content that doesn't match looks like abuse, gets filtered (30007), and can get the campaign suspended. It also raises opt-outs, because recipients didn't agree to marketing.
Q: Explain carrier filtering to an email marketer in two sentences.
A: Carriers filter SMS the way Gmail filters email: by sender reputation (registration and Trust Score in place of SPF/DKIM and IP reputation), complaints (STOP rate), and content and link fingerprints. Register properly, send only to people who opted in, use your own link domain, and keep STOP rates under 1%.
:::

---

## Chapter 19: Fraud: SMS pumping

### 19.1 What it is
- Fraudsters find a form that sends an SMS (OTP sign-up, "text me the app link"). They use it to trigger messages to **number ranges on a small carrier** that shares the revenue with them.
- **Signs:**
  - a spike to **sequential or adjacent numbers**
  - unusual countries
  - OTPs that never get completed

### 19.2 Defenses, in layers
1. **Geo Permissions:** turn off countries you don't serve (Chapter 5).
2. **SMS Pumping Protection** (Messaging, then Settings):
   - ML compared against your baseline and known schemes. It may block countries you've never sent to.
   - Blocked messages get error **30450**.
   - **Free in the US/CA**; priced per country elsewhere.
   - Use `RiskCheck=disable` on marketing messages that share a number with OTP.
   - Use the **Global Safe List** for false positives.
3. **Verify with Fraud Guard**, for OTP:

   | Level | False positives | Best for |
   |---|---|---|
   | Basic | Minimal | Mostly domestic North America |
   | Standard (default) | < 1% | Global sign-ups |
   | Max | < 2% | High-fraud markets |

   Blocks get error **60410**. Fraud Guard covers SMS only.
4. **App-side controls:**
   - CAPTCHA or bot detection
   - rate limits per user, IP, device and number prefix
   - Lookup Line Type to send only to mobile numbers
   - never let users send arbitrary content to arbitrary numbers
5. **Monitoring:** SMS Pumping Protection Insights (blocked attempts, estimated savings, origin map) and the Health Score Fraud subscore. Report abuse to fraud@twilio.com.

No provider-side protection is 100% effective, so customers need their own controls too.

```python title="risk_check.py"
# OTP: keep pumping protection on (the default)
api.messages.create(to=phone, messaging_service_sid=SVC, body=f"Code: {code}")

# Marketing to a known, consented list on the same service: skip the risk check
api.messages.create(to=phone, messaging_service_sid=SVC, body=promo, risk_check="disable")
```

:::nugget The pumping signature
Sequential numbers (+44 7700 900001, …002, …003) on one small carrier, in a country you rarely send to, from a form that sends an SMS with no CAPTCHA, with almost no completed OTPs. Spot that pattern and you've found pumping. Stop it with Geo Permissions first, then rate limits.
:::

:::quiz
Q: A sign-up form suddenly sends 40K OTPs to +44 7xxx numbers in sequence. What's happening, and what are your immediate steps?
A: SMS pumping. Immediately: turn off the UK in Geo Permissions if the customer doesn't serve it (otherwise turn on SMS Pumping Protection or Verify Fraud Guard), add rate limits and a CAPTCHA to the form, block the number prefix, and review the losses in SMS Pumping Protection Insights. Longer term: move OTP to Verify with Fraud Guard.
Q: Why should OTP traffic usually move to Verify?
A: Verify includes Fraud Guard against pumping, needs no A2P registration or sender management, falls back across channels (SMS, WhatsApp, voice, email), and handles code generation and checking. That's less to build and less fraud exposure.
:::

---

## Quiz: Part IV review

Five questions on Chapters 15–19.

:::exam
FILL: Twilio's outbound queue holds ___ hours of segments at the sender's MPS. Messages still waiting after that fail.
ANSWER: 10 | ten
EXPLAIN: Maximum queue = MPS × 36,000 seconds (10 hours). Overflow fails with 30001 through a Messaging Service, or 429/20429 without one.
REF: 15

MC: What does error 30007 mean?
- [ ] The recipient opted out
- [ ] The handset was unreachable
- [x] The message was filtered by Twilio or the carrier
- [ ] The queue overflowed
EXPLAIN: 30007 is filtering. Look at content, consent, links and whether the traffic matches its registration. It's still billed. Opt-out is 21610, unreachable is 30003, queue overflow is 30001.
REF: 17

MULTI: Which of these messages are still billed? Select all that apply.
- [x] A message that failed with 30007 (filtered)
- [x] A message from an unverified toll-free number (30032)
- [ ] A send to an opted-out recipient (21610)
- [x] A message that was delivered
EXPLAIN: Filtered (30007) and unverified toll-free (30032) messages were handed off and are billed. 21610 sends are blocked by Twilio before sending, so they aren't.
REF: 17

MC: You want an alert pushed to a webhook (say, into Slack) whenever error 30034 passes a threshold. What do you use?
- [x] Alarms
- [ ] Intelligent Alerts
- [ ] The Deliverability Score email digest
- [ ] Messaging Insights' Responses dashboard
EXPLAIN: Alarms support any error code and notify by email and/or webhook. Intelligent Alerts are email-only and cover just 30001, 30005, 30006, 30007 and 30008. Remember that Alarms are per subaccount.
REF: 16

MC: What opt-out rate does Twilio's Health Score treat as healthy?
- [x] Under 1%
- [ ] Under 3%
- [ ] Under 5%
- [ ] Under 10%
EXPLAIN: Under 1% is healthy. Above 3% risks carrier filtering. Opt-out spikes show up in Insights → Responses.
REF: 18
:::

---

# Part V: Capstone

## Chapter 20: Capstone: a messaging program in 30 minutes

**What you'll do:** use the Twilio CLI to stand up the core of a messaging program: a Messaging Service, a send, live status callbacks, segments, a reply and an opt-out. Each step takes a few minutes and ends with a checkpoint. It all runs from the terminal, plus your phone and one browser tab.

**You need:**
- a Twilio account (a trial is fine)
- your mobile phone, verified in the account
- about 30 minutes

> ⚠️ **On a trial**, you can only text verified numbers, messages carry a trial prefix, and Twilio may restrict message content. **On an upgraded account**, US sends from an unregistered number fail with **30034** (10DLC) or **30032** (toll-free). If you see one of those, you've just met Chapters 6–7 in practice. Use a registered or verified sender if you have one.

### Step 1: Install and log in (3 min)
```bash title="Install the CLI and connect it to your account"
brew tap twilio/brew && brew install twilio jq     # jq makes JSON output easy to read
twilio login                                       # paste your Account SID and Auth Token, then name the profile
twilio profiles:list                               # the active profile is marked with a star
```
On Windows or Linux, see the CLI's quickstart page for install options.

:::checklist Checkpoint: CLI ready
- [ ] `twilio profiles:list` shows your account as the active profile
- [ ] `jq --version` works
:::

### Step 2: Find your sender (3 min)
```bash title="List your numbers and save one"
twilio phone-numbers:list
export FROM_NUMBER_SID=PNxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   # the SID of the number you'll use
export MY_PHONE=+15551234567                                # your verified mobile, in E.164 format
```
No number yet? Find and buy one:

```bash title="Buy a number (upgraded accounts)"
twilio api:core:available-phone-numbers:local:list --country-code US --sms-enabled --limit 3
twilio api:core:incoming-phone-numbers:create --phone-number "+1XXXXXXXXXX"
```

:::checklist Checkpoint: sender
- [ ] `FROM_NUMBER_SID` and `MY_PHONE` are exported
- [ ] You know whether this number is registered or verified, and which error to expect if it isn't
:::

### Step 3: Create a Messaging Service (4 min)
Open **https://webhook.site** in a browser tab. It gives you a unique URL that shows every request sent to it. That's your status-callback endpoint for this lab.

```bash title="Create the service and add your number to its sender pool"
export CALLBACK_URL=https://webhook.site/your-unique-id       # paste yours

export SERVICE_SID=$(twilio api:messaging:v1:services:create \
  --friendly-name "Capstone Alerts" \
  --status-callback "$CALLBACK_URL" \
  -o json | jq -r '.[0].sid')
echo "$SERVICE_SID"                                          # MG…

twilio api:messaging:v1:services:phone-numbers:create \
  --service-sid "$SERVICE_SID" --phone-number-sid "$FROM_NUMBER_SID"
```
In Console → Messaging → Services → Capstone Alerts, look at the **Sender Pool** and **Integration** tabs. Also turn on **Smart Encoding** (Content Settings); you'll test it in Step 5.

:::checklist Checkpoint: Messaging Service
- [ ] `SERVICE_SID` starts with `MG`
- [ ] The number appears in the service's sender pool
- [ ] Smart Encoding is on
:::

### Step 4: Send and watch the status lifecycle (5 min)
```bash title="Send through the service"
twilio api:core:messages:create \
  --messaging-service-sid "$SERVICE_SID" --to "$MY_PHONE" \
  --body "Capstone: your first message. Reply STOP to opt out." \
  -o json | jq '.[0] | {sid, status}'
```
1. The CLI shows **`accepted`**: the service still has to pick a sender. No callback is ever sent for this first status (Chapter 3).
2. Switch to webhook.site. You'll see POSTs for **`queued`**, then **`sent`**, then **`delivered`**. Click one to see `MessageStatus`, `MessageSid` and `ErrorCode`.
3. Fetch the message as stored by Twilio:

```bash title="Fetch the final record"
export SID=SMxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx      # from the send output
twilio api:core:messages:fetch --sid "$SID" -o json | jq '.[0] | {status, numSegments, errorCode, price}'
```

:::checklist Checkpoint: status lifecycle
- [ ] The CLI returned `accepted`, and webhook.site received `queued`, `sent` and `delivered` (or an error code)
- [ ] You fetched the message and saw its final status and segment count
- [ ] If it failed, you looked up the error code in Chapter 17
:::

### Step 5: Segments and encoding (4 min)
Send three versions and compare what they cost:

```bash title="Same message, three encodings"
LONG="Capstone: market update. Indexes opened higher this morning and volume is above average. Check the app for details. Reply STOP to opt out."
twilio api:core:messages:create --messaging-service-sid "$SERVICE_SID" --to "$MY_PHONE" --body "$LONG"
twilio api:core:messages:create --messaging-service-sid "$SERVICE_SID" --to "$MY_PHONE" --body "$LONG 📈"
twilio api:core:messages:create --messaging-service-sid "$SERVICE_SID" --to "$MY_PHONE" --body "Capstone: “smart quotes” — test. Reply STOP to opt out."

twilio api:core:messages:list --to "$MY_PHONE" --limit 3 -o json | jq '.[] | {body: .body[0:40], numSegments}'
```
Before you run it, predict each segment count with the calculator in Chapter 2.
- The emoji pushes the message into UCS-2, at 67 characters per segment.
- The smart quotes and dash stay GSM-7 because Smart Encoding is on.

:::checklist Checkpoint: segments
- [ ] The plain message and the emoji version have different segment counts
- [ ] The smart-quote message stayed at 1 segment with Smart Encoding on
:::

### Step 6: A reply (3 min)
Reply **"What time do markets open?"** from your phone. Then list messages *to* your Twilio number to see the inbound message:

```bash title="See the inbound message"
twilio api:core:messages:list --from "$MY_PHONE" --limit 1 -o json | jq '.[0] | {direction, from, to, body, status}'
```
- `direction` is `inbound`, and `status` is `received`.
- No reply was sent, because no inbound webhook is configured. In a real program that's where TwiML or your app comes in (Chapter 12).

:::checklist Checkpoint: inbound
- [ ] Your reply shows up as an `inbound` message with status `received`
:::

### Step 7: Opt-out (4 min)
1. Text **STOP** to your Twilio number. Twilio replies with its standard confirmation; you didn't configure anything.
2. Try to send again:

```bash title="Send to an opted-out number"
twilio api:core:messages:create --messaging-service-sid "$SERVICE_SID" --to "$MY_PHONE" --body "Capstone: are you still there?"
```
3. You get error **21610** (recipient unsubscribed, not billed). It shows either straight away in the CLI, or as a `failed` callback with `ErrorCode=21610` in webhook.site, because Messaging Service sends can fail after being accepted.
4. Text **START** (or UNSTOP), then send again; it works. On a toll-free number, **YES doesn't** opt you back in.
5. The opt-out applies to the **whole Messaging Service**, not just this number (Chapter 13).

:::checklist Checkpoint: opt-out
- [ ] STOP caused error 21610 on the next send (in the CLI or in webhook.site)
- [ ] START re-subscribed you, and the next send worked
:::

### Step 8: Debug and clean up (4 min)
```bash title="Check the debugger, then remove what you created"
twilio debugger:logs:list --limit 5                    # recent errors and warnings for this account
twilio api:messaging:v1:services:remove --sid "$SERVICE_SID"
```
- Deleting the service releases nothing else. Your number stays in the account.
- If you bought one for this lab, release it with `twilio api:core:incoming-phone-numbers:remove --sid "$FROM_NUMBER_SID"`.

:::checklist Checkpoint: wrap-up
- [ ] You looked at the debugger output for any errors from the lab
- [ ] The Capstone Alerts service is deleted, and any lab-only number released
:::

### Bonus: OTP with Verify (5 min)
```bash title="Send and check a one-time code"
export VERIFY_SID=$(twilio api:verify:v2:services:create --friendly-name "Capstone OTP" -o json | jq -r '.[0].sid')
twilio api:verify:v2:services:verifications:create --service-sid "$VERIFY_SID" --to "$MY_PHONE" --channel sms
twilio api:verify:v2:services:verification-check:create --service-sid "$VERIFY_SID" --to "$MY_PHONE" --code 123456   # your code
```
Verify needs no sender or registration of your own, which is why it's the recommended route for OTP (Chapter 1).

### What you just practiced

| Step | What it showed | Chapter |
|---|---|---|
| 3 | A Messaging Service as the unit you configure | 11 |
| 4 | `accepted` → `queued` → `sent` → `delivered`; no callback for the first status | 3, 12 |
| 5 | Segments, UCS-2 and Smart Encoding | 2 |
| 6 | Inbound messages and where webhooks fit | 12 |
| 7 | STOP, 21610, START, and opt-out scope | 13 |
| 8 | The debugger and error codes | 17 |

:::nugget The CLI maps directly onto the API
Every `twilio api:…` command is a direct mapping of a REST endpoint: `api:core:messages:create` is `POST /Messages`, with each flag a parameter in kebab-case. When a customer's code misbehaves, reproducing the same call in the CLI quickly shows whether the problem is in their code or in their Twilio configuration.
:::

---

## Final exam

Twelve questions across the whole book. Aim for 10 or more correct before you lead a customer session.

:::exam
MC: A customer wants to send one-time passcodes. What do you recommend first?
- [ ] A dedicated 10DLC campaign for OTP
- [ ] A short code, for the throughput
- [x] Twilio Verify
- [ ] An alphanumeric sender ID
EXPLAIN: Verify needs no A2P registration or sender management, falls back across channels, and includes Fraud Guard against SMS pumping.
REF: 1

FILL: A single UCS-2 SMS (no splitting) holds up to ___ characters.
ANSWER: 70 | seventy
EXPLAIN: UCS-2 uses 16 bits per character, so 140 bytes fits 70. Split segments hold 67 (66 on US/CA toll-free).
REF: 2

MC: A Standard brand gets a Trust Score of 62. What total SMS throughput does its 10DLC campaign get across the major US carriers?
- [ ] 12 MPS
- [ ] 75 MPS
- [x] 120 MPS
- [ ] 225 MPS
EXPLAIN: 50–74 gives 120 MPS total (40 each on AT&T, T-Mobile and Verizon) and a 40,000/day T-Mobile cap. 75–100 gives 225.
REF: 6

MC: Which statement about 10DLC Trust Scores is true?
- [ ] They rise automatically after 90 days of clean sending
- [x] They come from the brand data submitted, and don't improve on their own
- [ ] They're set per phone number
- [ ] Adding more numbers to the campaign raises them
EXPLAIN: Trust Scores are static. The lever is accurate data that matches the IRS record before submitting; afterwards the only route is an appeal with the EIN letter.
REF: 6

MULTI: Which belong in a 10DLC call to action (message flow)? Select all that apply.
- [x] Message frequency
- [x] "Msg & data rates may apply"
- [x] How to get help and how to opt out
- [ ] A pre-checked consent box, to raise sign-ups
- [x] Links to the terms and the privacy policy
EXPLAIN: The CTA must show the brand, how the user opts in, frequency, the rates disclosure, HELP/STOP, and terms and privacy links. Pre-checked boxes are an automatic rejection.
REF: 6

MC: Realistically, how long does US short code approval take?
- [ ] 3–5 business days
- [ ] About 2 weeks
- [x] 8–12 weeks
- [ ] 6 months
EXPLAIN: Twilio review takes 1–2 weeks and carrier review 6–10, so plan 8–12 weeks (the docs disagree on the exact range). You pay the lease during approval, so bridge with toll-free or 10DLC.
REF: 8

MULTI: Which Messaging Service features are part of the paid Engagement Suite? Select all that apply.
- [x] Message Scheduling
- [x] Link Shortening with click tracking
- [ ] Smart Encoding
- [ ] Sticky Sender
EXPLAIN: Scheduling and Link Shortening are Engagement Suite. Smart Encoding, Sticky Sender, geomatch and the MMS Converter are standard features.
REF: 11

FILL: Sending to a recipient who replied STOP is rejected with error code ___.
ANSWER: 21610
EXPLAIN: 21610 means the recipient is unsubscribed. It isn't billed. Keep your own suppression list so you stop before Twilio has to block the send.
REF: 13

FILL: A message that's still in Twilio's queue when its 10-hour limit runs out fails with error ___.
ANSWER: 30001
EXPLAIN: 30001 is queue overflow. Pace or schedule the send, upgrade the sender type, or set a shorter `ValidityPeriod` so stale messages are dropped on purpose.
REF: 15

MC: A customer's opt-out rate jumps to 4%. Which Deliverability Score (Health Score) subscore takes the hit?
- [ ] Sent Rate
- [x] Compliance
- [ ] Latency
- [ ] Engagement
EXPLAIN: Opt-out rate drives the Compliance subscore: under 1% is healthy, over 3% risks carrier filtering.
REF: 16

MC: Why run Lookup Line Type Intelligence on a list before sending?
- [ ] To register numbers with TCR
- [x] To find landlines and VoIP numbers that will fail with 30006 or waste spend
- [ ] To opt numbers back in after STOP
- [ ] To raise the account's throughput
EXPLAIN: Lookup tells you mobile vs landline vs VoIP before sending, which cleans lists and helps block pumping targets.
REF: 17

MULTI: Which are warning signs of SMS pumping? Select all that apply.
- [x] Bursts of messages to sequential or adjacent numbers
- [x] Traffic to a country you rarely or never send to
- [x] Many OTPs sent but very few completed
- [ ] A high click-through rate on branded short links
EXPLAIN: Sequential numbers on one small carrier, unusual countries and OTPs nobody completes are the classic signature. Stop it first with Geo Permissions, then rate limits, CAPTCHA, and Verify Fraud Guard.
REF: 19
:::

---

## Appendix A: Numbers cheat sheet

| Item | Value |
|---|---|
| GSM-7 single / split | 160 / 153 (toll-free: 152) |
| UCS-2 single / split | 70 / 67 (toll-free: 66) |
| Max body | 1,600 chars |
| MMS | 5 MB total, 10 files; toll-free non-image ≤600 KB |
| Queue depth | 10 h = MPS × 36,000 segments |
| Validity Period | 1–36,000 s (default 36,000) |
| Scheduling window | 15 min – 35 days; 500K per account |
| Link mappings | 90 days; 2,000 req/s |
| MMS Converter link life | 365 days |
| Retention default | 400 days (≥90 for link clicks) |
| Bulk Export file life | 7 days |
| Monitor Alerts history | 30 days |
| Sender pool limit | 400 numbers; 10,000 services per account |
| Subaccounts | 1,000 default |
| Toll-free default MPS | 3 |
| Short code default MPS | 100 |
| Intl long code / alphanumeric MPS | 10 |
| 10DLC MPS | 3.75 / 12 / 120 / 225 by Trust Score tier |
| T-Mobile daily cap | 1K (Sole Proprietor), 2K (LVS), up to 200K (Standard), per EIN, resets midnight PT |
| Unverified account cap | 20,000 messages/day |
| 10DLC fees | Brand $4.50 (+$41.50 vetting); campaign vetting $15; monthly $1.50–$10+ |
| Short code | $1,000 setup; $3K/quarter random, $4.5K/quarter vanity; 8–12 weeks |
| Toll-free verification | Free; ~3 business days; 7-day resubmit window |
| Opt-out health | < 1% healthy, > 3% filtering risk |
| Consent reconfirm | Every 18 months |
| Inbound queue | 500 msg/s per destination |
| Trial | 30 days, 5 verified recipients, template bodies only |

## Appendix B: Conflicts in the docs
Check these before quoting them.

| Topic | Values seen |
|---|---|
| Short code timeline | 6–10, 8–10, 8–12 weeks |
| Short code MMS MPS | 30, 40, 50 |
| Long code MMS account cap | 25 vs 50 |
| WhatsApp throughput | 10 MPS text / 1.5 media vs 80 msg/s |
| Subaccount limit | "Unlimited" (onboarding) vs 1,000 default (IAM API) |
| 10DLC fees | Old $4 / $44 still on some Help Center pages; current $4.50 / $46 |
| LVS MPS | 3.75 (comparison article) vs 12 (MPS table). 3.75 is actually the Low Volume Mixed *campaign* rate |
| Trust Hub review | 48 h vs 72+ h |
| Regulatory bundle review | 24 business hours vs up to 3 business days vs weeks |
| Health Score refresh | Daily over 7 days vs "weekly" |
| 30001 page | Still says US long code = 1 MPS (pre-10DLC) |
| Support SIDs freshness | ≤24 h vs ≤48 h |

## Appendix C: Source index
**Onboarding:** /docs/messaging/onboarding, plus /sms-foundations, /prepare-your-sender-strategy, /build-your-account, /monitor-your-application

**Concepts:** /docs/glossary/what-sms-character-limit, /what-is-gsm-7-character-encoding, /what-is-an-sms-short-message-service, /what-is-mms, /what-is-a-sticky-sender, /what-is-sms-pumping-fraud

**Senders and compliance:**
- /docs/messaging/compliance/a2p-10dlc and its /direct-standard-onboarding, /direct-sole-proprietor-registration-overview and /onboarding-isv pages
- /docs/messaging/compliance/toll-free/console-onboarding and /api-onboarding
- /docs/trust-hub/profiles
- /docs/phone-numbers/regulatory/getting-started/console-create-new-bundle
- /docs/messaging/guides/sending-international-sms-guide
- /docs/messaging/guides/sms-geo-permissions
- /docs/numbers-and-senders/alphanumeric-senders
- https://www.twilio.com/en-us/guidelines/sms

**Build:**
- /docs/iam/api/subaccounts, /docs/iam/api-keys
- /docs/messaging/services, /features/message-scheduling, /features/link-shortening, /tutorials/advanced-opt-out
- /docs/messaging/api/message-resource
- /docs/usage/webhooks/messaging-webhooks, /usage/webhooks/webhooks-connection-overrides
- /docs/messaging/guides/outbound-message-status-in-status-callbacks, /outbound-message-logging, /privacy-message-redaction
- /docs/events, /docs/usage/bulkexport

**Operate:**
- /docs/messaging/features/messaging-insights (and /dashboards), /intelligent-alerts, /twilio-health-score-for-messaging, /sms-pumping-protection-programmable-messaging
- /docs/usage/troubleshooting/alarms, /docs/usage/monitor-alert
- /docs/messaging/guides/account-based-throughput-overview, /market-throughput-overview, /best-practices-at-scale, /debugging-common-issues
- /docs/verify/preventing-toll-fraud/sms-fraud-guard
- /docs/api/errors (30001–30008, 30023, 30034, 21610, and others)

**Help Center:** 360038173654 (sender comparison), 1260803225669 (10DLC MPS), 4407882914971 (brand types), 115002943027 (queues), 223181848 / 1260803966670 / 360022449893 (filtering), 360045004974 (forbidden categories), 223134027 (opt-out keywords), 223182428 (short code audits), 9321443984155 (toll-free rejections), 15778026827291 (10DLC rejection codes)
