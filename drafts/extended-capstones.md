# Extended capstones (archived 2026-12-08)

The full multi-phase capstone builds, replaced in the booklets by 30-minute versions. Not built or published; paste back into a book to restore.


<!-- ===== from books/messaging.md ===== -->

# Part V: Capstone

## Chapter 20: Capstone build, part 1: stand up the stack

**What you'll do:** build a working, small version of a real customer's messaging setup in your own Twilio account, phase by phase. Each phase has the steps, the code, a checkpoint to tick off, and a note on what goes in the architecture doc. Part 2 (Chapter 21) covers opt-out, data, monitoring, OTP and the hand-off.

**Time:** about 3–4 hours over two sittings. **Cost:** a few dollars on an upgraded account (a number plus some messages; see twilio.com/en-us/sms/pricing/us), or close to zero on a trial with limits.

### Phase 0: The brief
**How this maps to a real engagement.** A customer onboarding runs about 8 weeks:

| Week | Milestone | What you deliver | Capstone phases |
|---|---|---|---|
| 1 | Foundations | Discovery: use cases, volumes, geographies, direction, consent | 0 |
| 1–3 | Sender strategy | Sender recommendation plus registration plan (start slow ones on day 1) | 1–2 |
| 2–4 | Build | Architecture doc: accounts, services, keys, data flow | 3–5 |
| 4–6 | Build | Working sessions: webhooks, callbacks, opt-out, test sends | 6–7 |
| 6–8 | Monitor | Insights baseline, alarms, runbook, hand-off | 8–10 |

**Summit Trading** is a fictional US brokerage app. Week 1 discovery asks about use cases, recipients, volumes, direction, customer type, consent and data. Summit's answers:

| Question | Summit's answer |
|---|---|
| Use cases | Trade alerts (time-sensitive), weekly market promos, login OTP, two-way support |
| Recipients | US and Canada |
| Volumes | Alerts ~50K/day, promos ~500K/week in bursts, support ~2K conversations/week |
| Direction | Alerts and promos are one-way; support is two-way, answered by a team |
| Customer type | Direct sender (their own brand), not an ISV |
| Consent | In-app opt-in screen for alerts; separate unchecked box for promos |
| Data | Delivery data must land in their Segment warehouse |

**The design you're implementing** (from Parts II–IV):
- **Accounts:** one subaccount per environment. In this lab you build **`summit-dev`**.
- **Senders:**
  - Alerts and support: a **verified toll-free number**, which works for both US and Canada.
  - Promos: a **short code**. The 8–12 week application isn't part of the lab; record it as a timeline risk.
  - OTP: **Verify**.
- **Messaging Services:** **Summit Alerts** (one-way, Smart Encoding on, 4-hour validity) and **Summit Support** (two-way, Sticky Sender on). Promos get their own service when the short code arrives.
- **Data:** status callbacks into the app, Event Streams for the warehouse, and a daily reconciliation job.

> ⚠️ **Don't register the fictional company.** Toll-free verification, A2P 10DLC and short code applications must describe a real business you're authorized to represent. In this lab you *draft* Summit's submissions, and only submit for a real use case.

### Phase 1: Account foundation
1. **Account.** Use an upgraded (paid) account if you can. A trial works for most phases, but it can only text verified numbers and may restrict message content.
2. **Security.** Turn on **2FA** for your user (Console → your profile → User settings).
3. **Tools.**
   - Install the Twilio CLI (`brew tap twilio/brew && brew install twilio`).
   - Install Node 18+ or Python 3.10+.
   - Install a tunnel such as ngrok, so Twilio can reach your laptop.
4. **Geo Permissions.** In Console → Messaging → Settings → Geo permissions, enable **only the United States and Canada**.
5. **Create the dev subaccount and its API key** with the script below.

```python title="phase1_subaccount.py"
import os
from twilio.rest import Client

parent = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])

sub = parent.api.v2010.accounts.create(friendly_name="summit-dev")
sub_client = Client(sub.sid, sub.auth_token)
key = sub_client.new_keys.create(friendly_name="summit-dev-app")

print("export SUMMIT_ACCOUNT_SID=" + sub.sid)
print("export SUMMIT_AUTH_TOKEN=" + sub.auth_token)   # needed to validate webhook signatures
print("export SUMMIT_API_KEY=" + key.sid)
print("export SUMMIT_API_SECRET=" + key.secret)       # shown once: save it now
```

Run it, then paste the four `export` lines into your shell (or a `.env` file that you don't commit). The rest of this lab uses the **subaccount** credentials.

:::checklist Checkpoint: account foundation
- [ ] 2FA is on for your Twilio user
- [ ] Geo Permissions allow only the US and Canada
- [ ] A `summit-dev` subaccount exists, and you have its SID, auth token, API key and secret
- [ ] The Twilio CLI, Node or Python, and ngrok are installed
:::

**For the architecture doc:** the account hierarchy (parent → summit-dev, summit-prod), who has which Console role, and that every app uses a subaccount API key, never the parent's Auth Token.

### Phase 2: Get a sender
Pick the path that fits your situation:

| Path | When | What to do |
|---|---|---|
| **A. Existing sender** | You already have a verified toll-free number or a registered 10DLC number in an account you may use for testing | Transfer it into `summit-dev` (Chapter 10), or run the lab in that account. Remember transfers mean re-registering. |
| **B. Real business** | You're onboarding a real company that has agreed | Buy a toll-free number in `summit-dev` and submit Toll-Free Verification with *their* details. It's free and takes about 3 business days, so carry on with Phases 3–4 while it's in review. |
| **C. Neither** | Learning only | Use the trial number (or buy a toll-free number and leave it unverified). Sends to US numbers are blocked with **30032** until it's verified. That's a useful error to see, and Phases 3, 4, 7 and 9 still work. |

Buy a toll-free number in the subaccount:

```python title="phase2_number.py"
import os
from twilio.rest import Client

client = Client(os.environ["SUMMIT_API_KEY"], os.environ["SUMMIT_API_SECRET"], os.environ["SUMMIT_ACCOUNT_SID"])

candidates = client.available_phone_numbers("US").toll_free.list(sms_enabled=True, limit=3)
number = client.incoming_phone_numbers.create(phone_number=candidates[0].phone_number)
print("export SUMMIT_NUMBER_SID=" + number.sid, "  # " + number.phone_number)
```

**Draft Summit's toll-free verification** (don't submit it). Fill it in as you would for a customer, then check it against the rejection list in Chapter 7:

```text title="Summit Trading TFV draft (practice only)"
BusinessName:             Summit Trading Inc. (fictional)
BusinessWebsite:          https://summit-trading.example
UseCaseCategories:        ACCOUNT_NOTIFICATIONS, CUSTOMER_CARE
UseCaseSummary:           Trade execution alerts and price alerts for customers who opt in inside the
                          Summit app (Settings → Notifications), plus replies to support questions.
ProductionMessageSample:  Summit: Your order to buy 10 AAPL filled at $191.20. Reply STOP to opt out.
OptInType:                WEB_FORM  (in-app screen; screenshot hosted at a public URL)
MessageVolume:            100,000   (monthly estimate)
```

:::checklist Checkpoint: sender
- [ ] A toll-free number is in `summit-dev` (or you've noted which existing sender you'll use)
- [ ] The TFV draft has a business name, website, use case, sample with opt-out, opt-in type and volume
- [ ] You know your path (A, B or C), and whether US sends will work yet
:::

**For the architecture doc:** a sender per use case, with the registration plan (owner, submitted date, expected approval). The short code application is the timeline risk.

### Phase 3: Messaging Services
Create two services. **Summit Alerts** is one-way, with stale alerts dropped after 4 hours. **Summit Support** is two-way and keeps the same number per customer. Webhooks point at the app you'll build in Phase 4, so start the tunnel first:

```bash title="Start the tunnel (keep this running)"
ngrok http 3000
# copy the https forwarding URL, e.g. https://abc123.ngrok-free.app
export PUBLIC_URL=https://abc123.ngrok-free.app
```

```python title="phase3_services.py"
import os
from twilio.rest import Client

client = Client(os.environ["SUMMIT_API_KEY"], os.environ["SUMMIT_API_SECRET"], os.environ["SUMMIT_ACCOUNT_SID"])
url = os.environ["PUBLIC_URL"]

alerts = client.messaging.v1.services.create(
    friendly_name="Summit Alerts",
    status_callback=f"{url}/sms/status",
    smart_encoding=True,
    validity_period=14400,                 # 4 h: a stale trade alert is worse than none
)
support = client.messaging.v1.services.create(
    friendly_name="Summit Support",
    status_callback=f"{url}/sms/status",
    sticky_sender=True,
    smart_encoding=True,
    use_inbound_webhook_on_number=False,   # use the service-level inbound webhook below
    inbound_request_url=f"{url}/sms/inbound",
)

# One toll-free number per pool (more would be snowshoeing). The lab puts it in Support.
client.messaging.v1.services(support.sid).phone_numbers.create(phone_number_sid=os.environ["SUMMIT_NUMBER_SID"])

print("export SUMMIT_ALERTS_SID=" + alerts.sid)
print("export SUMMIT_SUPPORT_SID=" + support.sid)
```

In the lab, the Alerts service has no sender of its own yet. In production it would get its own verified number. For the Phase 5 alert test, add the number to Alerts temporarily, or send alerts through Support and note the difference.

:::checklist Checkpoint: Messaging Services
- [ ] Two services exist in Console → Messaging → Services
- [ ] Support has the toll-free number in its sender pool, Sticky Sender on, and its inbound webhook set to your tunnel
- [ ] Both services send status callbacks to `/sms/status`
:::

**For the architecture doc:** one service per use case, with its feature settings and why (validity period for alerts, Sticky Sender for support), plus the plan for the promo service.

### Phase 4: The webhook app
A small Node app that receives inbound messages and status callbacks. It validates signatures, stores the first status itself, and applies status-rank ordering. Everything from Chapters 3, 12 and 13 in one file:

```bash title="Set up the project"
mkdir summit-webhooks && cd summit-webhooks
npm init -y && npm install express twilio
export TWILIO_AUTH_TOKEN=$SUMMIT_AUTH_TOKEN    # twilio.webhook() validates with this
```

```js title="server.js"
const express = require("express");
const twilio = require("twilio");
const fs = require("fs");

const app = express();
app.set("trust proxy", true);                          // ngrok terminates HTTPS in front of us
app.use(express.urlencoded({ extended: false }));
app.use(express.json());                               // Event Streams posts JSON (Phase 7)
const verify = twilio.webhook({ protocol: "https" });  // validate against the public https URL

const client = twilio(process.env.SUMMIT_API_KEY, process.env.SUMMIT_API_SECRET,
                      { accountSid: process.env.SUMMIT_ACCOUNT_SID });

// --- tiny "database" -------------------------------------------------------
const DB = "messages.json";
const db = fs.existsSync(DB) ? JSON.parse(fs.readFileSync(DB)) : {};
const save = () => fs.writeFileSync(DB, JSON.stringify(db, null, 2));
const RANK = { accepted: 0, scheduled: 0, queued: 1, sending: 2, sent: 3,
               delivered: 4, undelivered: 4, failed: 4, canceled: 4, read: 5 };
function record(sid, status, errorCode) {
  const cur = db[sid]?.status;
  if ((RANK[status] ?? -1) > (RANK[cur] ?? -1)) {
    db[sid] = { ...db[sid], status, errorCode: errorCode || null, updated: new Date().toISOString() };
    save();
  }
}

// --- send (local only): stores the initial status, which never gets a callback ---
app.get("/send", async (req, res) => {
  const { to, body, service = "support" } = req.query;
  const sid = service === "alerts" ? process.env.SUMMIT_ALERTS_SID : process.env.SUMMIT_SUPPORT_SID;
  try {
    const m = await client.messages.create({ to, body, messagingServiceSid: sid });
    db[m.sid] = { to, body, status: m.status, created: new Date().toISOString() }; save();
    res.json({ sid: m.sid, status: m.status });
  } catch (e) {
    res.status(400).json({ code: e.code, message: e.message });   // e.g. 21610, 21408
  }
});

// --- inbound messages ---------------------------------------------------------
const KEYWORDS = /^(stop|stopall|unsubscribe|cancel|end|quit|revoke|optout|start|yes|unstop|help|info)$/i;
app.post("/sms/inbound", verify, (req, res) => {
  const { From, Body = "", OptOutType } = req.body;
  console.log("inbound", From, JSON.stringify(Body), OptOutType || "");
  const twiml = new twilio.twiml.MessagingResponse();
  // Twilio already handles opt-out keywords; replying again would be redundant or blocked
  if (!OptOutType && !KEYWORDS.test(Body.trim())) {
    twiml.message("Summit Trading: thanks, a support specialist will reply shortly. Reply STOP to opt out.");
  }
  res.type("text/xml").send(twiml.toString());
});

// --- status callbacks (can arrive out of order) -------------------------------
app.post("/sms/status", verify, (req, res) => {
  const { MessageSid, MessageStatus, ErrorCode } = req.body;
  console.log("status", MessageSid, MessageStatus, ErrorCode || "");
  record(MessageSid, MessageStatus, ErrorCode);
  res.sendStatus(200);
});

// --- Event Streams sink (Phase 7) ---------------------------------------------
app.post("/events", (req, res) => {
  const events = Array.isArray(req.body) ? req.body : [req.body];
  for (const e of events) console.log("event", e.type, e.data?.messageSid || "", e.data?.messageStatus || "");
  res.sendStatus(200);
});

app.listen(3000, () => console.log("Summit webhooks on :3000"));
```

```bash title="Run it"
node server.js
```

:::nugget Signature checks fail behind a tunnel unless you fix the URL
ngrok receives `https://…` and forwards plain `http://localhost:3000`. Without `trust proxy` and `protocol: "https"`, the app rebuilds the URL as http, every signature check fails, and Twilio gets 403s. It's the same problem customers hit behind load balancers (Chapter 12), now on your own laptop.
:::

:::checklist Checkpoint: webhook app
- [ ] `node server.js` runs, and the ngrok URL forwards to it
- [ ] `TWILIO_AUTH_TOKEN` is the **subaccount's** auth token, so signature validation passes
- [ ] `messages.json` is created when you send your first message (Phase 5)
:::

**For the architecture doc:** the inbound flow (who answers support messages, and how keywords are handled), the status data flow, and that every webhook validates signatures.

### Phase 5: Send and observe
Use the `/send` route on your own phone number (verified, if you're on a trial):

```bash title="Send a support message, then watch the server log"
curl "http://localhost:3000/send?to=%2B15551234567&body=Summit%3A%20test%20message.%20Reply%20STOP%20to%20opt%20out."
# → {"sid":"SM…","status":"accepted"}   then the log shows queued → sent → delivered
```

Work through these experiments and note what you see:

1. **The status path.** Send a message. Compare the initial `accepted` stored by `/send` with the callbacks that follow. Open `messages.json`.
2. **Segments.** Send 150 GSM-7 characters, then the same text with one emoji. Compare `num_segments` in Console → Monitor → Logs → Messaging.
3. **Smart Encoding.** Send a message with “smart quotes” through Support (Smart Encoding is on). Check that it stayed at 1 segment.
4. **Two-way.** Reply to the message from your phone. Your app's auto-reply should arrive, and the server log shows the inbound webhook.
5. **Sticky Sender.** If you add a second number to Support, send twice and confirm the `From` stays the same.
6. **Scheduling.** Schedule a reminder 20 minutes out, then cancel it. The `canceled` callback appears.

```python title="phase5_schedule.py"
import os
from datetime import datetime, timedelta, timezone
from twilio.rest import Client

client = Client(os.environ["SUMMIT_API_KEY"], os.environ["SUMMIT_API_SECRET"], os.environ["SUMMIT_ACCOUNT_SID"])
m = client.messages.create(
    to=os.environ["MY_PHONE"], messaging_service_sid=os.environ["SUMMIT_SUPPORT_SID"],
    body="Summit: market opens in 15 minutes. Reply STOP to opt out.",
    schedule_type="fixed", send_at=datetime.now(timezone.utc) + timedelta(minutes=20),
)
print(m.sid, m.status)                                   # scheduled (no callback for this)
client.messages(m.sid).update(status="canceled")         # this one does fire a callback
```

On path C (unverified toll-free), step 1 ends in **`undelivered`/`failed` with 30032**. Record it, because that's exactly what a customer sees before verification finishes.

:::checklist Checkpoint: send and observe
- [ ] You've seen `accepted` (from the API) and then `queued → sent → delivered` (callbacks) for one message
- [ ] You compared segment counts with and without an emoji
- [ ] A reply from your phone reached `/sms/inbound` and got the auto-reply
- [ ] A scheduled message was created and then canceled, with the `canceled` callback logged
:::

**For the architecture doc:** a status lifecycle diagram, encoding rules for the copy team (no smart quotes, emoji budget), and scheduling rules (UTC, 15 min–35 days, Messaging Service required).

---

## Chapter 21: Capstone build, part 2: operate and hand off

**What you'll do:** finish the Summit Trading build with opt-out handling, data pipelines, monitoring and OTP. Then turn everything you built into the architecture doc a customer would sign off.

### Phase 6: Opt-out
1. From your phone, text **STOP** to the Support number. Twilio replies with its standard confirmation, and your server logs the inbound webhook with no auto-reply (the keyword guard).
2. Try to send to yourself again with `/send`. It returns **21610**, and you aren't billed.
3. Text **START** (on toll-free, **YES doesn't work**). Send again; it goes through.
4. Read the Advanced Opt-Out section (Chapter 13), but **don't turn it on in this lab.** Only Support can turn it off again.

:::checklist Checkpoint: opt-out
- [ ] STOP blocked sends to your number (21610 from `/send`)
- [ ] START re-subscribed you, and sends work again
- [ ] You wrote down how Summit's own suppression list will stay in sync (Chapter 13's pre-send guard)
:::

**For the architecture doc:** keyword behavior per sender type, the source of truth for consent (Summit's database, synced from inbound webhooks and 21610s), and when consent gets reconfirmed (every 18 months).

### Phase 7: Data: Event Streams and reconciliation
Stream the subaccount's messaging events into your app (or a Segment source if you have a dev workspace):

```python title="phase7_event_streams.py"
import os
from twilio.rest import Client

client = Client(os.environ["SUMMIT_API_KEY"], os.environ["SUMMIT_API_SECRET"], os.environ["SUMMIT_ACCOUNT_SID"])

sink = client.events.v1.sinks.create(
    description="summit-dev webhook sink",
    sink_type="webhook",
    sink_configuration={"destination": f"{os.environ['PUBLIC_URL']}/events", "method": "POST", "batch_events": False},
)
# Segment instead: sink_type="segment", sink_configuration={"write_key": os.environ["SEGMENT_WRITE_KEY"]}

client.events.v1.subscriptions.create(
    description="summit-dev messaging",
    sink_sid=sink.sid,
    types=[{"type": f"com.twilio.messaging.message.{s}"} for s in ("sent", "delivered", "undelivered", "failed")]
         + [{"type": "com.twilio.messaging.inbound-message.received"}],
)
print("sink", sink.sid, sink.status)
```

- If the sink stays `initialized`, use the Event Streams **Sink Test** and **Sink Validate** endpoints to activate it.
- Send two messages and compare the `/events` log lines with the `/sms/status` lines. The same facts arrive by two routes, possibly in a different order.

Then reconcile, as you would run it daily in production:

```python title="phase7_reconcile.py"
import json, os
from twilio.rest import Client

client = Client(os.environ["SUMMIT_API_KEY"], os.environ["SUMMIT_API_SECRET"], os.environ["SUMMIT_ACCOUNT_SID"])
FINAL = {"delivered", "undelivered", "failed", "canceled", "read"}
db = json.load(open("summit-webhooks/messages.json"))

for sid, row in db.items():
    if row.get("status") not in FINAL:
        m = client.messages(sid).fetch()
        print(f"{sid}: stored={row.get('status')} actual={m.status} error={m.error_code}")
```

:::checklist Checkpoint: data
- [ ] An Event Streams sink and subscription exist in `summit-dev` (subscriptions don't roll up from the parent)
- [ ] Event lines appear in your server log for new messages
- [ ] The reconcile script finds any message still not final and fetches its real status
:::

**For the architecture doc:** where data lands (Event Streams → Segment → warehouse), the reconciliation schedule (daily, plus polling anything not final after 12 h), and retention (400 days by default, at least 90 if using link shortening).

### Phase 8: Monitoring
1. **Alarm.** In Console (in `summit-dev`), go to Monitor → Alerts → Alarms → Create. Set error **21610**, threshold 1, window 5 minutes, and a webhook.site URL or email. Text STOP and send again to trigger it.
2. **Add the production alarm set** on paper: 30007, 30034, 30032, 30001, 30023, 21610, 30450. **One set per subaccount.**
3. **Intelligent Alerts.** Turn on email notifications for 30001, 30005, 30006, 30007 and 30008.
4. **Insights.** Open Monitor → Insights → Messaging. Find your messages in Delivery & Errors, and your STOP in Responses.

:::checklist Checkpoint: monitoring
- [ ] A 21610 alarm fired, and you've seen its payload (every value is a string)
- [ ] Intelligent Alerts emails are on for the five supported error codes
- [ ] You found your test traffic in Insights (Delivery & Errors, and Responses)
:::

### Phase 9: OTP with Verify
```python title="phase9_verify.py"
import os
from twilio.rest import Client

client = Client(os.environ["SUMMIT_API_KEY"], os.environ["SUMMIT_API_SECRET"], os.environ["SUMMIT_ACCOUNT_SID"])
svc = client.verify.v2.services.create(friendly_name="Summit Login")

client.verify.v2.services(svc.sid).verifications.create(to=os.environ["MY_PHONE"], channel="sms")
code = input("Code from your phone: ")
check = client.verify.v2.services(svc.sid).verification_checks.create(to=os.environ["MY_PHONE"], code=code)
print(check.status)   # approved
```
- Verify needs no sender and no A2P registration of your own, so it works even on path C.
- Note the Fraud Guard setting on the service (Chapter 19).

:::checklist Checkpoint: OTP
- [ ] A Verify service exists, and you received and approved a code
- [ ] You can explain why Summit's OTP doesn't go through the Alerts service
:::

### Phase 10: Write the architecture doc, then tear down
You now have every section from real configuration. Fill in this template using your notes from each phase:

1. Business context and use cases (Phase 0)
2. Geographies, volumes and throughput math (Chapter 15's calculator: alerts at 50K/day on a 3 MPS toll-free number?)
3. Sender strategy and registration plan, with owners and dates (Phase 2)
4. Account and subaccount hierarchy (Phase 1)
5. Messaging Services and their settings (Phase 3)
6. Auth, roles, 2FA and Geo Permissions (Phase 1)
7. Inbound handling and opt-out (Phases 4 and 6)
8. Data flow, reconciliation and retention (Phases 5 and 7)
9. Monitoring and alarms (Phase 8)
10. OTP and fraud controls (Phase 9)
11. Risks and open items (short code timeline, toll-free throughput, T-Mobile caps per EIN)

:::nugget The throughput math tells you about a sender problem
Run Summit's alerts through the Chapter 15 calculator. 50,000 alerts a day mostly fall in market hours. At toll-free's default 3 MPS, a burst of 10,000 alerts at market open takes almost an hour to drain, so the "time-sensitive" ones aren't. That finding is the business case for High-Throughput Toll-Free or a short code. The capstone is designed to surface it.
:::

**Tear down** so you aren't billed after the lab:

```python title="phase10_teardown.py"
import os
from twilio.rest import Client

sub = Client(os.environ["SUMMIT_API_KEY"], os.environ["SUMMIT_API_SECRET"], os.environ["SUMMIT_ACCOUNT_SID"])
for n in sub.incoming_phone_numbers.list():
    n.delete()                                           # releases the number
parent = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])
parent.api.v2010.accounts(os.environ["SUMMIT_ACCOUNT_SID"]).update(status="closed")   # permanent
```

:::checklist Checkpoint: hand-off
- [ ] The architecture doc covers all 11 sections, backed by things you actually configured
- [ ] The throughput finding (alerts vs toll-free MPS) is in the risks section
- [ ] Numbers are released and `summit-dev` is closed, or you've deliberately kept them
:::

---



<!-- ===== from books/flex.md ===== -->

# Part V: Capstone

## Chapter 19: Capstone build, part 1: routing

**What you'll do:** build a small but real contact center in a Flex trial account, starting with the routing engine. You'll add test "bot" workers through the API so you can watch routing decisions without a team of colleagues, then break things on purpose and diagnose them. Chapter 20 adds the IVR, messaging, a plugin and supervision.

**Time:** about 3 hours for this chapter. **Cost:** a Flex trial is free, and comes with about $14.50 of credit for calls and messages.

### Phase 0: The brief
**Northwind Insurance** (fictional) is moving its contact center to Flex. Discovery found:

| Question | Northwind's answer |
|---|---|
| Channels and volumes | Voice ~1,800 calls per 30-min peak (6-min AHT), plus SMS and webchat for policy questions |
| Service level | 80% answered within 30 s |
| Routing rules | Claims calls jump the queue; Spanish callers reach Spanish speakers; customers with an open claim reach **their adjuster** for 20 s first |
| Agents | 240 across 3 sites; blended agents take voice 1 + chat 2 |
| Compliance | Card payments on renewal calls (PCI) |
| Integrations | Salesforce screen-pops; reporting into a Segment warehouse |

**What you'll build in the lab:**
- skills `sales`, `support`, `claims`, `spanish`
- a Lunch Activity
- three queues
- a **Northwind Routing** workflow with escalation, known-adviser routing and a catch-all
- test workers to prove it works

You are the only human agent. The bots exist so the Workflow has someone to route to.

### Phase 1: Account and tools
1. **Create a Flex account:** Console → Flex → Overview → create a new Flex account. It starts as a trial. Callers hear a trial message and press a key, and SMS can only go to verified numbers.
2. **Launch Flex**, log in through the Console (that makes you an **admin** and a Worker), and set yourself **Available**.
3. **Note your SIDs:** in Console → TaskRouter → Workspaces → **Flex Task Assignment**, copy the Workspace SID (`WS…`).
4. **Create an API key in the Flex account** (Console → Account → API keys).
5. **Install the tools:**
   - Twilio CLI, with `twilio plugins:install @twilio-labs/plugin-flex`
   - Python 3.10+ and `pip install twilio`
   - Node 18 or 20 (for the plugin in Chapter 20)

```bash title="Environment for the lab scripts"
export FLEX_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
export FLEX_API_KEY=SKxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
export FLEX_API_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
export WORKSPACE_SID=WSxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
export MY_WORKER_NAME="you@example.com"     # your Worker's friendly_name (Console → TaskRouter → Workers)
```

:::checklist Checkpoint: account and tools
- [ ] You can log in to the Flex UI and set yourself Available
- [ ] You have the Workspace SID and an API key for the Flex account
- [ ] The Twilio CLI with the Flex plugin, plus Python with `twilio`, are installed
:::

### Phase 2: Skills, Activities and your own Worker
In Flex, skills live in the Worker attribute **`routing.skills`**. You can manage them in the Flex UI (Admin skills settings, then Teams → select an agent → Skills), or set them directly through the API. The script below uses the API so the result is predictable:

```python title="lab_common.py (imported by the other scripts)"
import json, os
from twilio.rest import Client

client = Client(os.environ["FLEX_API_KEY"], os.environ["FLEX_API_SECRET"], os.environ["FLEX_ACCOUNT_SID"])
ws = client.taskrouter.v1.workspaces(os.environ["WORKSPACE_SID"])

def activity(name):
    return next(a for a in ws.activities.list() if a.friendly_name == name)

def worker(name):
    return next(w for w in ws.workers.list() if w.friendly_name == name)

def merge_attributes(w_sid, **updates):
    current = json.loads(ws.workers(w_sid).fetch().attributes)   # list() returns null attributes
    current.setdefault("routing", {}).update(updates.pop("routing", {}))
    current.update(updates)
    ws.workers(w_sid).update(attributes=json.dumps(current, separators=(",", ":")))   # minified (4096-char limit)
    return current
```

```python title="phase2_skills.py"
from lab_common import *

# A Lunch activity: unavailable, so no new reservations
if not any(a.friendly_name == "Lunch" for a in ws.activities.list()):
    ws.activities.create(friendly_name="Lunch", available=False)

me = worker(os.environ["MY_WORKER_NAME"])
print(merge_attributes(me.sid, routing={"skills": ["sales", "support"], "levels": {"sales": 3}}))
```

:::checklist Checkpoint: skills and activities
- [ ] A **Lunch** Activity exists, and it's unavailable
- [ ] Your Worker's attributes show `routing.skills` = `["sales","support"]` (fetch it in Console → TaskRouter → Workers)
- [ ] You know that SSO logins would overwrite these attributes (Chapter 3), and that Console logins don't
:::

### Phase 3: Test workers
Create three bot Workers through the API, and make them Available. They can't log in to Flex, but TaskRouter routes to them, and you can accept their reservations from a script.

```python title="phase3_bots.py"
from lab_common import *

BOTS = {
    "bot-sales":   {"routing": {"skills": ["sales"]}},
    "bot-spanish": {"routing": {"skills": ["support", "spanish"]}},
    "bot-adjuster": {"routing": {"skills": ["support", "claims"]}},
}
available = activity("Available").sid
for name, attrs in BOTS.items():
    existing = [w for w in ws.workers.list() if w.friendly_name == name]
    w = existing[0] if existing else ws.workers.create(friendly_name=name, attributes=json.dumps(attrs))
    ws.workers(w.sid).update(activity_sid=available)
    print(name, w.sid)
```
Copy the `bot-adjuster` Worker SID. It's Northwind's "known adjuster" in Phase 6.

:::checklist Checkpoint: test workers
- [ ] Three bot Workers appear in Console → TaskRouter → Workers, all Available
- [ ] You saved the `bot-adjuster` Worker SID
:::

### Phase 4: Queues
```python title="phase4_queues.py"
from lab_common import *

QUEUES = {
    "Sales":   "routing.skills HAS 'sales'",
    "Support": "routing.skills HAS 'support'",
    "Spanish": "routing.skills HAS 'spanish'",
}
for name, expr in QUEUES.items():
    q = next((q for q in ws.task_queues.list() if q.friendly_name == name), None) \
        or ws.task_queues.create(friendly_name=name, target_workers=expr)
    members = [w.friendly_name for w in ws.workers.list(task_queue_sid=q.sid)]
    print(f"{name:8} {q.sid}  {expr:32} → {members}")
```
Before running it, predict who ends up in each queue, using the expression tester in Chapter 5. `Everyone` (`1==1`) already exists.

:::checklist Checkpoint: queues
- [ ] Sales has you and bot-sales; Support has you, bot-spanish and bot-adjuster; Spanish has bot-spanish
- [ ] The membership matched your prediction from the expression tester
:::

### Phase 5: The Northwind Routing workflow
```python title="phase5_workflow.py"
from lab_common import *

Q = {q.friendly_name: q.sid for q in ws.task_queues.list()}
config = {
  "task_routing": {
    "filters": [
      { "filter_friendly_name": "Known adjuster",
        "expression": "adjuster_sid != null",
        "targets": [
          { "queue": Q["Support"], "known_worker_sid": "task.adjuster_sid", "priority": 50, "timeout": 20 },
          { "queue": Q["Support"], "priority": 50 } ] },
      { "filter_friendly_name": "Claims",
        "expression": "skillsNeeded == 'claims'",
        "targets": [
          { "queue": Q["Support"], "priority": 100, "timeout": 60 },
          { "queue": Q["Everyone"], "priority": 100 } ] },
      { "filter_friendly_name": "Spanish",
        "expression": "language == 'es'",
        "targets": [
          { "queue": Q["Spanish"], "timeout": 60 },
          { "queue": Q["Everyone"] } ] },
      { "filter_friendly_name": "Sales",
        "expression": "skillsNeeded == 'sales'",
        "targets": [
          { "queue": Q["Sales"], "timeout": 30 },
          { "queue": Q["Everyone"] } ] }
    ],
    "default_filter": { "queue": Q["Everyone"] }
  }
}
existing = next((w for w in ws.workflows.list() if w.friendly_name == "Northwind Routing"), None)
if existing:
    wf = ws.workflows(existing.sid).update(configuration=json.dumps(config))
else:
    wf = ws.workflows.create(friendly_name="Northwind Routing", configuration=json.dumps(config),
                             task_reservation_timeout=30)
print("export WORKFLOW_SID=" + wf.sid)
```
Read it the way TaskRouter will:
- **Top to bottom, first match wins.** The adjuster filter goes first because it's the most specific.
- **Every filter ends with a target that has no timeout,** so nothing is canceled by falling off the end.
- **Claims gets priority 100,** so it jumps ahead of other tasks in shared queues.

:::checklist Checkpoint: workflow
- [ ] The **Northwind Routing** workflow saved without errors (an invalid config keeps the old version)
- [ ] You can explain why "Known adjuster" comes first, and why each filter ends with a no-timeout target
:::

### Phase 6: Routing drills
**Set yourself Offline in Flex first,** so drill tasks go to the bots and not to your screen. This script creates a task, waits, then shows where it went:

```python title="phase6_drill.py"
import sys, time
from lab_common import *

def drill(label, attrs, wait=5):
    t = ws.tasks.create(attributes=json.dumps(attrs), workflow_sid=os.environ["WORKFLOW_SID"], task_channel="default")
    time.sleep(wait)
    t = ws.tasks(t.sid).fetch()
    print(f"\n== {label}: {t.sid} status={t.assignment_status} queue={t.task_queue_friendly_name} priority={t.priority}")
    for r in ws.tasks(t.sid).reservations.list():
        print(f"   reservation → {r.worker_name}: {r.reservation_status}")
    for e in reversed(ws.events.list(task_sid=t.sid, limit=20)):
        print(f"   {e.event_type:28} {e.description}")
    return t

def accept_and_complete(t):
    for r in ws.tasks(t.sid).reservations.list(reservation_status="pending"):
        ws.tasks(t.sid).reservations(r.sid).update(reservation_status="accepted")
        ws.tasks(t.sid).update(assignment_status="completed")
        print("   accepted by", r.worker_name, "and completed")
        return

DRILLS = {   # name: (attributes, seconds to wait, accept afterwards?)
    "sales":    ({"skillsNeeded": "sales"}, 5, True),
    "adjuster": ({"skillsNeeded": "claims", "adjuster_sid": os.environ.get("ADJUSTER_SID")}, 5, True),
    "spanish":  ({"language": "es"}, 70, True),
    "typo":     ({"skilsNeeded": "sales"}, 5, True),
    "missed":   ({"skillsNeeded": "sales"}, 40, False),   # don't accept: watch the timeout
    "fall-off": ({"skillsNeeded": "sales"}, 40, False),
}

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "sales"
    attrs, wait, accept = DRILLS[name]
    t = drill(name, attrs, wait)
    if accept:
        accept_and_complete(t)
```
Run a drill by name, for example `python3 phase6_drill.py sales`. Set `export ADJUSTER_SID=WK…` (from Phase 3) before the adjuster drill.
Run each drill, predict the result first, and note what the events show:

1. **Sales** (`sales`): `{"skillsNeeded": "sales"}` should reserve **bot-sales** in the Sales queue.
2. **Known adjuster** (`adjuster`): `{"skillsNeeded": "claims", "adjuster_sid": "<bot-adjuster SID>"}` should reserve **bot-adjuster**, even though bot-spanish is also in Support.
3. **Spanish with nobody there:**
   - Set bot-spanish to Lunch, then run the `spanish` drill (it waits 70 s).
   - It sits in Spanish for about 60 s (the task's age), then moves to Everyone.
   - Look for `workflow.timeout` in the events.
4. **The typo** (`typo`): `{"skilsNeeded": "sales"}` (misspelled) matches no filter, so it lands in **Everyone** through the default filter, quietly. Find `workflow.target-matched` and see which filter it names.
5. **A missed reservation:**
   - Run the `missed` drill. It doesn't accept, and waits 40 s.
   - The reservation times out, and **bot-sales is moved to Offline** (the Workspace's Timeout Activity).
   - Fetch the worker to confirm, then set it back to Available.
6. **Falling off the end (optional):**
   - Temporarily remove the `Everyone` target from the Sales filter, and set bot-sales and yourself Offline.
   - Run the `fall-off` drill. The task is **canceled** after 30 s; it doesn't fall to the default filter.
   - Put the target back.

:::nugget The events log is your routing debugger
Every drill's answer is in the task's events: `workflow.target-matched` (which filter and target), `task-queue.entered`, `reservation.created`, `reservation.timeout`, `workflow.timeout` and `task.canceled`. On a customer escalation, ask for one Task SID and read its events before opening the Workflow JSON.
:::

:::checklist Checkpoint: routing drills
- [ ] Drills 1 and 2 reserved the expected bot
- [ ] Drill 3 escalated from Spanish to Everyone after about 60 s, and you found `workflow.timeout`
- [ ] Drill 4 showed the typo going quietly to the default filter
- [ ] Drill 5 moved bot-sales to Offline after a missed reservation, and you set it back
- [ ] (Optional) Drill 6 canceled a task that fell off the last target
:::

**For the design doc:** the Workflow JSON with comments, the escalation timings measured from task age, the catch-all policy, and the "known adjuster" attribute contract (who sets `adjuster_sid`, and that it's `null` when there's no open claim).

---

## Chapter 20: Capstone build, part 2: channels, UI and operations

**What you'll do:** put real calls and messages through the routing you built, customize the agent UI with a plugin, set up supervision and metrics, and write the design doc.

### Phase 7: The IVR and a real call
1. **Give yourself the skill:** your Worker already has `sales` and `support`. Set yourself **Available** and set the bots to **Lunch**, so real calls come to you.
2. **Edit the flow:** Console → Studio → Flows → **Voice IVR**. Add these widgets between the Trigger and Send to Flex:
   - **Gather Input On Call** named `MainMenu`. Say: "For sales press 1. For claims press 2. Para español, oprima 3." Stop gathering after 1 digit.
   - **Split Based On…** on `{{widgets.MainMenu.Digits}}`, with branches 1, 2 and 3.
   - **Three Send to Flex widgets**, each using Workflow **Northwind Routing** and Channel **Voice**, with these attributes:

```json title="Send to Flex attributes per branch"
{"type": "inbound", "name": "{{trigger.call.From}}", "skillsNeeded": "sales"}
{"type": "inbound", "name": "{{trigger.call.From}}", "skillsNeeded": "claims"}
{"type": "inbound", "name": "{{trigger.call.From}}", "language": "es"}
```
3. Set a **timeout** on each Send to Flex widget (for example 600 s, rather than the 3600 default). Then click **Publish**.
4. **Call the Flex number from your phone.** Press through the trial message, choose 1, and accept in Flex. Try **hold/unhold**, then hang up, **wrap up** and **Complete**.
5. **Call again and press 3,** with bot-spanish on Lunch and you lacking `spanish`. It waits about 60 s, then reaches you through Everyone.

:::checklist Checkpoint: IVR and voice
- [ ] The published IVR routes digits 1, 2 and 3 to Northwind Routing with different attributes
- [ ] You accepted a sales call in Flex, used hold, wrapped up and completed it
- [ ] The Spanish call escalated to Everyone after about 60 s, the same timing as drill 3
:::

### Phase 8: SMS and webchat
1. **Route SMS through your Workflow:** open the **Messaging Flow** in Studio, set its Send to Flex Workflow to **Northwind Routing** with attributes `{"skillsNeeded": "support"}`, and Publish.
2. **Text the Flex number** from your phone. Accept the SMS task in Flex, reply, and complete it.
3. **Allow two chats at once:** set your chat capacity to 2 with the script below, open **Webchat → Launch Demo** (Console → Flex → Channel management → Webchat) in two browser windows, and handle two chats at the same time.

```python title="phase8_capacity.py"
from lab_common import *

me = worker(os.environ["MY_WORKER_NAME"])
for wc in ws.workers(me.sid).worker_channels.list():
    if wc.task_channel_unique_name == "chat":
        ws.workers(me.sid).worker_channels(wc.sid).update(capacity=2)
        print("chat capacity → 2")
```

:::checklist Checkpoint: messaging
- [ ] An inbound SMS became a task through Northwind Routing, and you replied from Flex
- [ ] With chat capacity 2, you handled two webchats at once
- [ ] You can explain why a third chat waits, and why voice is still one at a time
:::

### Phase 9: A plugin
```bash title="Create and run a plugin locally"
twilio flex:plugins:create plugin-northwind --install --flexui2
cd plugin-northwind
twilio flex:plugins:start        # Flex with your plugin at http://localhost:3000
```
Open the plugin class in `src/` and add a CRM screen-pop plus a confirmation step on accept, inside `init`:

```js title="Inside init(flex, manager)"
// Screen-pop: search the "CRM" for the caller (swap in Salesforce or your CRM later)
flex.CRMContainer.defaultProps.uriCallback = (task) =>
  task ? `https://www.bing.com/search?q=${encodeURIComponent(task.attributes.name || "")}` : "https://www.bing.com";

// Claims calls get a heads-up before accepting
flex.Actions.addListener("beforeAcceptTask", (payload, abortFunction) => {
  if (payload.task.attributes.skillsNeeded === "claims" &&
      !window.confirm("Claims call: open the claim in the CRM after accepting. Accept?")) {
    abortFunction();
  }
});
```
Then ship it:

```bash title="Deploy, then release"
twilio flex:plugins:deploy --major --changelog "Northwind screen-pop" --description "CRM panel + claims prompt"
twilio flex:plugins:release --plugin plugin-northwind@1.0.0 --name "Northwind 1" --description "First release"
```
**Refresh flex.twilio.com,** then call in, press 2, and see the prompt. Finally, roll back by re-releasing the previous configuration from the Plugins Dashboard, and refresh again.

:::checklist Checkpoint: plugin
- [ ] The plugin ran locally on localhost:3000
- [ ] After deploy, then release, then refresh, the hosted Flex showed the screen-pop and the claims prompt
- [ ] You rolled back to the previous release and saw the change disappear after a refresh
:::

### Phase 10 (optional): A Function behind the plugin
Deploy Chapter 14's token-validated Function. It returns worker statistics; change it to fetch queue real-time statistics if you like. Then call it from the plugin:

```bash title="Serverless project"
twilio plugins:install @twilio-labs/plugin-serverless
twilio serverless:init northwind-functions --empty
cd northwind-functions && npm install twilio-flex-token-validator
# add functions/worker-stats.js (Chapter 14), then:
twilio serverless:deploy
```
Put the deployed domain in the plugin's `.env` (for example `FLEX_APP_FUNCTIONS_BASE=https://northwind-functions-1234-dev.twil.io`). Remember that `.env` values ship to the browser, so put only URLs there, never secrets.

### Phase 11: Supervision, metrics and events
1. **Teams view:** while on a call, look at yourself in Teams, and at the bots' Activities.
2. **Real-time Queues view:** add the Sales, Support and Spanish queues, set an SLA threshold of 30 s, then place two calls and watch Waiting, Longest Wait and SLA change.
3. **Statistics from the API**, as a backend wallboard would read them:

```python title="phase11_stats.py"
from lab_common import *

for q in ws.task_queues.list():
    s = ws.task_queues(q.sid).cumulative_statistics().fetch(minutes=240, split_by_wait_time="30")
    below = s.split_by_wait_time["30"]["below"]["reservations_accepted"] if s.split_by_wait_time else 0
    print(f"{q.friendly_name:9} entered={s.tasks_entered} accepted={s.reservations_accepted} "
          f"canceled={s.tasks_canceled} answered<30s={below} avg_accept={s.avg_task_acceptance_time}s")
```
4. **Stream TaskRouter events:** create an Event Streams webhook sink (for example to webhook.site), and subscribe to `com.twilio.taskrouter.reservation.created`, `…reservation.timeout`, `…task.canceled` and `…workflow.timeout`. Rerun the `missed` drill, and watch the timeout event arrive.
5. **Size the real thing:** put Northwind's volumes into the **Erlang C calculator** in Chapter 15:
   - 1,800 calls per 30 minutes
   - 360 s AHT
   - 80% within 30 s
   - 30% shrinkage

   That gives 360 Erlangs of traffic, needing **371 agents** answering (81.9% within 30 s), or **530 to schedule**. That's far more than the 240 in the brief, which is a finding for the design doc.

:::checklist Checkpoint: operations
- [ ] Real-time Queues showed your test calls, with a 30 s SLA threshold
- [ ] The stats script printed entered, accepted and canceled counts per queue
- [ ] An Event Streams sink received `reservation.timeout` during a drill
- [ ] The Erlang C estimate for Northwind is recorded, with its assumptions
:::

:::nugget The capstone's real finding: 240 agents isn't enough
Northwind's brief says 240 agents, but 1,800 calls per half hour at 6 minutes AHT is about 360 Erlangs of traffic. At 80/30 that needs 371 agents answering, and 530 scheduled with 30% shrinkage. Bringing that up in week 2, backed by the arithmetic, is worth more than any plugin. Recheck the volume figure with the customer first, because it may be a site-level number.
:::

### Phase 12: Write the design doc, run the go-live drills, clean up
**Discovery questions to confirm with the customer:**
1. Channels and volumes per interval, AHT, and seasonality
2. Agents, sites, languages, skills and blending policy
3. Routing rules (VIP, known agent, overflow, after hours in UTC)
4. Current state (ACD/IVR, any Flex UI version, plugins, messaging stack, SSO)
5. Integrations (CRM, WFM, warehouse)
6. Compliance (PCI, HIPAA, recording)
7. KPI definitions (how *they* measure SLA)

**Design doc sections:** fill each from what you built:
1. Context, volumes and staffing math (Phases 0 and 11)
2. Accounts and pricing plan per environment (Phase 1)
3. Identity: SSO claims and who owns each attribute (Phase 2)
4. TaskRouter: Activities, channels and capacity, queues and expressions, Workflow JSON (Phases 2–6, 8)
5. Front door: Studio flows, Send to Flex attributes and timeouts (Phase 7)
6. Channels: voice, SMS, webchat, plus email if needed (Phases 7–8)
7. UI: plugins and the release process (Phase 9)
8. Back end: Functions and secrets (Phase 10)
9. Reporting and events (Phase 11)
10. Operations: network tests, browser and VDI support, escalation path
11. Compliance (PCI with Agent-assisted Pay)
12. Rollout plan, risks and open items (the staffing gap)

**Go-live drills:** repeat drills 3–6 in staging with real agents. Route one task to every queue (so none sits unused for 30 days), and test a warm transfer to each.

**Clean up:**

```python title="phase12_cleanup.py"
from lab_common import *

for w in ws.workers.list():
    if w.friendly_name.startswith("bot-"):
        ws.workers(w.sid).update(activity_sid=activity("Offline").sid)
        ws.workers(w.sid).delete()
        print("deleted", w.friendly_name)
```

:::checklist Checkpoint: hand-off
- [ ] The design doc covers all 12 sections, backed by configuration you built
- [ ] The staffing gap (530 scheduled vs 240) is in the risks section, with its assumptions
- [ ] Bot workers are deleted, and the IVR is either restored or clearly labelled as the lab version
:::

---

