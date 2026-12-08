---
id: flex
storage: flex
order: 2
icon: 🎧
short: Flex & TaskRouter
hero: Flex &amp; TaskRouter,<br>end to end
blurb: How Twilio's programmable contact center gets every call, chat and email to the right agent: TaskRouter expressions and workflows, plugins, Flex Conversations, supervision, analytics and go-live. Built from about 200 Twilio docs pages.
search_hints: reservation|skip_if|45306
---
# Flex & TaskRouter: the onboarding book

Built 2026-12-08 from Twilio's Flex and TaskRouter documentation (twilio.com/docs/flex and /docs/taskrouter): the Flex onboarding guide, admin and developer guides, the TaskRouter API reference, release and end-of-life notes, and the Help Center. It has the same structure as the Programmable Messaging booklet.

**How to use it**
- Work through one chapter at a time. Each chapter has knowledge nuggets, code, gotchas and a self-check. Each part ends with a quiz, and there's a final exam.
- Two interactive tools: a **TaskRouter expression tester** (Chapter 5) and an **Erlang C staffing calculator** (Chapter 15). **Find it in the Console** cards show where each feature lives, according to the docs.
- ⚠️ **CONFLICT** marks places where Twilio's docs disagree. Appendix C lists all of them.
- **Dates matter here.** Flex UI versions, messaging stacks and SSO all have end-of-life dates, and several have passed. Appendix B has the timeline as of December 2026.
- Code follows the docs. Where the docs' search index stripped JSX from React samples, it has been restored and marked. Check against the current Flex UI API reference before shipping.

---

## Contents

**Part I: Foundations**
1. What Flex is
2. How a contact reaches an agent
3. Accounts, pricing, roles and SSO

**Part II: TaskRouter, the routing engine**

4. The TaskRouter object model
5. Expression syntax
6. Workflows: filters, targets and escalation
7. Lifecycles, reservations and assignment
8. Multitasking, capacity and presence

**Part III: Build**

9. Voice in Flex
10. Flex Conversations: SMS, WhatsApp, chat and email
11. Studio and Send to Flex
12. Plugins: create, deploy, release
13. Customizing the Flex UI
14. Functions, configuration and environments

**Part IV: Operate**

15. Real-time supervision and metrics
16. Historical analytics with Flex Insights
17. Events, troubleshooting and requirements
18. Security, compliance and go-live

**Part V: Capstone**

19. Capstone: route your first task in 30 minutes

**Quizzes:** a 5-question review after each of Parts I–IV, plus a 12-question final exam. They mix multiple choice, select-all-that-apply and fill-in-the-blank questions.

Appendix A: Numbers cheat sheet · Appendix B: Versions and end-of-life timeline · Appendix C: Conflicts in the docs · Appendix D: Source index

---

# Part I: Foundations

## Chapter 1: What Flex is

**Why it matters:** customers buy Flex because almost every layer can be changed. Your job in an onboarding is to know which layer to change for each requirement, and which Twilio product sits underneath it.

### 1.1 The definition
- Flex is Twilio's "cloud-based engagement center for sales and service": a **programmable contact center**.
- It gives agents one interface across channels: voice, SMS, WhatsApp, web chat, email and Messenger.
- **Nearly every layer can be customized:** the call flow before an agent picks up, routing and queues, agent skills and capacity, and the UI layout and behavior.
- **Two halves:**
  - **The backend** runs in Twilio's cloud.
  - **The frontend** is a React app, hosted by Twilio at `flex.twilio.com` or self-hosted. Self-hosted UIs still depend on Twilio's backend.

### 1.2 What it's built from
Flex is a set of Twilio products wired together. Knowing which product does what is the most useful mental model in this book.

| Twilio product | Job inside Flex |
|---|---|
| **TaskRouter** | The ACD (automatic call distributor): routes every contact to an agent. One Workspace per Flex account; every Flex user is a TaskRouter **Worker**. |
| **Programmable Voice + Voice JS SDK** | Browser calling over WebRTC. Every Flex call is a **conference** (2–250 participants). |
| **Conversations + Interactions API** | All messaging in Flex UI 2.x: SMS/MMS, WhatsApp, chat, email, Messenger. |
| **Studio** | The front door for inbound calls and messages (IVR, bots). Its **Send to Flex** widget hands contacts to TaskRouter. |
| **Functions & Assets** | Serverless Node.js for custom logic; plugins deployed with the CLI are stored as Assets. |
| **Sync** | Real-time state for the UI (for example hold state). |
| **Others** | Agent-assisted Pay, Voice Insights, SIP Trunking/BYOC, Media Streams. |

:::nugget Flex is TaskRouter with a UI on top
Almost every routing question ("why didn't this call reach Maria?") is really a TaskRouter question: her Worker attributes, her Activity, her channel capacity, and the Workflow and queue expressions. Learn TaskRouter (Part II) and most Flex troubleshooting becomes straightforward.
:::

### 1.3 The glossary: Flex terms vs contact-center terms

| Flex term | Contact-center term | Meaning |
|---|---|---|
| Task | Call / chat / contact | One customer inquiry an agent sees through to the end |
| TaskRouter | ACD | Directs each contact to a suitable agent |
| TaskQueue | Queue | Where contacts wait |
| Skills | Skills | Agent capabilities, such as sales or Spanish |
| Worker | Agent | A person who handles tasks |
| Workflow | Routing rules | Decides which queue a contact goes to, and escalation |
| Activity | Agent state | Available, Break, Offline… |
| Reservation | Offer / ring | A task offered to one specific agent |
| Channel | Channel | Voice, SMS, chat, WhatsApp, email |

### 1.4 The Flex UI and the Console are different places
- **Flex UI** (flex.twilio.com): where agents, supervisors and admins work. Its views:
  - **Agent Desktop**
  - **Teams** (live agent monitoring, up to 200 agents shown)
  - **Real-time Queues** (refreshes every 1–3 s)
  - **Insights** (paid plans)
  - **Admin**
- **Twilio Console**, Flex section: where you manage TaskRouter (queues, workflows), channels, Flex UI versions, pricing, SSO and users. **New queues are created in the Console, not in the Flex UI.**

### 1.5 Where Flex is today (December 2026)
- **Flex UI 2.x is the only supported line.** Flex UI 1.x reached end-of-life on **June 30, 2024**. The current minor is **2.19.x** (released Dec 3, 2026).
- **All messaging runs on Flex Conversations.** Programmable Chat for Flex (the 1.x messaging stack, with Flex Flows and Proxy) reached end-of-life on **June 1, 2026**.
- **Webchat 3.x is current.** Webchat 2.x is unsupported.
- Plenty of docs pages still describe 1.x. Treat them as history unless you're migrating someone.

:::nugget The first discovery question is "which Flex UI version?"
Before anything else, check the Flex UI version and the messaging stack. A customer on an out-of-date 2.x minor has no SLA for version-related issues. One still on legacy messaging is past end-of-life. Both change the whole plan.
:::

:::quiz
Q: A customer asks which Twilio product does the routing in Flex. What do you say?
A: TaskRouter. It's Flex's ACD: tasks enter a Workflow, get matched to a TaskQueue, and are offered to eligible Workers through Reservations. Every Flex user is a TaskRouter Worker.
Q: Where do you create a new queue: in the Flex UI or in the Twilio Console?
A: In the Console (Flex/TaskRouter section), or through the TaskRouter API. The Flex UI is for agents, supervisors and admin views. It doesn't create queues.
Q: Why does every Flex voice call involve a conference?
A: Flex builds voice on Programmable Voice conferences, so holds, transfers, supervisor monitoring and coaching are just participants joining or changing state. A conference holds 2–250 participants.
:::

---

## Chapter 2: How a contact reaches an agent

**Why it matters:** this path is the backbone of every Flex design, demo and troubleshooting call. Learn it well enough to draw it from memory.

### 2.1 The voice path
```text title="Inbound call → agent"
Caller dials your Twilio number
   │  "A Call Comes In" → Studio Flow (default: "Voice IVR")
   ▼
Studio: Say / Gather / Split widgets (menus, data dips)
   │  Send to Flex widget: Workflow + Task Channel + attributes
   ▼
TaskRouter creates a Task (pending) → Workflow filters → TaskQueue
   │  finds an Available Worker with capacity → Reservation (offer)
   ▼
Flex UI rings the agent → agent accepts → caller and agent bridged in a conference
   │  call ends → task goes to wrap-up → agent clicks Complete
   ▼
Task completed (and reported in Insights)
```

1. **The number** points its "A Call Comes In" setting at a Studio Flow.
2. **Studio** runs the IVR. Each call is one Execution, with data available through Liquid (`{{trigger.call.From}}`).
3. **Send to Flex** enqueues the call into a TaskRouter Workflow and plays hold music. The default Workflow is **"Assign to Anyone"**.
4. **TaskRouter** creates the Task. The Workflow evaluates its attributes; the first matching filter sends it to a TaskQueue (default **"Everyone"**).
5. **Matching:** TaskRouter looks for Workers in that queue who are in an **Available** Activity with capacity on the task's channel. By default it picks the one who has waited longest since their last assignment.
6. **A Reservation** offers the task to that Worker, and Flex rings them.
7. **Accept, talk, wrap up, complete.**

### 2.2 The messaging path (Flex Conversations)
1. A customer texts a number (or messages on WhatsApp or web chat). Its **Conversations Address** auto-creates a Conversation and triggers a Studio Flow ("Messaging Flow" or "Chat Flow").
2. **Send to Flex** calls the **Interactions API**, which creates an Interaction and a TaskRouter Task.
3. From there it's the same as voice: Workflow, queue, Reservation, agent.

### 2.3 What a new Flex account comes with

| Object | Default |
|---|---|
| TaskRouter Workspace | "Flex Task Assignment" |
| Workflow | "Assign to Anyone" |
| TaskQueue | "Everyone" |
| Studio Flows | Voice IVR, Messaging Flow, Webchat Flow |
| Activities | Offline, Available, Unavailable, Break |
| Timeout / default / logout Activity | Offline |
| Task Channels | default, voice, chat, sms, video |

### Gotchas
- **Studio changes aren't live until you click Publish.** Saved drafts do nothing.
- **Editing the default Studio flows changes how *all* inbound traffic reaches Flex.**
- **An agent in wrap-up can't receive new calls,** but can still receive SMS tasks.
- **Rejected or missed calls stay in the queue** and get offered to someone else.
- **Skill names can't contain spaces.**
- **No agents online?** The caller waits until the task's timeout, and you pay for the phone call all that time. Plan for it (Chapter 7).

:::nugget Customers will change the IVR first
The default IVR has no menu. Nearly every customer's first change is a Gather plus a Split widget feeding two or more Send to Flex widgets, each tagging the task with a different skill. That's the onboarding guide's own exercise, and a good first one to try in a trial.
:::

:::console Where Flex lives in the Console
- **Create or open Flex:** **Flex → Overview**.
- **Routing:** **TaskRouter** (or search with "Jump to") → **Workspaces → Flex Task Assignment**. From there: **Tasks**, **TaskQueues**, **Workflows**, **Workers**, **Activities** and **Task Channels**.
- **Front door:** **Studio → Flows**, with the **Voice IVR**, **Messaging Flow** and **Webchat Flow** defaults.
- **Which flow a number uses:** **Phone Numbers → Manage → Active numbers** → the number → **Voice Configuration → A call comes in** (and the messaging configuration).
- **What to look at:** the default "Everyone" queue and "Assign to Anyone" workflow, and a recent task's attributes and assignment status. Completed tasks are deleted after 5 minutes.
- **Hands-on (Flex trial):** call or text your Flex number, then handle it in the Flex UI.
:::

:::quiz
Q: Which Studio widget hands a call or message off to TaskRouter?
A: Send to Flex. It needs a Workflow and a Task Channel, and can set priority, timeout and task attributes. For voice it enqueues the call with hold music; for messaging it creates an Interaction.
Q: You edited the Voice IVR flow, but callers hear the old menu. What's the most likely reason?
A: The flow wasn't published. Studio only runs the published revision.
Q: Which default Workflow and TaskQueue does a new Flex account route to?
A: Workflow "Assign to Anyone" and TaskQueue "Everyone", in the Workspace "Flex Task Assignment".
:::

---

## Chapter 3: Accounts, pricing, roles and SSO

**Why it matters:** these decisions are hard or impossible to undo. Pricing plans can't be switched, and SSO determines who gets billed.

### 3.1 Two ways to get Flex
1. **A dedicated Flex account.** Created from the Flex Overview page as a new account (project) with its own billing. It always starts in **trial** (about $14.50 of credit), with a US number for voice and SMS.
2. **Add Flex to an existing account** (public beta, so no SLA). It can use the account's numbers and resources, is billed **User + Usage**, and has no free trial on that path.

**One Flex instance per account.** A Flex account has exactly one TaskRouter Workspace; you can't have more.

⚠️ **CONFLICT:** older Help Center articles say Flex can't run in a subaccount. Newer ones allow it, as long as Flex isn't enabled on the parent, and only on User + Usage pricing.

### 3.2 Pricing models

| Plan | Price | Billed on |
|---|---|---|
| **Named User** | $150 per user per month | The highest number of provisioned users in the month (no proration) |
| **Active User Hour** | $1 per active user hour | Time in any Activity except the Logout Activity (default "Offline") |
| **User + Usage** | $35 per monthly active user | Anyone who logs in that month; all Twilio products billed at usage rates |

- Named User and Active User Hour come with **5,000 free Active User Hours** after upgrading. They're forfeited once you choose a plan.
- **You can't switch between plans.** Changing means a new project.
- **On Active User Hour, deleting the Logout Activity bills users continuously.** The offline threshold defaults to 30 seconds.

:::nugget Pricing is decided before go-live
Named User suits full-time agents. Active User Hour suits part-time, seasonal or bursty staffing, and Twilio recommends it for dev and staging accounts. Because plans can't be switched, model the agent roster *before* the customer clicks upgrade.
:::

### 3.3 Roles

| Role | Can use |
|---|---|
| **Agent** | Agent Desktop and Dialpad |
| **Supervisor** | Agent Desktop, Teams, Real-time Queues, Dialpad |
| **Admin** | Everything, including Flex Admin, dashboards and configuration |
| **Read-only admin** | View-only. Given automatically to Console users with the Support role; can't be assigned through SSO |

- **Flex Insights adds its own roles** on top, such as `wfo.full_access`, `wfo.team_leader` and `wfo.quality_manager`.
- **Console users** (owner, administrator, developer) open Flex as **admins**.
- **Agents and supervisors are added through SSO only.**
- **Workers are created on first login.**

### 3.4 SSO
- **Protocol:** any SAML 2.0 identity provider. Twilio has guides for Okta, Entra ID (Azure), Google, Salesforce and Auth0.
- **Enhanced SSO** (OAuth 2.0 based) applies to Flex UI 2.5+ on new setups. Migrating to it, self-hosting with it, or using a custom domain needs 2.7+.
- **Legacy SSO** (set up before Jan 29, 2024, or UI ≤ 2.4) had to migrate by **March 31, 2026**. Customers still on it are past the deadline.
- **Required claims:** a unique ID, `roles` (agent, supervisor or admin), `full_name` and `email`.
- **Typed attributes** use a `name.type` suffix, for example `channel.voice.capacity`. A type mismatch returns a 400 and the Worker isn't updated.

```text title="Example SAML attribute claims"
roles               = agent
full_name           = Maria Lopez
email               = maria.lopez@example.com
routing.skills      = ["sales","spanish"]      (sent as a typed array attribute)
channel.chat.capacity = 3                      (typed integer)
team_member         = West Coast Sales         (beta; exactly one team)
```

**SSO gotchas:**
- **The IdP overwrites Worker attributes at every login.** Anything you set in Console or the API is lost unless you leave that attribute out of the IdP's claims.
- **Logging in through both Console and SSO creates two separately billed users,** even with the same email.
- **Users are billed from their first login.**
- To remove an attribute, clear its value. Namespaced (URL-style) claim names don't map.
- If you set `SessionNotOnOrAfter`, make it longer than a shift (8–10 hours), or calls can drop.

:::nugget The IdP owns Worker attributes
Decide early who owns each attribute. If skills live in the IdP (Okta groups → `routing.skills`), never edit them in Console, because they're overwritten at the next login. If supervisors manage skills in Flex, keep skills out of the SAML claims entirely.
:::

:::quiz
Q: A customer picked Named User pricing and now wants Active User Hour for seasonal staff. Can they switch?
A: No. Plans can't be switched once chosen; changing requires a new Flex project. Model staffing before choosing a plan.
Q: A supervisor's skills keep reverting every morning. Why?
A: The IdP sends a skills attribute at every SSO login and overwrites the Worker's attributes. Either manage skills only in the IdP, or remove that attribute from the claims.
Q: How are agents added to Flex?
A: Through SSO. Workers are created on first login. Console users get the admin role; agents and supervisors come in through the IdP with a `roles` claim.
:::

---

## Quiz: Part I review

Five questions on Chapters 1–3.

:::exam
MC: In Flex, which product plays the role of the ACD?
- [ ] Studio
- [x] TaskRouter
- [ ] Sync
- [ ] Conversations
EXPLAIN: TaskRouter routes every contact: Workflow, then TaskQueue, then a Reservation for an eligible Worker. Studio is the IVR front door that hands contacts to TaskRouter.
REF: 1

FILL: The Studio widget that hands a call or message off to TaskRouter is called Send to ___.
ANSWER: Flex
EXPLAIN: Send to Flex needs a Workflow and a Task Channel, and optionally sets priority, timeout (default 3600 s) and task attributes (up to 1024 characters).
REF: 2

MULTI: Which of these come with a new Flex account by default? Select all that apply.
- [x] A Workspace named "Flex Task Assignment"
- [x] A Workflow named "Assign to Anyone"
- [x] A TaskQueue named "Everyone"
- [ ] A Salesforce integration
- [ ] A queue per skill
EXPLAIN: New accounts get one Workspace, the "Assign to Anyone" Workflow, the "Everyone" queue, default Studio flows and the Offline/Available/Unavailable/Break Activities. CRM integrations and skill queues are yours to build.
REF: 2

MC: A customer wants to move from Named User to Active User Hour pricing. What's true?
- [ ] They can switch in Console at the next billing cycle
- [ ] Support can switch it for a fee
- [x] Plans can't be switched; it needs a new Flex project
- [ ] It switches automatically after the trial
EXPLAIN: Flex pricing plans can't be switched once chosen, so model the agent roster before upgrading. Active User Hour suits bursty or part-time staffing and non-production accounts.
REF: 3

MULTI: Which statements about Flex SSO are true? Select all that apply.
- [x] The IdP overwrites Worker attributes at every login
- [x] Logging in through both Console and SSO creates two billed users
- [x] Agents are added through SSO
- [ ] Legacy SSO is supported indefinitely
EXPLAIN: Legacy SSO had to migrate by March 31, 2026. Attributes from the IdP win at every login, duplicate Console and SSO logins are billed twice, and agents arrive through SSO.
REF: 3
:::

---

# Part II: TaskRouter, the routing engine

## Chapter 4: The TaskRouter object model

**Why it matters:** every routing design, and every "why didn't this route?" investigation, is about these eight objects.

### 4.1 The chain
```text title="TaskRouter objects"
Workspace (one per Flex account)
├── Activities         Offline · Available · Break …  (each is available or not)
├── Task Channels      voice · chat · sms · email … (+ per-worker capacity)
├── Workers            attributes JSON, current Activity
├── TaskQueues         target_workers expression → who can work it
├── Workflows          JSON rules: which queue(s), in what order, with what timeout
└── Tasks              attributes JSON, priority, timeout (TTL), channel
      └── Reservations one offer of one Task to one Worker
```

A Task enters a **Workflow**. The Workflow's rules put it in a **TaskQueue**. The queue's eligible **Workers** who are Available and have capacity get a **Reservation**. Accepting the Reservation assigns the Task.

### 4.2 Each object

**Workspace**
- The container. Nothing is shared between Workspaces, and a Flex account has exactly one.
- Settings include the default Activity, the Activity a Worker moves to on reservation timeout (**Offline** by default), an Event Callback URL, and multitasking (on by default; can't be turned off once on).

**Workers**
- One per agent. **Attributes** are JSON, **up to 4096 characters** including whitespace.
- Example from the docs: `{"skills": ["sales"], "languages": ["spanish", "english"], "contact_uri": "client:Bob"}`
- Default maximum: **15,000 Workers** per Workspace.
- `friendly_name` is unique and case-insensitive.
- ⚠️ **No hyphens in attribute values.** They can cause parsing errors.

**Activities**
- An agent's state, each either **available or not**. The available flag **can't be changed** after creation.
- **Maximum 100** per Workspace.
- Only Workers in an available Activity get new Reservations.

**Task Channels and capacity**
- Channels: voice, chat, sms, video, default, plus custom ones (letters, numbers, `_`, `$`; no hyphens).
- Each Worker has a **capacity per channel**. For example, voice 1 and chat 3 means up to three chats at once (Chapter 8).

**TaskQueues**
- **`target_workers`** is the expression deciding which Workers belong to the queue. It defaults to `1==1` (everyone). Changing it resets the queue's Worker statistics.
- Ordering is **FIFO** by default (priority, then age), or **LIFO**. ⚠️ LIFO ignores priority.
- **`max_reserved_workers`** offers one task to several agents at once, first to accept wins. Default 1, maximum 50.
- **Maximum 5,000** queues per Workspace.

**Workflows**
- JSON routing rules (Chapter 6), up to about **1 MB**.
- Reservation timeout defaults to **120 s**, maximum 86,400.
- They carry the assignment callback URLs.
- A Workspace can have several, for example one for voice and one for chat.

**Tasks**
- Attributes JSON (**4096 characters** max).
- Priority from 0 to 2,147,483,647; **higher wins**.
- A **timeout** (TTL): default **86,400 s** (24 h), maximum **1,209,600 s** (2 weeks).
- Up to **25,000 in-flight tasks** per Workspace before you need to contact Twilio.

**Reservations**
- One offer of one task to one Worker. Statuses: pending, accepted, rejected, timeout, canceled, rescinded, wrapping, completed (Chapter 7).

:::nugget Attributes are the routing data
TaskRouter only knows what you put in attributes. Task attributes come from Studio, the API or the Interactions API. Worker attributes come from SSO, Console or the API. If the data a rule needs isn't in an attribute, no expression can route on it. So in design sessions, start with "what's in the task and worker attributes?"
:::

### 4.3 API essentials
Create a task (this is what Send to Flex does for you):

```python title="create_task.py"
import json, os
from twilio.rest import Client

client = Client(os.environ["TWILIO_API_KEY"], os.environ["TWILIO_API_SECRET"],
                os.environ["TWILIO_ACCOUNT_SID"])

task = client.taskrouter.v1.workspaces("WSXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX").tasks.create(
    attributes=json.dumps({"type": "support", "skillsNeeded": ["billing"], "language": "es"}),
    workflow_sid="WWXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    task_channel="chat",
    priority=10,
    timeout=3600,
)
print(task.sid, task.assignment_status)   # WT..., pending
```

Change a Worker's Activity, or create a queue:

```python title="workers_and_queues.py"
ws = client.taskrouter.v1.workspaces("WSXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX")

ws.workers("WKXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX").update(activity_sid="WAXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX")

ws.task_queues.create(
    friendly_name="Spanish Support",
    target_workers="languages HAS 'spanish' AND skills HAS 'support'",
)

# Debugging: which workers match an expression?
for w in ws.workers.list(target_workers_expression="languages HAS 'spanish'"):
    print(w.friendly_name, w.activity_name)
```

### Gotchas
- **`attributes` comes back null in list responses.** Fetch the single resource to see them.
- **Updating a pending task's attributes sends it through the Workflow again.** It keeps its age.
- **Changing status and changing attributes need two separate API requests.**
- **Don't paginate with `page`.** Use `PageSize` (max 1000) and the next-page token.
- **Keep PII out of expressions and attribute names.** Use IDs.

:::quiz
Q: What are the maximum sizes for task and worker attributes?
A: 4096 characters each, whitespace included, so minify the JSON.
Q: A queue's target_workers is `1==1`. Who can work it?
A: Every Worker in the Workspace. `1==1` is always true, and it's the default for new queues.
Q: You list Workers through the API and every attributes field is null. Is the data gone?
A: No. List responses omit attributes. Fetch an individual Worker (or Task) to see them.
:::

---

## Chapter 5: Expression syntax

**Why it matters:** expressions decide which tasks go where and which agents can take them. A single wrong quote or a hyphen stops routing without any error.

### 5.1 The three places expressions run

| Where | Evaluated against | Attribute names |
|---|---|---|
| **TaskQueue `target_workers`** | Each Worker | No prefix: `skills HAS 'sales'` |
| **Workflow filter `expression`** | One Task | No prefix: `type == 'ticket'` |
| **Workflow target `expression`** | One Task against each Worker in the target queue | **Must** use `task.` or `worker.`: `task.language IN worker.languages` |

Target expressions can also use `worker.sid`, `worker.friendly_name`, `worker.activity_name`, `worker.channel.<channel>.*` and `taskrouter.*` time values.

### 5.2 The building blocks
- **Constants:** strings in single or double quotes, numbers (`1`, `3.14`), and unquoted `true`, `false` and `null`.
- **References:** unquoted attribute names, with dots for nesting and `[n]` for array items (`object.array[2]`). **A missing attribute resolves to null.**
- **Comparison operators:** `==` (and `=`), `!=`, `>`, `>=`, `<`, `<=`.
- **Array and text operators:**
  - `HAS` (alias `>-`): the array on the left contains the value.
  - `IN` (alias `<-`): the value on the left is in the array on the right.
  - `NOT IN`
  - `CONTAINS`: the string on the left contains the string on the right.
- **Logic:** `AND` and `OR`, with parentheses for grouping.

```text title="Examples straight from the docs"
1 == 1
customer_value == 'Gold' AND type == 'ticket'
(skills HAS 'support') AND (languages HAS 'english')
language IN ["en", "es"]
(language == "en" OR language == "fr") AND skill_rating >= 5.1
task.required_language IN worker.spoken_languages
worker.channel.chat.assigned_tasks <= 1
taskrouter.dayOfWeek IN ['Sat', 'Sun']
```

### 5.3 The rules that catch people out
- **Hyphens are not supported in expressions**, even though some of Twilio's own sample attributes use them (`customer-value`). Use underscores.
- **Comparison operators on arrays are always false:** `skills == 'sales'` is false when `skills` is `["sales"]`. Use `HAS`.
- **Array operators on two single values are always false.**
- **Avoid comparing different types.** The docs suggest a numeric string such as `"6"` matches `> 5`, but also say to avoid relying on it.
- **Undocumented, so be careful:**
  - **Keyword case.** Docs mostly write `HAS`, `IN`, `AND` in uppercase, but one example uses lowercase `in`. Use uppercase.
  - **String value case.** Every example matches case exactly. Assume `'Gold'` ≠ `'gold'`.
  - **AND/OR precedence.** Not stated, so always use parentheses when you mix them.

**Try it.** Pick an example or write your own. The tester follows the documented rules, and warns you when a result depends on something the docs don't specify:

:::widget taskrouter-expression
:::

:::nugget Use TaskRouter's own matching to debug
The API can evaluate expressions for you. List Workers with `TargetWorkersExpression` to see who matches. List TaskQueues with `EvaluateWorkerAttributes` to see which queues a worker would join. List Tasks with `EvaluateTaskAttributes` to find matching tasks. When a routing rule "doesn't work", run these before reading the Workflow JSON line by line.
:::

:::nugget Missing attributes are null, not an error
A typo in an attribute name (`skill` instead of `skills`) doesn't raise an error. It resolves to null and the condition is quietly false. Most "nobody gets these calls" tickets come from a misspelled attribute or a value with the wrong case.
:::

:::quiz
Q: Worker attributes are `{"skills": ["sales"]}`. Does `skills == 'sales'` match? What should it be?
A: No. Comparison operators on arrays are always false. Use `skills HAS 'sales'`.
Q: Why does `task.language IN worker.languages` work in a workflow target but not in a TaskQueue's target_workers?
A: Target expressions compare a task with workers and need the `task.` and `worker.` prefixes. A queue's target_workers is evaluated against workers only, with plain attribute names (`languages HAS 'spanish'`).
Q: A filter expression is `customer-tier == 'gold'`. What's wrong?
A: Hyphens aren't supported in TaskRouter expressions. Rename the attribute (for example `customer_tier`) on the task and in the expression.
:::

:::console Queues and worker attributes
- **Queues:** **TaskRouter → Workspaces → Flex Task Assignment → TaskQueues**, then **+** to create one. Each queue has a **Queue Expression** (its `target_workers`), plus **Max Reserved Workers** and **Task Order**.
- **Worker attributes:** **Workers** → select a worker → **Attributes** (JSON). Flex keeps skills in `routing.skills`. Editing replaces the whole JSON, so keep the existing keys.
- **Skills in the Flex UI:** admins define skills in Flex, and supervisors assign them to agents from the **Teams** view.
- **Hands-on:** try queue expressions in the expression tester above, including the case and array gotchas, before saving them in the Console.
:::

---

## Chapter 6: Workflows: filters, targets and escalation

**Why it matters:** the Workflow is where business routing rules live: VIP handling, language, overflow, after-hours and preferred agents.

### 6.1 The shape
```json title="Workflow configuration skeleton (from the docs)"
{
  "task_routing": {
    "filters": [
      {
        "filter_friendly_name": "<friendly name>",
        "expression": "<condition on task attributes>",
        "targets": [
          { "queue": "<task queue sid>", "priority": 10, "timeout": 300, "expression": "<task. vs worker. condition>" },
          { "queue": "<overflow queue sid>" }
        ]
      }
    ],
    "default_filter": { "queue": "<default task queue sid>" }
  }
}
```

### 6.2 How it's evaluated
1. **Filters are checked top to bottom, and only the first match is used.** It works like a switch statement, so order filters from most specific to most general.
2. Inside the matching filter, the task tries **targets in order**. Each target names a queue and can set:
   - **`priority`**: overrides the task's priority from that step on
   - **`timeout`**: seconds before moving to the next target
   - **`expression`**: narrows which workers in that queue qualify
   - **`order_by`**: which eligible worker goes first
   - **`skip_if`**: skip this target immediately under a condition
   - **`known_worker_sid`** or **`known_worker_friendly_name`**: a specific agent
3. **Timeouts count from the task's age, not from when the task reached this step.** If a target's timeout is 300 and the task is already 290 s old, it moves on in about 10 s.
4. If the last target times out and there's nothing after it, **the task is canceled.**
5. **`default_filter`** catches tasks that matched no filter. It has no timeout.

⚠️ **The subtle rule:**
- A task that **matched** a filter and **timed out** of its targets never falls through to `default_filter`. It's canceled instead.
- A task whose targets were **skipped** (`skip_if`) does still qualify for the default filter.

### 6.3 A complete example (from the docs)
```json title="Gold tickets with a language preference, then overflow"
{
  "task_routing": {
    "filters": [
      {
        "filter_friendly_name": "Bronze and Silver Tickets",
        "expression": "type == 'ticket' AND customer_value IN ['Silver', 'Bronze']",
        "targets": [ { "queue": "WQbbb" } ]
      },
      {
        "filter_friendly_name": "Gold Tickets",
        "expression": "type == 'ticket' AND customer_value == 'Gold'",
        "targets": [
          { "queue": "WQbbb", "priority": "10", "timeout": 300,
            "expression": "task.required_language IN worker.spoken_languages" },
          { "queue": "WQccc" }
        ]
      },
      {
        "filter_friendly_name": "Leads",
        "expression": "type == 'lead'",
        "targets": [ { "queue": "WQaaa", "priority": 1 } ]
      }
    ],
    "default_filter": { "queue": "WQccc" }
  }
}
```
How a Gold ticket in Spanish moves through this:
1. It first waits up to 300 s, at priority 10, for a queue `WQbbb` agent who speaks Spanish.
2. After that it goes to `WQccc` and can be taken by anyone there.

### 6.4 Escalation patterns

**Skip a step when nobody's there.** `skip_if` uses `workers.available`, `workers.unavailable` or `workers.WAxxx` (the count of Workers in a given Activity). It's only checked if a reservation can't be made straight away.

```json title="Skip the specialist queue when no specialists are free"
{ "queue": "WQspecialists",
  "expression": "task.subSection == worker.specializedSubField",
  "order_by": "worker.english_level ASC",
  "priority": "1",
  "skip_if": "workers.available == 0" }
```

**Preferred or known agent.** Use `known_worker_sid` (or `known_worker_friendly_name`), never both, pointing at a task attribute:

```json title="Try the customer's own adviser for 10 seconds first"
{ "queue": "WQadvisers", "priority": "100", "timeout": "10",
  "known_worker_sid": "task.agent_sid" }
```
- This is recommended over `worker.sid == task.agent_sid` for performance.
- If that worker isn't in the queue, you get error **40152**.
- Set `"agent_sid": null` on tasks with no adviser, and guard the filter (for example `agent_sid != null`). Otherwise those tasks wait out the full timeout in that step.

**Ordering workers.** `order_by` takes **integer** worker attributes with ASC or DESC (for example `worker.english_level DESC`). Non-integer attributes are ignored. The final tiebreak is whoever has waited longest since their last assignment.

**Time of day.** Use `taskrouter.currentTime` (HHMM), `taskrouter.currentHour`, `taskrouter.currentMin` and `taskrouter.dayOfWeek` (Mon…Sun). **They're all in UTC.**

```text title="Business hours, in UTC"
taskrouter.dayOfWeek IN ['Mon','Tue','Wed','Thu','Fri'] AND taskrouter.currentTime > 1300 AND taskrouter.currentTime < 2200
```

:::nugget Timeouts count from the task's age
Target timeouts are measured against the task's **age**, not time spent in the current step. A 300-second target followed by a 600-second target means "the first 5 minutes, then until 10 minutes", not "5 minutes, then 10 more". Most escalation timing bugs come from this.
:::

:::nugget Always keep a catch-all path
A task that matched a filter and timed out of its last target is canceled. It does **not** fall through to `default_filter`. End every filter with a final, timeout-free catch-all target (for example a general queue), unless dropping the contact is genuinely what you want.
:::

### 6.5 Changing a live Workflow
- Updates are validated, and **all referenced queues must exist**. If the update is invalid, the old Workflow stays active.
- **Pending tasks keep the old rules.** Only new tasks use the new ones, unless `ReEvaluateTasks` is set.
- Use **ETag / If-Match** headers so two admins don't overwrite each other.

:::quiz
Q: Two filters both match a task. Which one is used?
A: The first one in the list. Filters are evaluated top to bottom and only the first match is used, so put specific filters above general ones.
Q: A task matched the "VIP" filter, timed out of both targets, and was canceled instead of reaching the default queue. Why?
A: A task that matched a filter and timed out never falls through to `default_filter`. Add a final catch-all target with no timeout in the VIP filter.
Q: After-hours routing works in testing but switches over at the wrong time in production. Likely cause?
A: The `taskrouter.currentTime` and `currentHour` values are in UTC. Convert the business hours to UTC, and remember daylight saving changes.
:::

:::console Workflows and the IVR
- **Workflows:** **TaskRouter → Workspaces → Flex Task Assignment → Workflows**. Open one (for example **Assign to Anyone**) and use **Add a filter**. Each filter has a matching expression and ordered **routing steps**, each with a queue, a timeout and priority. There's also the **Default Queue**.
- **IVR:** **Studio → Flows → Voice IVR**. The **Send to Flex** widget sets the Workflow, the Channel and the task **Attributes** JSON. **Publish** before testing.
- **What to look at:** whether every filter ends with a step that has no timeout (a catch-all), and which attributes Send to Flex sends. Those attributes are the only data the Workflow can route on.
:::

---

## Chapter 7: Lifecycles, reservations and assignment

**Why it matters:** this is where tasks disappear, ring forever, or come back to the same agent, so it's where the support tickets are.

### 7.1 Task states
```text title="Task lifecycle"
pending ──(reservation created)──▶ reserved ──(accepted)──▶ assigned ──▶ wrapping ──▶ completed
   ▲                                  │
   └───(rejected / timed out)─────────┘
pending or reserved ──(API, TTL expired, end of workflow, 1,000 offers)──▶ canceled
```
- **pending:** waiting for a match.
- **reserved:** offered to a Worker (or several, with multi-reservation).
- **assigned:** accepted. ⚠️ An assigned task is **deleted if not completed within 24 hours.**
- **wrapping:** after-contact work. In multitasking, the end of a conference-accepted call moves the task here automatically. Wrapping tasks must be completed through the API (Flex's Complete button does this).
- **completed / canceled:** both are deleted **5 minutes** later.
- **Canceled** can come from the API, the TTL expiring, the task falling off the last Workflow target, or **1,000** offers without an accept. ⚠️ Older docs said 10.

### 7.2 Reservation states
- **pending:** the agent is being offered the task.
- **accepted**, then **wrapping** (Flex), then **completed**.
- **rejected:** the agent declined, and the task goes back to pending.
- **timeout:** no answer within the reservation timeout (default **120 s**). The Worker is moved to the **Timeout Activity** (Offline by default).
- **canceled:** the task was canceled, or the assignment callback failed.
- **rescinded:** another agent accepted first (with `max_reserved_workers` above 1).

:::nugget Missed calls make agents Offline
When an agent misses a reservation, TaskRouter moves them to the Workspace's Timeout Activity, which is **Offline** by default. Agents who step away without changing status miss one call and then disappear from routing. That's deliberate, but supervisors find it confusing, so explain it during training.
:::

### 7.3 Assignment callbacks (outside Flex, or custom routing)
Flex handles reservations in the browser. In custom TaskRouter apps, the Workflow's **AssignmentCallbackUrl** gets a POST for each reservation, and you reply with an instruction.

- Parameters include `TaskSid`, `ReservationSid`, `WorkerSid`, `TaskAttributes`, `WorkerAttributes`, `TaskAge` and `TaskPriority`.
- **Reply within 5 seconds** with HTTP 200 and `Content-Type: application/json`. Otherwise the fallback URL is called, and if that also fails the reservation is **canceled**.
- An empty 200 means "I'll accept or reject later through the API".

```json title="Assignment instructions"
{"instruction": "accept"}

{"instruction": "reject", "activity_sid": "WAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}

{"instruction": "dequeue", "from": "+18001231234",
 "post_work_activity_sid": "WAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}

{"instruction": "call", "to": "client:joey", "from": "+15558675309",
 "url": "https://example.com/agent_answer"}

{"instruction": "redirect", "call_sid": "CAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
 "url": "https://example.com/assignment_redirect"}
```

- **conference** is the recommended voice instruction "in almost all cases". It calls the Worker, puts both parties in a conference named after the TaskSid, and only accepts if all of that succeeds.
- **dequeue** only works for calls queued with `<Enqueue>`.
- **reject** with an unavailable `activity_sid` stops the task being offered straight back to the same agent.

```js title="conference instruction (Node)"
await client.taskrouter.v1.workspaces("WSxxx").tasks("WTxxx").reservations("WRxxx").update({
  instruction: "conference",
  from: "+18001231234",
  statusCallback: "https://www.example.com/ConferenceEvents",
  conferenceStatusCallbackEvent: ["start", "end", "join", "leave", "mute", "hold"],
});
```

### 7.4 Callers waiting when no one is available
- With Send to Flex and no agents online, a call can wait until the **task TTL**, and **you pay for the phone call the whole time**.
- Listen for `task.canceled` (Event Streams or the event callback) and redirect the call to voicemail or a message.
- Or set a sensible timeout in Send to Flex. It defaults to 3600 s, and the maximum is 2 weeks.

:::quiz
Q: An agent misses a call and then gets no more calls. What happened?
A: The reservation timed out and TaskRouter moved them to the Timeout Activity, which is Offline by default. They need to set themselves back to Available, or you can change the Workspace's Timeout Activity.
Q: Your assignment callback takes 8 seconds to respond. What happens?
A: The instruction is ignored after 5 seconds and the fallback URL is called. If that also fails, the reservation is canceled. Respond quickly and do slow work asynchronously.
Q: A task was accepted but never completed. What happens to it?
A: Assigned tasks are deleted after 24 hours if they aren't completed. Make sure wrap-up always ends in Complete, through the Flex UI or the API.
:::

---

## Chapter 8: Multitasking, capacity and presence

### 8.1 How multitasking works
- **Multitasking is on by default and can't be turned off** once a Workspace uses it.
- Each Worker has a **WorkerChannel** per channel:
  - **`capacity`**: maximum concurrent tasks. 0 means no new reservations on that channel.
  - **`available`**: pauses one channel without changing its capacity.
  - Read-only fields: `assigned_tasks`, `available_capacity_percentage` (0–100) and `configured_capacity`.
- **Accepting a task uses 1 capacity; completing it frees 1.**
- **Flex voice is always one call at a time per agent**, even with multitasking.
- **In multitasking, accepting a task doesn't change the agent's Activity.** Agents stay "Available" and capacity controls the load. ⚠️ Moving a multitasking agent to Busy stops *all* new work on every channel.

```text title="Typical capacity set-ups"
Phones only:      voice 1
Blended agent:    voice 1, chat 2, sms 2      (Flex won't ring a call while chats are open if you use the expressions below)
Digital-only:     chat 4, sms 4, email 3
```

### 8.2 Routing on capacity
Target expressions can use channel facts:

```text title="Channel-aware expressions (from the docs)"
worker.channel.voice.assigned_tasks == 0               (not already on a call)
worker.channel.voice.available_capacity_percentage == 100
worker.channel.chat.assigned_tasks <= 1                (at most one open chat)
worker.channel.chat.available_capacity_percentage <= 50
```
- `assigned_tasks` counts accepted tasks only.
- `available_capacity_percentage` counts pending, accepted and wrapping reservations.

⚠️ **CONFLICT:** the explanation under the docs' `<= 50` example describes the opposite of what the field measures. Test your expression; don't rely on that page's explanation.

### 8.3 Presence and Activities
- Keep Activities few and meaningful, for example Available, Break, Lunch, Training and Offline. You can have at most 100.
- **Offline is special** on Active User Hour pricing: it's the Logout Activity, and the only one that isn't billed.
- Use `skip_if` with `workers.WAxxx` counts (Chapter 6) to route around queues that are empty right now.

:::nugget Capacity is how you blend channels
A blended agent with `voice: 1, chat: 2` can hold two chats. The routing rule decides whether a call can also ring them: add `worker.channel.chat.assigned_tasks == 0` to the voice target if callers should only reach agents with no open chats. Write down the blending policy in the design doc. It's a business decision, not a technical one.
:::

:::quiz
Q: A multitasking agent sets their Activity to "Busy" while finishing a chat. What happens to their other channels?
A: Nothing new reaches them on any channel, because Busy is unavailable. In multitasking, agents should stay Available and use channel capacity, or the per-channel `available` flag, to control load.
Q: How many simultaneous Flex voice calls can an agent handle?
A: One. Flex voice is one call at a time, even with multitasking. Capacity above 1 applies to digital channels.
Q: Which attribute shows how many accepted chats a worker has?
A: `worker.channel.chat.assigned_tasks`. It counts accepted tasks only; `available_capacity_percentage` also counts pending and wrapping reservations.
:::

---

## Quiz: Part II review

Five questions on Chapters 4–8.

:::exam
MC: Worker attributes are `{"skills": ["sales","support"]}`. Which TaskQueue expression correctly selects support agents?
- [ ] `skills == 'support'`
- [x] `skills HAS 'support'`
- [ ] `'support' HAS skills`
- [ ] `skills CONTAINS ['support']`
EXPLAIN: HAS checks whether the array on the left contains the value. Comparison operators like `==` on arrays are always false, and CONTAINS is a substring test on strings.
REF: 5

FILL: In a Workflow target expression, worker attributes must be written with the prefix ___ (for example `___.languages`).
ANSWER: worker | worker.
EXPLAIN: Target expressions compare a task with workers, so every attribute needs `task.` or `worker.`. Queue target_workers and filter expressions use plain names.
REF: 5

MULTI: Which statements about Workflow evaluation are true? Select all that apply.
- [x] Only the first matching filter is used
- [x] Target timeouts are measured from the task's age
- [x] A task that matched a filter and timed out doesn't fall through to the default filter
- [ ] Changing the Workflow immediately re-routes all pending tasks
- [ ] Time-of-day values use the account's local time zone
EXPLAIN: Filters work like a switch statement, timeouts use task age, and timed-out tasks are canceled rather than reaching default_filter. Pending tasks keep the old rules unless ReEvaluateTasks is set, and `taskrouter.*` times are UTC.
REF: 6

MC: An agent misses a reservation. What does TaskRouter do to them by default?
- [ ] Nothing; the next task is offered to them as normal
- [x] Moves them to the Workspace's Timeout Activity (Offline by default)
- [ ] Deletes the Worker
- [ ] Lowers their capacity to 0 on every channel
EXPLAIN: A reservation timeout moves the Worker to the Timeout Activity (Offline by default), so absent agents stop receiving work.
REF: 7

MC: In a multitasking Workspace, what should an agent do to stop getting new chats while keeping voice?
- [ ] Switch their Activity to Busy
- [x] Turn off the chat channel's availability, or set its capacity to 0
- [ ] Reject every chat reservation
- [ ] Log out of Flex
EXPLAIN: In multitasking, Activities apply to every channel. Per-channel control is the WorkerChannel `available` flag or `capacity`.
REF: 8
:::

---

# Part III: Build

## Chapter 9: Voice in Flex

### 9.1 Calls are conferences
- Every Flex call is a **Voice conference**, so hold, mute, transfer and monitoring are changes to participants.
- **Hold and mute** set the participant's `hold` and `muted` properties.
- **Limits:**
  - **100 voice tasks waiting per queue** by default (adjustable)
  - **4-hour maximum** per call or conference
  - **2–250 participants** per conference

### 9.2 Outbound: the Flex Dialpad
- **Off by default.** Enable it in Console (Flex → Voice) and set the default **caller ID**, **TaskQueue**, **Workflow** and **country**.
- The agent must be in the chosen queue, which is also used for reporting.
- The Workflow only supplies the reservation timeout and callback. Its routing rules are ignored, because the task goes to the agent who dialed.
- Click-to-dial from a CRM uses the `StartOutboundCall` action:

```js title="Click-to-dial and a per-agent caller ID (plugin code)"
function clickToDial(destinationNumber) {
  Flex.Actions.invokeAction("StartOutboundCall", { destination: destinationNumber });   // E.164 or sip:
}

// inside the plugin's init(flex, manager)
flex.Actions.replaceAction("StartOutboundCall", (payload, original) => {
  const newPayload = { ...payload, callerId: manager.workerClient.attributes.phone_number };
  return original(newPayload);
});
```

### 9.3 Transfers
- **Warm transfer** (consult): the first agent talks to the receiving agent or queue first, can hold either leg, merges everyone, then leaves.
- **Cold transfer:** the sending agent's task is completed immediately (into wrap-up), and the call goes to the agent or queue.
  - ⚠️ If the target rejects or ignores it, the task **re-routes through the original Workflow**, and can come back to the sender.
- **Error 45306 (meeting canceled)** means one of these:
  - the call isn't live or isn't conference-based
  - the agent is on hold
  - another transfer is already in progress
  - **the target queue hasn't been used in 30 days.** Route one task to it first.

### 9.4 Recording
- **Native recording:** turn on **Call Recording** under Flex → Voice. Add **Dual-channel Recording for Conference** in Voice settings for separate customer and agent channels (fetch with `?RequestedChannels=2`).
  - ⚠️ **CONFLICT:** one docs page says dual-channel is inbound-only and needs Studio or code. The dual-channel page says the Console toggles handle it natively. Confirm before promising outbound dual-channel.
- **Native recording captures the whole conference as one file, including transfers.** For a file per agent leg, use the Plugin Library's Dual Channel Call Recording plugin, and turn the native toggle off first or you get duplicates.
- **Don't add Record widgets in Studio** when Flex recording is on.
- **Turn on "Enforce HTTP Auth on Media URLs".** Recording URLs appear in TaskRouter events.
- **Payment calls (PCI):** prefer **Agent-assisted `<Pay>`**. The agent guides the caller while the card digits go to the payment connector, and the agent never hears the tones. Pause/Resume Recording is a plugin.

:::nugget Transfers to unused queues fail
Error 45306 shows up for a reason that's easy to miss: a warm transfer to a queue that hasn't had a task in 30 days. It also hides that queue from the Teams filter. For go-live, route a test task to every queue, including rarely used ones such as "Legal escalations".
:::

:::quiz
Q: The Dialpad is enabled, but outbound calls don't follow the Workflow's routing rules. Is that a bug?
A: No. For Dialpad calls the Workflow only provides the reservation timeout and assignment callback. The task always goes to the agent who dialed.
Q: A cold transfer to the Billing queue is rejected. Where can the call end up?
A: The task re-routes through the original Workflow, so it can come back to the sending agent or anyone else that Workflow allows.
Q: What's the PCI-friendly way to take card payments on a Flex call?
A: Agent-assisted `<Pay>`. The caller enters the digits, the agent can't hear them, and they go to the payment connector. That's better than pausing recordings by hand.
:::

---

## Chapter 10: Flex Conversations: SMS, WhatsApp, chat and email

### 10.1 The building blocks
- **Conversations Address:** a number, WhatsApp sender or chat endpoint that auto-creates Conversations. It hands off to a **Studio flow** (up to 3 retries) or a **webhook** (no retries).
- **Interactions API:** `POST https://flex-api.twilio.com/v1/Interactions` with a `channel` and `routing`.
  - Creates the Interaction (SID `KD…`), its channel (`UO…`) and a TaskRouter task.
  - **It's asynchronous:** a 200 only means the request was accepted.
  - Rate limit: **20 requests/second per endpoint**.
- **Channel types:**
  - `sms`, `whatsapp`, `web`, `chat`, `email`, `messenger`, `gbm`
  - `initiated_by`: `customer`, `agent` or `api`

```js title="Inbound SMS → Flex task via the Interactions API (Node)"
const interaction = await client.flexApi.v1.interaction.create({
  channel: {
    type: "sms",
    initiated_by: "customer",
    properties: { media_channel_sid: "CHXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX" },   // the Conversation SID
  },
  routing: {
    properties: {
      workspace_sid: "WSXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
      workflow_sid: "WWXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
      task_channel_unique_name: "sms",
      attributes: { from: "+13115552368" },
    },
  },
});
```

- **Outbound started by an agent** (click-to-SMS or click-to-email from a CRM):
  - Use `initiated_by: "agent"` with `participants: [{ address, proxy_address }]`.
  - Add `queue_sid` and `worker_sid` to the routing.
  - The agent must be **Available**.
- **Closing:** set the Interaction Channel's `status` to `closed`. Tasks go to **wrapping**, or straight to **completed** if routing status is also closed.

```js title="Create a WhatsApp address that hands off to Studio"
await client.conversations.v1.addressConfigurations.create({
  address: "whatsapp:+13115552368",
  type: "whatsapp",
  "autoCreation.enabled": true,
  "autoCreation.type": "studio",
  "autoCreation.studioFlowSid": "FWXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
  "autoCreation.studioRetryCount": 3,
});
```

:::nugget Close conversations, or they stay open forever
If tasks end without the Interaction channel being closed, Conversations stay `open` indefinitely. Each identity can belong to at most 1,000 Conversations, so long-running deployments eventually hit that limit. If you build custom flows, handle the terminal TaskRouter events and set inactive and closed timers on Conversations.
:::

### 10.2 Webchat 3.x
1. **Create a Deployment Key** (Flex → Channel management → Webchat). Set **allowed origins** (up to 10 URLs) and keep IP fingerprinting on.
2. **Create a Chat address** linked to that key, and test with **Launch Demo**.
3. **Paste the embed snippet** on the website.

- You can have up to **10 deployment keys**, for example one per brand.
- **Upgrading from 3.0.x or 3.1.x to 3.2.0+ needs a support ticket** to complete the security changes.
- **Changing origins or fingerprint settings can disconnect live chats.** Do it out of hours.
- Deployment key and address SIDs can't be changed. To rotate a compromised key, create a new key and address, swap the embed code, then delete the old ones.

### 10.3 Email in Flex
- **Requires:** Flex UI 2.5+, a TaskRouter Task Channel named exactly **`Email`**, and a verified domain.
- **It runs on SendGrid,** which is provisioned automatically. You can't unlink it yourself; that needs a ticket.
- **Limits:**
  - **20 MB** per email
  - **25 inbound emails/second**
  - **25,000** in-flight tasks
- Inbound emails can be processed out of order.
- ⚠️ **Email in Flex is not HIPAA eligible.**

### 10.4 Limits worth knowing

| Item | Limit |
|---|---|
| Participants per conversation | 1,000 (max 50 non-chat, e.g. SMS/WhatsApp) |
| Conversations per identity | 1,000 |
| Conversation / message attributes | 16 KB / 4 KB |
| Attachments per message | 1 (email: 10) |
| Max file size | web/WhatsApp 16 MB · SMS 5 MB total · Messenger 25 MB · email 150 MB |
| Interactions API | 20 req/s per endpoint |

- ⚠️ A WhatsApp PDF arrives as **two** messages: the filename, then the file. A Studio "Incoming Conversation" trigger fires only on the first.
- Messages from a WhatsApp user who has a username may show a **Business-Scoped User ID** instead of a phone number.

:::quiz
Q: A developer gets a 200 from the Interactions API, but no task appears. Is the 200 proof that it worked?
A: No. The Interactions API is asynchronous, so 200 means the request was accepted. Check the TaskRouter task list and debugger alerts.
Q: Your marketing team changes the allowed origins on the webchat deployment key at noon. What might happen?
A: Live chats can disconnect. Change origins or fingerprint settings outside business hours.
Q: Can a HIPAA customer use Email in Flex?
A: No. Email in Flex isn't HIPAA eligible. Keep PHI-bearing email out of Flex, or use another approved path.
:::

:::console Flex channels
- **Messaging addresses:** **Flex → Channel management → Messaging → Conversations Addresses**. That's one per SMS number, WhatsApp sender or chat site, each with a Studio or webhook integration.
- **Webchat:** **Flex → Channel management → Webchat**: deployment keys, allowed origins, and **Launch Demo** to try a chat.
- **Email:** **Flex → Channel management → Email**: email addresses and their routing.
- **What to look at:** which Studio flow each address triggers, and the allowed origins on each webchat deployment key. Changing origins can disconnect live chats.
:::

---

## Chapter 11: Studio and Send to Flex

### 11.1 Send to Flex settings

| Setting | Notes |
|---|---|
| **Workflow** (required) | The TaskRouter Workflow that routes the task |
| **Channel** (required) | The Task Channel (voice, chat, sms…), which decides which capacity is used |
| **Attributes** | JSON, **max 1024 characters**; default `{"type":"inbound","name":"{{trigger.call.From}}"}` |
| **Priority** | Default 0. ⚠️ The widget page says "0 is the highest", but in TaskRouter **higher numbers win** |
| **Timeout** | Default **3600 s**, max **1,209,600 s** (2 weeks) |
| **Hold music TwiML URL** | Optional; Flex's default music otherwise |

### 11.2 Attribute patterns

```json title="Send to Flex attributes from an IVR menu and a data dip"
{
  "type": "inbound",
  "name": "{{trigger.call.From}}",
  "skillsNeeded": "{{widgets.MainMenu.Digits | replace: '1', 'sales' | replace: '2', 'support'}}",
  "language": "{{flow.variables.language}}",
  "customer_attributes": {{widgets.CustomerLookup.parsed | to_json}},
  "conversations": { "conversation_id": "{{trigger.call.CallSid}}" }
}
```
- Use the Liquid filter `to_json` to pass whole objects, for example a CRM lookup result from a Function.
- **On message triggers, message attributes are strings.** Only channel or conversation attributes are parsed as JSON.
- Put Flex Insights fields under `conversations` (Chapter 16), so reports can group calls and segments correctly.

### 11.3 Patterns
- **IVR menu:** Gather, then Split on Digits, then a separate Send to Flex per branch, each with its own `skillsNeeded`.
- **Data dip:** a Run Function widget looks up the caller in the CRM, and the result goes into the attributes for routing (VIP, account owner) and for agent screen-pops.
- **After hours:** a time check in Studio or the Workflow (in UTC) goes to voicemail instead of a queue.
- **Bot to agent:** an AI or Autopilot-style bot handles the start of the conversation. When it hands off, Send to Flex calls the Interactions API, marks the conversation as `handed-off`, and removes Studio's webhook.

:::nugget Studio's timeout costs you on every call
Send to Flex defaults to a 1-hour task timeout. With nobody staffing a queue, a caller can wait an hour on hold music, and the call is billed throughout. Set a realistic timeout per flow, and handle the timeout (voicemail, callback, message).
:::

:::quiz
Q: What's the maximum size of the Send to Flex attributes field?
A: 1024 characters. Keep big payloads in a CRM or Sync and pass an ID, or use `to_json` carefully.
Q: The widget's text says priority 0 is highest. Should you believe it?
A: No. In TaskRouter, higher numbers win. The widget page contradicts itself, so trust the TaskRouter docs and test.
Q: How do you pass a whole JSON object from a Function into task attributes?
A: With the Liquid `to_json` filter, for example `"customer": {{widgets.Lookup.parsed | to_json}}`, written without quotes around it.
:::

---

## Chapter 12: Plugins: create, deploy, release

**Why it matters:** plugins are Twilio's recommended way to customize the Flex UI. They let you change the UI without rebuilding Flex, and promote the same code from dev to prod.

### 12.1 Tooling
- **Plugins CLI:** a twilio-cli plugin. Needs Node 16, 18 or 20, and **CLI 4.1.3+ for Flex UI 2.x**.
- **Plugin Library:** ready-made plugins (Supervisor Barge & Coach, Dual-channel Recording, Pause/Resume Recording, and more) installed from Flex Admin.
- **Plugins Dashboard:** release history and rollback.
- **React version:** set to 17.0.2 for Flex UI 2.x (Flex Admin → Developer Setup).

```bash title="Create, run, deploy, release"
twilio plugins:install @twilio-labs/plugin-flex
twilio flex:plugins:create plugin-crm-panel --install --flexui2
cd plugin-crm-panel
twilio flex:plugins:start                 # local Flex on http://localhost:3000

twilio flex:plugins:deploy --major --changelog "First release" --description "CRM side panel"
twilio flex:plugins:release --plugin plugin-crm-panel@1.0.0 --name "Release 1" --description "CRM panel"
```

### 12.2 Deploy is not release
- **`deploy`:**
  - uploads the bundle as a private Asset
  - registers a new version (patch by default)
  - bumps `package.json`
  - **Nothing changes for agents yet.**
- **`release`:**
  - creates a configuration (a list of plugin@version pairs) and makes it live
  - **Rollback** is re-releasing an earlier configuration.
- **Agents must refresh the browser** to pick up a release.
- **In CI**, pass credentials explicitly and use `--bypass-validation`, so code-validation suggestions don't break the pipeline.

### 12.3 The skeleton

```tsx title="A Flex UI 2.x plugin [JSX restored]"
import React from "react";
import * as Flex from "@twilio/flex-ui";
import { FlexPlugin } from "@twilio/flex-plugin";
import CustomTaskList from "./components/CustomTaskList/CustomTaskList";

const PLUGIN_NAME = "SamplePlugin";

export default class SamplePlugin extends FlexPlugin {
  constructor() {
    super(PLUGIN_NAME);
  }

  async init(flex: typeof Flex, manager: Flex.Manager): Promise<void> {
    flex.AgentDesktopView.Panel1.Content.add(<CustomTaskList key="SamplePlugin-component" />, { sortOrder: -1 });

    // Simple CRM screen-pop in the side panel
    flex.CRMContainer.defaultProps.uriCallback = (task) =>
      task ? `https://crm.example.com/search?phone=${encodeURIComponent(task.attributes.from)}` : "https://crm.example.com";
  }
}
```
- Flex UI 2.x imports from **`@twilio/flex-plugin`**; 1.x used `flex-plugin`.
- React, ReactDOM, Redux and ReactRedux aren't bundled, because Flex provides them.

:::nugget Two steps, and a refresh
"I deployed, but agents don't see it" comes up constantly. Deploy only uploads a version; **release** makes it live; agents then **refresh**. Put all three in the change-management runbook, with the rollback command (re-release the previous configuration).
:::

### 12.4 Versions and upgrades
- **A new Flex UI 2.x minor ships about 5 times a year.** The previous minor is maintained for about 6 months after the next ships. Each has an end-of-life date (Appendix B).
- **"Update minor versions" is on by default,** with 7 days' notice in Console. Patches always apply automatically; majors never do.
- **"Be first in line"** skips the gradual rollout. Use it on dev and test accounts to catch plugin breakage early.
- **SLAs don't cover issues caused by running an end-of-life version.**

:::console Plugins and versions
- **Installed plugins and releases:** in the Flex UI, go to **Admin → Plugins**. The Plugins Dashboard shows release history and lets you roll back.
- **Ready-made plugins:** the **Plugin Library** in Flex Admin, for example Supervisor Barge & Coach and Dual-channel Call Recording.
- **Flex UI version and auto-updates:** the Flex section of the Console (Flex UI versions). Check the current minor against Appendix B.
:::

:::quiz
Q: A developer ran `twilio flex:plugins:deploy`, but agents see no change. What's missing?
A: The release (`twilio flex:plugins:release`), which makes the configuration live, and then agents refreshing their browsers.
Q: How do you roll back a bad plugin release?
A: Re-release a previous plugin configuration, from the Plugins Dashboard or the CLI. Agents then refresh.
Q: Why turn on "Be first in line" for the dev account?
A: Dev gets new Flex UI minors before production, so plugin breakage shows up in dev first.
:::

---

## Chapter 13: Customizing the Flex UI

### 13.1 Actions: change what Flex does
Every Flex action fires a `before<Name>` and an `after<Name>` event. You can listen to it, replace it, or invoke it yourself.

```js title="Listen, replace, invoke (Flex UI 2.x)"
// Confirm before accepting
flex.Actions.addListener("beforeAcceptTask", (payload, abortFunction) => {
  if (!window.confirm("Accept this task?")) abortFunction();
});

// Send a closing message when a chat wraps up, then carry on with the original action
flex.Actions.replaceAction("WrapupTask", (payload, original) => {
  if (payload.task.taskChannelUniqueName !== "chat") return original(payload);
  return flex.Actions.invokeAction("SendMessage", {
    body: "Thanks for chatting. Your session is now closed.",
    conversationSid: payload.task.attributes.conversationSid,
  }).then(() => original(payload));
});

// Actions that wrap the TaskRouter SDK
flex.Actions.invokeAction("SetTaskAttributes", { sid: task.sid, attributes: { disposition: "resolved" }, mergeExisting: true });
flex.Actions.invokeAction("SetWorkerAttributes", { attributes: { on_project: "migration" }, mergeExisting: true });
```
- Common actions: `AcceptTask`, `RejectTask`, `SelectTask`, `CompleteTask`, `WrapupTask`, `TransferTask`, `HoldCall`, `StartOutboundCall`, `SendMessage`.
- ⚠️ **A `replaceAction` that never calls `original` silently removes Flex's default behavior.**
- ⚠️ Some doc samples have bugs, such as a bare `return` before a `fetch`, so the function returns undefined. Don't copy them blindly.
- **To remove a listener,** pass the same function reference. Use named functions.

### 13.2 Components: change what Flex shows
```jsx title="Add, remove, replace and wrap [JSX restored]"
flex.MainHeader.Content.add(<StatusBadge key="status-badge" />, { sortOrder: -1, align: "end" });
flex.MainHeader.Content.remove("mute");
flex.TaskCanvasTabs.Content.add(<CustomerHistory key="history" label="History" />, {
  if: (props) => props.task.taskChannelUniqueName === "voice",
});

// Wrap a component and keep its props (2.x)
flex.MainHeader.Content.addWrapper((Original) => (props) => <Original {...props} logoUrl="https://example.com/logo.svg" />);

// Hidden filter on the transfer directory: only show HR queues
flex.WorkerDirectoryTabs.defaultProps.queueFilter = (queue) => queue.queueName.includes("HR");
```
- **Every added component needs a `key`.** `remove` works only on immediate children.
- **Don't reuse stock components** (such as `MessagingCanvas`) with your own props; it isn't supported.

### 13.3 Theme, strings and notifications
```js title="Theme (Paste tokens) and strings"
manager.updateConfig({
  theme: {
    isLight: true,
    tokens: { backgroundColors: { colorBackgroundBrand: "#0b3d91" } },
    componentThemeOverrides: { MainHeader: { Container: { background: "#0b3d91", color: "#ffffff" } } },
  },
});

manager.strings.TaskInfoPanelContent = `<h1>{{task.attributes.name}}</h1><p>Queue: {{task.taskQueueName}}</p>`;
```
- **Flex UI 2.x themes** are Light or Dark, plus Paste token overrides and `componentThemeOverrides`. The 1.x `colorTheme` is gone.
- **Strings are Handlebars templates and aren't HTML-sanitized.** Never put untrusted task data into strings that render HTML.
- **Browser notifications** only appear when Flex is unfocused, and **don't work inside cross-domain iframes**. That includes the Salesforce and Zendesk embeds.

### 13.4 Custom task channels in the UI
```js title="A custom chat task channel definition"
const vipChat = Flex.DefaultTaskChannels.createChatTaskChannel(
  "vipChat",
  (task) => task.taskChannelUniqueName === "chat" && task.attributes.vip === true
);
Flex.TaskChannels.register(vipChat);
```
- **Register definitions before Flex finishes starting.** If several definitions match a task, the most recently registered one wins.

:::nugget Customize with config before code
Many requests don't need custom code. `componentProps`, `defaultProps`, strings, theme tokens, Plugin Library plugins, and Configuration API settings such as warm transfers and the Dialpad cover a lot of them. Write custom components only when those run out. Every plugin is code the customer has to maintain through Flex UI upgrades.
:::

:::quiz
Q: A plugin replaced `CompleteTask` to add logging, and now tasks never complete. Why?
A: The replacement never calls `original(payload)`, so Flex's own completion is never run. Always call or return `original(payload)` unless you deliberately want to block the action.
Q: Browser notifications work on flex.twilio.com but not in the Salesforce-embedded Flex. Why?
A: Browser notifications don't work in cross-domain iframes, which includes the Salesforce and Zendesk embeds.
Q: What must every component added with `Content.add` have?
A: A unique `key`. It's also how `remove` finds it.
:::

---

## Chapter 14: Functions, configuration and environments

### 14.1 Calling Twilio Functions from a plugin
Plugins run in the agent's browser, so secrets and Twilio API calls belong in **Functions**. The plugin sends the agent's Flex token, and the Function validates it.

```js title="Plugin side: send the agent's Flex token"
const body = {
  WorkspaceSid: "WSxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  Token: manager.store.getState().flex.session.ssoTokenPayload.token,
};
const resp = await fetch(`${process.env.FLEX_APP_FUNCTIONS_BASE}/worker-stats`, {
  method: "POST",
  headers: { "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8" },
  body: new URLSearchParams(body),
});
const stats = await resp.json();
```

```js title="Function side: validate the token, then call Twilio (functions/worker-stats.js)"
const TokenValidator = require("twilio-flex-token-validator").functionValidator;

exports.handler = TokenValidator(async function (context, event, callback) {
  const response = new Twilio.Response();
  response.appendHeader("Access-Control-Allow-Origin", "*");
  response.appendHeader("Access-Control-Allow-Methods", "OPTIONS, POST");
  response.appendHeader("Access-Control-Allow-Headers", "Content-Type");
  try {
    const client = context.getTwilioClient();
    const data = await client.taskrouter.v1.workspaces(event.WorkspaceSid).workers().cumulativeStatistics().fetch();
    response.appendHeader("Content-Type", "application/json");
    response.setBody(data);
  } catch (err) {
    response.setStatusCode(500);
    response.setBody({ error: err.message });
  }
  return callback(null, response);
});
```
- An invalid token gets a **403**.
- **Set the CORS headers yourself.**
- Deploy with `twilio serverless:deploy`.
- Outside Functions, validate tokens with `POST https://iam.twilio.com/v1/Accounts/{AccountSid}/Tokens/validate`. It returns `valid`, `roles` and `worker_sid`.

### 14.2 The Flex Configuration API
- Read with `GET https://flex-api.twilio.com/v1/Configuration`. Update with `POST`, sending `account_sid` plus the fields you're changing.
- **Fields include:**
  - `ui_attributes`
  - `taskrouter_skills`
  - `taskrouter_worker_channels` (default capacities)
  - `call_recording_enabled`
  - queue SLA settings for the real-time view
- ⚠️ **Updating a JSON field replaces the whole object.** Always GET, merge, then POST.

```bash title="Safe update: fetch, merge with jq, post back"
CURRENT=$(curl -s -u "$TWILIO_API_KEY:$TWILIO_API_SECRET" https://flex-api.twilio.com/v1/Configuration)
UI=$(echo "$CURRENT" | jq '.ui_attributes + {"warmTransfers": {"enabled": true}}')
curl -s -X POST https://flex-api.twilio.com/v1/Configuration \
  -u "$TWILIO_API_KEY:$TWILIO_API_SECRET" -H "Content-Type: application/json" \
  -d "{\"account_sid\": \"$TWILIO_ACCOUNT_SID\", \"ui_attributes\": $UI}"
```
- On self-hosted Flex, `appConfig.js` **overrides** `ui_attributes`.
- Read-only fields return error **45004**.

### 14.3 Environments and CI/CD
- **Use one Twilio account each for dev, staging and prod.** That keeps test traffic out of production Insights, since test data can't easily be removed later.
- Use **Active User Hour billing on non-production accounts.**
- **Map each account to a CLI profile and a `.env` file** (dotenv-webpack). Variable names must start with `TWILIO_`, `FLEX_` or `REACT_`.
- ⚠️ **`.env` values are baked into the browser bundle, so agents can see them.** Keep secrets in Functions.
- **Promote by deploying and releasing the same plugin version in each account,** and by moving Studio flows and Functions with their APIs and the Serverless Toolkit. The Flex docs don't describe Terraform.

```bash title="CI pipeline (per environment)"
npm ci && npm test && npm run lint
TWILIO_ACCOUNT_SID=$STAGE_SID TWILIO_AUTH_TOKEN=$STAGE_TOKEN \
  twilio flex:plugins:deploy --patch --changelog "$GIT_SHA" --bypass-validation
TWILIO_ACCOUNT_SID=$STAGE_SID TWILIO_AUTH_TOKEN=$STAGE_TOKEN \
  twilio flex:plugins:release --plugin plugin-crm-panel@latest --name "stage-$GIT_SHA" --description "CI release"
```

:::nugget The Configuration API replaces whole objects
POSTing `{"ui_attributes": {"warmTransfers": {"enabled": true}}}` doesn't add one setting. It **replaces all of `ui_attributes`** and wipes every other UI setting. Always fetch, merge and post. This is one of the most common self-inflicted Flex outages.
:::

:::quiz
Q: A developer POSTs a new `ui_attributes` with one setting, and other Flex UI settings disappear. Why?
A: JSON fields in the Configuration API are replaced wholesale. Fetch the current config, merge the change in, and POST the full object.
Q: Is it safe to put a CRM API key in a plugin's `.env` file?
A: No. Values are bundled into front-end JavaScript that agents can read. Keep secrets in Twilio Functions and call them with token validation.
Q: Why separate dev, staging and prod into different accounts?
A: To isolate configuration and plugin releases, and to keep test traffic out of production Insights, where it skews KPIs and is hard to remove.
:::

---

## Quiz: Part III review

Five questions on Chapters 9–14.

:::exam
MC: Error 45306 appears on a warm transfer to the "Legal" queue. Which cause is specific to rarely used queues?
- [ ] Legal agents are on Break
- [x] The target queue hasn't been used in the last 30 days
- [ ] The Dialpad is disabled
- [ ] The call is being recorded
EXPLAIN: Transfers to a queue unused for 30 days fail with 45306 (the other causes are a non-live or non-conference call, an agent on hold, or another transfer in progress). Route one task to the queue first.
REF: 9

MULTI: Which statements about the Interactions API are true? Select all that apply.
- [x] It's asynchronous; a 200 means the request was accepted
- [x] It creates a TaskRouter task for the interaction
- [x] It's rate limited to 20 requests per second per endpoint
- [ ] It's only for voice calls
EXPLAIN: The Interactions API orchestrates messaging channels (SMS, WhatsApp, chat, email, Messenger) and creates tasks. It's asynchronous and limited to 20 requests/second per endpoint.
REF: 10

FILL: The Send to Flex attributes field can hold at most ___ characters.
ANSWER: 1024 | 1,024
EXPLAIN: Keep attributes small: IDs and routing keys, with large data looked up from the CRM. The widget's timeout defaults to 3600 s, maximum 2 weeks.
REF: 11

MC: A developer ran `twilio flex:plugins:deploy`. What else has to happen before agents see the change?
- [ ] Nothing; deploy makes it live
- [x] Run `flex:plugins:release`, then agents refresh their browsers
- [ ] Restart the Flex account
- [ ] Upgrade the Flex UI version
EXPLAIN: Deploy uploads and registers a version. Release makes a configuration live, and agents must refresh.
REF: 12

MULTI: Which are safe practices with the Flex Configuration API and plugin config? Select all that apply.
- [x] GET the configuration, merge your change, then POST the whole object
- [x] Keep secrets in Twilio Functions, not in plugin .env files
- [ ] POST only the one field you want to change inside `ui_attributes`
- [x] Use separate Twilio accounts for dev, staging and production
EXPLAIN: JSON fields are replaced wholesale, .env values ship to the browser, and separate accounts protect production configuration and Insights data.
REF: 14
:::

---

# Part IV: Operate

## Chapter 15: Real-time supervision and metrics

### 15.1 Teams view
- **Who and what:** supervisors and admins see each agent's activity, time in state, current tasks and skills. **At most 200 agents are shown,** so use filters.
- **Monitoring:**
  - **Calls** are silent listen, with a LiveComms bar while monitoring.
  - **Chats** are read-only.
- **Team scoping:** with the newer Teams view (limited public beta), supervisors can only monitor or change agents on teams they own. That's enforced in the backend, including Worker API calls. Admins aren't scoped.
- **Whisper (coach) and barge-in aren't in the core UI.** They come from the **Supervisor Barge & Coach** plugin in the Plugin Library:
  - Monitor first.
  - Coach is heard by the agent only.
  - Barge is heard by the agent and the customer.
- ⚠️ **Don't use the `team_sid` worker attribute in custom code.** Teams uses it.

### 15.2 Real-time Queues view
- **"Now" metrics refresh every 1–3 s:** active and waiting tasks, longest wait, and agents available, unavailable and offline.
- **"Last 30 min" and "Today" metrics refresh every 15 s:** SLA, accepted, abandoned, ASA, AHT, missed and rejected invitations, wrap-up time and more.
  - "Today" resets at a per-queue reset time and time zone.
- **SLA settings:** threshold and short-abandon time are set per **queue and channel** (in Console or the Configuration API). ⚠️ These are separate from Flex Insights' SLA settings, so the two can show different numbers.
- **Recommended limits:** ≤ 6 cards, ≤ 20 queues and ≤ 8 metrics. View settings are saved per browser.
- **Alerts (public beta):** Warning and Critical thresholds per metric, channel and queue, delivered to the Flex inbox, a pop-up, browser push or Slack.
- ⚠️ An agent in several queues is counted in each queue row but once in the totals, so rows don't add up to the total.

### 15.3 Metric definitions

| Metric | Definition (Real-time Queues view) |
|---|---|
| **SLA** | Contacts accepted within the threshold ÷ all contacts that waited (short abandons excluded) |
| **ASA** | Average wait before an agent accepted |
| **AHT** | Talk + hold + wrap-up |
| **Abandoned** | Left the queue before connecting (excluding short abandons) |
| **Short abandon** | Abandoned within a few seconds, so not counted against the queue |

### 15.4 From the TaskRouter statistics API
- **History:** real-time plus cumulative statistics for the **last 30 days**. The default window is 15 minutes.
- **`SplitByWaitTime=20,30`** gives service level: tasks accepted or canceled under and over each threshold.
- **Mapping to KPIs:**
  - abandoned = `TasksCanceled`
  - ASA ≈ `AvgTaskAcceptanceTime`, measured from task creation. ⚠️ For transfers, use the time-in-queue fields instead.
- **Limits:**
  - Bulk queue real-time stats are limited to **5 requests/second** and 50 queues per call.
  - ⚠️ **Worker statistics may not be available in Workspaces with more than 100 Workers.**
- **Wrap-up time and disposition codes aren't in TaskRouter data.** Store them yourself or use Flex Insights.

```python title="Queue service level for the last 30 minutes"
stats = client.taskrouter.v1.workspaces("WSxxx").task_queues("WQxxx").cumulative_statistics().fetch(
    minutes=30, split_by_wait_time="20")
split = stats.split_by_wait_time["20"]
accepted_fast = split["below"]["reservations_accepted"]
answered = stats.reservations_accepted
print(f"SLA ≈ {accepted_fast / max(1, answered + stats.tasks_canceled):.0%}, abandoned {stats.tasks_canceled}")
```

:::nugget Cache real-time stats instead of polling from every browser
Don't let every supervisor's browser poll TaskRouter. Bulk queue stats are limited to 5 requests/second, and worker stats are capped for big Workspaces. Fetch once on the backend and fan out to browsers through Twilio Sync. That's Twilio's own recommendation.
:::

### 15.5 Staffing: Erlang C
Twilio doesn't document any staffing math; forecasting is left to WFM partners (Calabrio, Alvaria, Puzzel). But "how many agents do we need?" comes up in every onboarding. **Erlang C** is the industry-standard model for voice queues. It answers: with this volume and handle time, how many agents give us X% answered within Y seconds?

:::widget erlang-c
:::

```python title="erlang_c.py (the same math as the calculator)"
import math

def erlang_c(agents, traffic):
    b = 1.0
    for k in range(1, agents + 1):            # Erlang B, numerically stable
        b = traffic * b / (k + traffic * b)
    return agents * b / (agents - traffic * (1 - b))

def agents_needed(calls, interval_s, aht_s, target_sl, answer_within_s):
    traffic = calls * aht_s / interval_s       # Erlangs
    n = math.floor(traffic) + 1
    while True:
        pw = erlang_c(n, traffic)
        sl = 1 - pw * math.exp(-(n - traffic) * answer_within_s / aht_s)
        if sl >= target_sl:
            return n, sl, pw * aht_s / (n - traffic)   # agents, service level, ASA
        n += 1

agents_needed(120, 1800, 300, 0.80, 20)   # 120 calls / 30 min, 5-min AHT, 80/20
```

:::nugget Erlang C overstates staff for chat
Erlang C assumes one contact per agent and callers who never hang up. That's a reasonable fit for voice. For chat with capacity 3, it overstates the staff you need. As a rough guide, divide the traffic by effective concurrency, and then check against real handle times. Say which assumption you used whenever you share a staffing number.
:::

:::console Supervisor views
- **Teams:** in the Flex UI left navigation, for supervisors and admins. It shows each agent's activity, current tasks and skills, with call monitoring, up to 200 agents.
- **Real-time Queues:** in the Flex UI left navigation. Live and interval metrics per queue and channel; set the SLA threshold and short-abandon time per queue and channel.
- **Historical reporting:** **Insights** in the Flex UI (paid plans).
- **Hands-on:** size a team with the Erlang C calculator in this chapter, then compare its occupancy with what Real-time Queues shows during a test.
:::

:::quiz
Q: Real-time Queues shows SLA 85%, but Flex Insights shows 78% for the same day. Is one wrong?
A: Not necessarily. They're configured separately: real-time SLA thresholds are per queue and channel, while Insights uses its own defaults (60 s threshold, 5 s short abandon), changed through Support. Line up the definitions before comparing.
Q: How do supervisors whisper to an agent in Flex UI 2.x?
A: With the Supervisor Barge & Coach plugin from the Plugin Library. The core Teams view only offers silent monitoring for calls and read-only monitoring for chats.
Q: 300 calls per hour with a 4-minute AHT. How much traffic is that, in Erlangs?
A: 300 × 240 s ÷ 3600 s = 20 Erlangs. You need more than 20 agents answering, and more again to hit a service level target.
:::

---

## Chapter 16: Historical analytics with Flex Insights

### 16.1 What it is
- Flex Insights is the historical reporting product: dashboards, Analyze (a report builder), quality-management questionnaires, scheduled exports and an export API.
- **Paid plans only.** It's still labelled **public beta** (no SLA), and data refreshes about **every 60 minutes**, so it isn't for live monitoring.
- **Retention is at least 24 months** for customers under 2,000 agents. It can be shorter for very large or custom-data-heavy accounts, because a workspace holds up to 2 billion unique attribute values.
- **One Insights workspace per account.** You can't combine accounts in one dashboard.

### 16.2 The data model
- **Hierarchy:** Segment, then Conversation, then Case, then Project, then Campaign, then Initiative.
  - **Segment:** one phase of a contact, such as queue, talk, wrap-up or a transfer leg. Usually about one TaskRouter task.
  - **Conversation:** one customer contact across every agent who handled it.
- **It's built from TaskRouter events.** You enrich it with task attributes under `conversations`:
  - 5 custom numeric measures and 7 custom text attributes
  - labels (10 conversation, 3 customer, 3 agent)
  - media links for recordings

```json title="Task attributes that make Insights reporting useful"
{
  "conversations": {
    "conversation_id": "CA1234...",
    "case": "CLAIM-88213",
    "outcome": "resolved",
    "conversation_attribute_1": "auto_claims",
    "conversation_measure_1": 3,
    "media": [{ "url": "https://api.twilio.com/.../Recordings/RE...", "type": "VoiceRecording",
                "start_time": "2026-12-08T15:04:05Z", "channels": ["customer", "others"] }]
  }
}
```
- **To play recordings in the Conversation Player,** the recording URL has to be in `conversations.media`.
- **Caveats:**
  - **Talk and activity time are counted in the interval they *started*,** which skews 15- or 30-minute reports.
  - Use **Handling Team**, not Agent Team, for historical team reporting.

### 16.3 Workforce management
- **Twilio has no native forecasting or scheduling.** Integrations exist for Calabrio ONE, Alvaria and Puzzel.
- They're fed by Insights history and the **Real-Time Adherence feed**, which sends HTTPS snapshots of agent state.

:::nugget Plan your Insights attributes in the design doc
Insights is only as good as the `conversations.*` attributes your Studio flows and plugins write. Decide early what case ID, outcome and disposition, line of business and custom measures go on each task. Adding them after go-live leaves months of history that can't be grouped the same way.
:::

:::quiz
Q: A supervisor wants a dashboard that updates every few seconds. Should they use Flex Insights?
A: No. Insights refreshes about every 60 minutes and is for analysis. Use the Real-time Queues view, or a Sync-backed custom dashboard, for live numbers.
Q: Recordings won't play in the Insights Conversation Player. What's the usual fix?
A: Put the recording URL, type, start time and channels in the task's `conversations.media` attribute.
Q: Does Twilio provide native WFM forecasting for Flex?
A: No. It integrates with partners (Calabrio, Alvaria, Puzzel), fed by Insights data and the Real-Time Adherence feed.
:::

---

## Chapter 17: Events, troubleshooting and requirements

### 17.1 TaskRouter events
- **Delivery:** the Workspace **Event Callback URL** (respond 204 within 15 s; `EventsFilter` narrows it), or **Event Streams** (`com.twilio.taskrouter.*`, into Webhook, Kinesis or Segment sinks).
- **Retention:** the Event resource keeps **30 days**.
- **Key events:**
  - Task: `task.created`, `task.canceled`, `task.wrapup`, `task.completed`, `task.system-deleted`
  - Reservation: `reservation.created`, `.accepted`, `.rejected`, `.timeout`, `.rescinded`
  - Worker: `worker.activity.update`, `worker.attributes.update`, `worker.capacity.update`
  - Workflow: `workflow.target-matched`, `workflow.timeout`, `workflow.skipped`
  - Queue: `task-queue.entered`, `task-queue.timeout`
- ⚠️ A busy contact center produces a lot of events, so filter what you subscribe to.

:::nugget TaskRouter events can stream into Segment
Event Streams supports a **Segment sink**. Agent activity, reservations and task outcomes can land in the customer's warehouse alongside their customer data. Examples: "customers who waited more than 5 minutes this month", or "the agent who handled the last call" for a journey. It's a strong cross-sell for Segment customers who run Flex.
:::

### 17.2 Troubleshooting the Flex UI
- **Errors surface** on the initialization error page, as error notifications, and in the **Status Report**, which has a downloadable log. ⚠️ Those logs can contain PII.
- **Degraded mode:** Flex still starts if TaskRouter, Conversations, Voice or Sync is down. For example, chat keeps working during a Voice incident.
- **Console Debugger integration** is on by default. It captures uncaught exceptions and `console.error` (not log or warn). Look under Monitor → Logs → Errors, where the resource SID is the agent's Worker.
- **Voice Insights** keeps 30 days of call-quality data per call.

**Routing triage, in order:**
1. **Is the agent Available?** (Activity)
2. **Do they have capacity on that channel?** (WorkerChannel)
3. **Are they in the queue?** (`TargetWorkersExpression` on the Worker list)
4. **Did the task reach that queue?** (task events: `workflow.target-matched`, `task-queue.entered`)
5. **Is the attribute spelled right, with the right case and no hyphens?**
6. **Did the reservation time out, or the callback fail?** (reservation events)

### 17.3 Requirements

| Area | Requirement |
|---|---|
| Browser | Current Chrome or Edge (Edge: Agent Desktop only) |
| Hardware | 2 GHz CPU, 2 GB RAM, 1024×768 (window ≥ 1024 px wide) |
| OS | Windows 10/11, macOS, Ubuntu/Mint 64-bit |
| Network (UI) | 200 kb/s, 1–3% loss, 200 ms delay |
| Voice media | SRTP over **UDP 10,000–60,000 to 168.86.128.0/18**; signalling TLS on TCP 443; outbound only |
| Voice quality | Opus ~40 kbps or PCMU ~100 kbps per call; RTT < 200 ms, jitter < 30 ms, loss < 3% |
| Allowlist | `*.twilio.com`, `*.twiliocdn.com`, `*.twil.io`, `*.ytica.com`, `*.segment.com`, `*.segment.io`, `*.grafana.net` |

- **Before go-live:** run the **Twilio Network Test**, or the Voice Diagnostics SDK, at each site.
- **VPNs and remote DNS** can route agents to a distant Twilio edge and degrade audio.
- **VDI options:**
  - **Citrix:** known audio-device issues.
  - **Azure Virtual Desktop:** Flex UI 2.8.5+.
  - **Windows 365:** Flex UI 2.10.1+.

:::quiz
Q: Agents in one office have choppy audio while others are fine. What do you check first?
A: That office's network. Run the Twilio Network Test, and check that UDP 10,000–60,000 to 168.86.128.0/18 is open, plus jitter, packet loss and RTT. Also check VPN or DNS routing to a distant edge, and QoS settings.
Q: Where do Flex UI JavaScript errors show up in Console?
A: Monitor → Logs → Errors, through the Debugger integration (uncaught exceptions and console.error), with the agent's Worker as the resource SID.
Q: Name two ways to receive TaskRouter events.
A: The Workspace Event Callback URL, and Event Streams (webhook, Kinesis or Segment sinks).
:::

---

## Chapter 18: Security, compliance and go-live

### 18.1 Compliance
- **HIPAA:** needs a Security or Enterprise Edition account and a signed BAA. The customer is responsible for their own plugins (Twilio Professional Services plugins aren't assumed HIPAA-safe), and for who can see PHI on agent desktops.
- **Not HIPAA eligible:**
  - **Email in Flex**
  - **Content templates**
  - **Agent Copilot and Unified Profiles** (both public beta; also not PCI compliant)
- **Flex Insights on HIPAA accounts** strips customer phone, email and similar fields, and drops some journey and waveform features.
- **PCI:** use Agent-assisted `<Pay>`, recording encryption (customer-held public key), and HTTP auth on media URLs.
- **Audit:** Monitor Events and the Console audit log record who changed what. They're kept **13 months** on Editions accounts, otherwise **30 days**, and can feed a SIEM.

### 18.2 Go-live checklist (from Twilio's building checklist)
1. **Plan:** use cases, channels, volumes, staffing, reporting needs, integrations.
2. **Accounts:**
   - dev, staging and prod accounts
   - pricing plan chosen per account
   - support plan
   - SSO configured
3. **Routing:**
   - Workflows with SLA-based timeouts and a catch-all path
   - queues tested, including rarely used ones
   - after-hours handling
4. **Reporting and integrations:**
   - Insights attributes defined
   - CRM screen-pops
   - WFM feed
   - Event Streams
5. **Deploy and post-launch:**
   - UAT, then end-to-end tests on every channel in staging and prod
   - Debugger on
   - network tests at every site
   - agent and supervisor training
   - **phased rollout**, starting with a pilot group
   - an escalation path (Call SIDs to a shift lead)
   - subscribe to the Flex changelog
   - a decision on auto-updates

:::nugget Roll out in phases
Twilio's checklist recommends rolling out in phases: a pilot team first, then more queues and sites. Keep the old system able to take traffic until the pilot meets its SLA for a week. A Studio flow that sends a percentage of calls to Flex is a simple way to control the rollout.
:::

:::quiz
Q: A healthcare customer wants Email in Flex for patient messages. What do you tell them?
A: Email in Flex isn't HIPAA eligible, so it can't carry PHI. Use HIPAA-eligible channels on a Security or Enterprise Edition account with a BAA.
Q: Why test every queue before go-live, even rarely used ones?
A: Queues unused for 30 days cause warm-transfer failures (45306) and drop off the Teams filter. Testing also finds expressions that no agent matches.
Q: How long are audit events kept?
A: 13 months on Editions accounts (Administration, Security or Enterprise), otherwise 30 days.
:::

---

## Quiz: Part IV review

Five questions on Chapters 15–18.

:::exam
MC: How do supervisors coach (whisper to) an agent on a call in Flex UI 2.x?
- [ ] It's built into the Teams view
- [x] With the Supervisor Barge & Coach plugin from the Plugin Library
- [ ] By transferring the call to themselves
- [ ] Through Flex Insights
EXPLAIN: The core Teams view offers silent monitoring only. Barge and coach come from the Plugin Library plugin.
REF: 15

FILL: Traffic in Erlangs = contacts × average handle time ÷ interval length. 120 calls in 30 minutes with a 5-minute AHT is ___ Erlangs.
ANSWER: 20
EXPLAIN: 120 × 300 s ÷ 1800 s = 20 Erlangs. You need more than 20 agents answering, and Erlang C tells you how many more for a target service level.
REF: 15

MC: Roughly how often does Flex Insights data refresh?
- [ ] Every few seconds
- [ ] Every 15 seconds
- [x] About every 60 minutes
- [ ] Once a week
EXPLAIN: Insights is for analysis, not live monitoring. Use the Real-time Queues view for live numbers.
REF: 16

MULTI: Which help when an agent never receives a particular kind of task? Select all that apply.
- [x] Check the agent's Activity and channel capacity
- [x] List Workers with TargetWorkersExpression to confirm they're in the queue
- [x] Check task events such as workflow.target-matched and task-queue.entered
- [ ] Reinstall the Flex UI
- [x] Check the attribute names for typos, case and hyphens
EXPLAIN: Routing triage goes through availability, capacity, queue membership, the task's path through the Workflow, and attribute spelling, before anything else.
REF: 17

MC: Which Flex channel is NOT HIPAA eligible?
- [ ] Voice
- [ ] SMS
- [x] Email in Flex
- [ ] Webchat
EXPLAIN: Email in Flex isn't HIPAA eligible. Content templates, Agent Copilot and Unified Profiles aren't either.
REF: 18
:::

---

# Part V: Capstone

## Chapter 19: Capstone: route your first task in 30 minutes

**What you'll do:** use the Twilio CLI against a Flex trial to give yourself a skill, create a queue and a workflow, route a task to your own Flex screen, and then break the routing on purpose and read the events to see why. Each step takes a few minutes and ends with a checkpoint.

**You need:**
- a Flex account (Console → Flex → Overview → create a Flex account; it starts as a free trial)
- the Flex UI open in a browser tab
- about 30 minutes

### Step 1: Connect the CLI to your Flex account (3 min)
```bash title="Install and log in to the Flex account"
brew tap twilio/brew && brew install twilio jq
twilio login                     # use the Flex account's Account SID and Auth Token; name the profile "flex"
twilio profiles:use flex
```

```bash title="Find the Workspace and your Worker"
export WS=$(twilio api:taskrouter:v1:workspaces:list -o json | jq -r '.[0].sid')
echo "$WS"                       # WS… ("Flex Task Assignment"; a Flex account has exactly one)

twilio api:taskrouter:v1:workspaces:workers:list --workspace-sid "$WS" --properties sid,friendlyName,activityName,available
export WK=WKxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx    # your own Worker's SID from the list
```
Log in to the Flex UI first if you're not listed yet. Workers are created on first login.

:::checklist Checkpoint: connected
- [ ] `WS` holds the Workspace SID
- [ ] You found your own Worker in the list and exported `WK`
:::

### Step 2: Look around (3 min)
```bash title="The objects a new Flex account starts with"
twilio api:taskrouter:v1:workspaces:activities:list  --workspace-sid "$WS" --properties sid,friendlyName,available
twilio api:taskrouter:v1:workspaces:task-queues:list --workspace-sid "$WS" --properties sid,friendlyName,targetWorkers
twilio api:taskrouter:v1:workspaces:workflows:list   --workspace-sid "$WS" --properties sid,friendlyName
```
Match what you see to Chapter 2's list of defaults: Offline, Available, Unavailable and Break; the **Everyone** queue (`1==1`); and the **Assign to Anyone** workflow.

```bash title="Save the IDs you'll need"
export EVERYONE=$(twilio api:taskrouter:v1:workspaces:task-queues:list --workspace-sid "$WS" --friendly-name Everyone -o json | jq -r '.[0].sid')
export AVAILABLE=$(twilio api:taskrouter:v1:workspaces:activities:list --workspace-sid "$WS" --friendly-name Available -o json | jq -r '.[0].sid')
export OFFLINE=$(twilio api:taskrouter:v1:workspaces:activities:list --workspace-sid "$WS" --friendly-name Offline -o json | jq -r '.[0].sid')
```

:::checklist Checkpoint: defaults
- [ ] You found the four default Activities, the Everyone queue and the Assign to Anyone workflow
- [ ] `EVERYONE`, `AVAILABLE` and `OFFLINE` are exported
:::

### Step 3: Give yourself a skill, without wiping your attributes (5 min)
**Updating attributes replaces the whole JSON.** Your Worker's attributes already hold things Flex needs (`contact_uri`, email, name). So fetch them, add the skill, and write everything back:

```bash title="Fetch, merge with jq, update"
twilio api:taskrouter:v1:workspaces:workers:fetch --workspace-sid "$WS" --sid "$WK" -o json | jq -r '.[0].attributes' | jq .

NEW_ATTRS=$(twilio api:taskrouter:v1:workspaces:workers:fetch --workspace-sid "$WS" --sid "$WK" -o json \
  | jq -r '.[0].attributes' | jq -c '.routing.skills = ["sales"]')
twilio api:taskrouter:v1:workspaces:workers:update --workspace-sid "$WS" --sid "$WK" --attributes "$NEW_ATTRS"
```
In the Flex UI, open **Teams** and look at yourself. `sales` now shows as a skill.

:::checklist Checkpoint: skill
- [ ] Your attributes still have `contact_uri` and the other original fields, plus `"routing":{"skills":["sales"]}`
- [ ] Teams shows the `sales` skill on your Worker
:::

### Step 4: Create a Sales queue and check who's in it (4 min)
Predict the result first, using the expression tester in Chapter 5:

```bash title="Create the queue, then ask TaskRouter who matches"
export SALES=$(twilio api:taskrouter:v1:workspaces:task-queues:create --workspace-sid "$WS" \
  --friendly-name Sales --target-workers "routing.skills HAS 'sales'" -o json | jq -r '.[0].sid')

twilio api:taskrouter:v1:workspaces:workers:list --workspace-sid "$WS" \
  --target-workers-expression "routing.skills HAS 'sales'" --properties friendlyName,activityName
```

:::checklist Checkpoint: queue
- [ ] The Sales queue exists with `routing.skills HAS 'sales'`
- [ ] The target-workers check lists you, and only you
:::

### Step 5: Create a workflow with escalation (5 min)
```bash title="Write the workflow JSON and create it"
cat > workflow.json <<EOF
{
  "task_routing": {
    "filters": [
      {
        "filter_friendly_name": "Sales",
        "expression": "skillsNeeded == 'sales'",
        "targets": [
          { "queue": "$SALES", "timeout": 30 },
          { "queue": "$EVERYONE" }
        ]
      }
    ],
    "default_filter": { "queue": "$EVERYONE" }
  }
}
EOF

export WF=$(twilio api:taskrouter:v1:workspaces:workflows:create --workspace-sid "$WS" \
  --friendly-name "Capstone Routing" --task-reservation-timeout 20 \
  --configuration "$(cat workflow.json)" -o json | jq -r '.[0].sid')
echo "$WF"
```
Read it the way TaskRouter will:
1. Sales tasks wait up to **30 s, measured from the task's age**, in Sales.
2. Then they move to Everyone, through the **no-timeout catch-all target**.
3. Anything else uses the default filter.

:::checklist Checkpoint: workflow
- [ ] The Capstone Routing workflow was created (`WF` starts with `WW`)
- [ ] You can explain why the Sales filter ends with a target that has no timeout
:::

### Step 6: Route a task to yourself (5 min)
Set yourself **Available** in the Flex UI, then create a task the way Studio's Send to Flex would:

```bash title="Create a sales task"
export TASK=$(twilio api:taskrouter:v1:workspaces:tasks:create --workspace-sid "$WS" --workflow-sid "$WF" \
  --task-channel default --attributes '{"skillsNeeded":"sales","name":"Capstone customer"}' \
  -o json | jq -r '.[0].sid')
```
1. Flex rings with a task for "Capstone customer". **Accept** it, then **Complete** it.
2. Read the task's story:

```bash title="The task's events, oldest first"
twilio api:taskrouter:v1:workspaces:events:list --workspace-sid "$WS" --task-sid "$TASK" -o json \
  | jq -r 'reverse | .[] | "\(.eventType)  \(.description)"'
```
You should see `task.created`, `workflow.target-matched` (the Sales filter), `task-queue.entered`, `reservation.created`, `reservation.accepted` and then `task.completed`.

:::checklist Checkpoint: first task
- [ ] The task rang in Flex, and you accepted and completed it
- [ ] The events show the Sales filter matching, and the reservation being accepted
:::

### Step 7: Break it on purpose (5 min)
Run each drill, predict what happens, then read the events with the command from Step 6:

1. **Escalation.**
   - Set yourself **Offline** in Flex and create another sales task (same command as Step 6).
   - After 30 s the events show `workflow.timeout` and the task moving to **Everyone**.
   - Set yourself **Available** again: it rings, through Everyone this time.
2. **The typo.** Create a task with `--attributes '{"skilsNeeded":"sales","name":"Typo customer"}'`.
   - The misspelled key matches no filter, so it quietly takes the **default filter** to Everyone.
   - Nothing errors. That's Chapter 5's "missing attributes are null" in practice.
3. **The missed reservation.**
   - Create one more sales task, and **don't accept it**.
   - After the 20 s reservation timeout, TaskRouter moves you to **Offline**, the Workspace's Timeout Activity. Check with the command below.

```bash title="Check your Activity, then set yourself back to Available"
twilio api:taskrouter:v1:workspaces:workers:fetch --workspace-sid "$WS" --sid "$WK" --properties activityName,available
twilio api:taskrouter:v1:workspaces:workers:update --workspace-sid "$WS" --sid "$WK" --activity-sid "$AVAILABLE"
```

:::checklist Checkpoint: break-fix drills
- [ ] The escalation drill showed `workflow.timeout` and a move to Everyone after about 30 s
- [ ] The typo drill landed in Everyone through the default filter, with no error
- [ ] The missed reservation moved you to Offline, and you set yourself back to Available
:::

### Step 8: Clean up (2 min)
```bash title="Cancel leftovers, remove the lab objects, drop the skill"
for t in $(twilio api:taskrouter:v1:workspaces:tasks:list --workspace-sid "$WS" --assignment-status pending -o json | jq -r '.[].sid'); do
  twilio api:taskrouter:v1:workspaces:tasks:update --workspace-sid "$WS" --sid "$t" --assignment-status canceled --reason "capstone cleanup"
done
twilio api:taskrouter:v1:workspaces:workflows:remove   --workspace-sid "$WS" --sid "$WF"
twilio api:taskrouter:v1:workspaces:task-queues:remove --workspace-sid "$WS" --sid "$SALES"
```
To remove the skill, repeat Step 3 with `jq -c 'del(.routing.skills)'`.

:::checklist Checkpoint: wrap-up
- [ ] No lab tasks are left pending
- [ ] The Capstone Routing workflow and the Sales queue are removed
:::

### Bonus: a real call (5 min)
Call your Flex number from your phone. The default **Voice IVR** flow sends it through **Assign to Anyone** to the Everyone queue. Press through the trial message, then accept, hold, unhold, hang up, wrap up and complete in Flex. Then read that task's events too.

### What you just practiced

| Step | What it showed | Chapter |
|---|---|---|
| 2 | The default Flex objects | 2, 4 |
| 3 | Attributes are replaced wholesale, so fetch and merge | 4 |
| 4 | Queue expressions and `TargetWorkersExpression` debugging | 5 |
| 5 | Filters, targets, timeouts from task age, catch-alls | 6 |
| 6 | Task → reservation → accept → complete, as events | 7 |
| 7 | Escalation, silent typos, and the Timeout Activity | 5, 6, 7 |

:::nugget Read the events first
Every routing question this capstone raised was answered by the task's events. On a customer escalation, ask for **one Task SID** and run the Step 6 events command before opening the Workflow JSON. It usually shows straight away which filter matched, which queue the task waited in, and why the reservation ended.
:::

---

## Final exam

Twelve questions across the whole book. Aim for 10 or more correct before leading a customer session.

:::exam
MC: Which Twilio product handles routing contacts to agents in Flex?
- [ ] Studio
- [ ] Conversations
- [x] TaskRouter
- [ ] Sync
EXPLAIN: TaskRouter is Flex's ACD: Workflows put tasks into TaskQueues, and Reservations offer them to eligible Workers.
REF: 1

FILL: Flex UI 1.x reached end-of-life on June 30, ___.
ANSWER: 2024
EXPLAIN: Flex UI 1.x is no longer supported. Programmable Chat for Flex followed on June 1, 2026, so all messaging now runs on Flex Conversations.
REF: 1

MULTI: Which statements about Flex pricing are true? Select all that apply.
- [x] Plans can't be switched once chosen
- [x] On Active User Hour, time in the Logout Activity isn't billed
- [x] Logging in through both Console and SSO can create two billed users
- [ ] Named User pricing is prorated for mid-month additions
EXPLAIN: Plans are fixed (a new project is needed to change), the Logout Activity (Offline) is the unbilled state on Active User Hour, and duplicate logins are billed separately. Named User charges in full for users added mid-month.
REF: 3

MC: Worker attributes: `{"languages": ["english","spanish"]}`. Which queue expression selects Spanish speakers?
- [ ] `languages == 'spanish'`
- [ ] `'spanish' HAS languages`
- [x] `languages HAS 'spanish'`
- [ ] `languages CONTAINS 'spanish'`
EXPLAIN: HAS checks an array for a value. Comparison operators on arrays are always false, and CONTAINS is a substring test on strings.
REF: 5

FILL: In TaskRouter expressions, a missing attribute resolves to ___.
ANSWER: null
EXPLAIN: Typos don't raise errors. They resolve to null and the condition is quietly false, which is a classic cause of "nobody gets these tasks".
REF: 5

MC: A Workflow target has `"timeout": 300` and the task is already 290 seconds old when it reaches that target. Roughly how long does it wait there?
- [ ] 300 seconds
- [x] About 10 seconds
- [ ] 590 seconds
- [ ] Until the task's TTL
EXPLAIN: Target timeouts are measured from the task's age, so it moves on at about 300 s of age, roughly 10 s later.
REF: 6

MULTI: A task matched the "Claims" filter. Which statements are true? Select all that apply.
- [x] If it times out of the last Claims target with nothing after it, it's canceled
- [x] Timing out never sends it to the default_filter
- [ ] Editing the Workflow immediately re-routes it, even without ReEvaluateTasks
- [ ] Raising its priority moves it to the default_filter
EXPLAIN: A task that matched a filter and timed out is canceled rather than falling to default_filter, so end filters with a catch-all target. Workflow edits only affect new tasks unless ReEvaluateTasks is set, and priority doesn't change which filter a task uses.
REF: 6

MC: An agent missed a call and now gets nothing. What's the most likely cause?
- [x] The reservation timed out and they were moved to the Timeout Activity (Offline)
- [ ] Their capacity was raised
- [ ] The Workflow was deleted
- [ ] Their SSO session renewed
EXPLAIN: On a reservation timeout, TaskRouter moves the Worker to the Workspace's Timeout Activity, which is Offline by default.
REF: 7

FILL: Send to Flex's default task timeout is ___ seconds.
ANSWER: 3600 | 3,600
EXPLAIN: One hour by default, up to 2 weeks. With no agents online, callers can wait (and be billed) the whole time, so set realistic timeouts and handle them.
REF: 11

MC: What must happen after `twilio flex:plugins:deploy` before agents see a change?
- [ ] Nothing
- [x] `twilio flex:plugins:release`, then agents refresh
- [ ] Upgrade Flex UI
- [ ] Restart TaskRouter
EXPLAIN: Deploy uploads a version, release makes a configuration live, and agents refresh to load it.
REF: 12

MULTI: Which are true about the Flex Configuration API? Select all that apply.
- [x] Updating a JSON field like ui_attributes replaces the whole object
- [x] You should GET, merge, then POST
- [ ] It merges partial updates automatically
- [x] On self-hosted Flex, appConfig.js overrides ui_attributes
EXPLAIN: Partial JSON updates wipe other settings, so always merge first. Self-hosted appConfig.js takes precedence over the API values.
REF: 14

MC: A supervisor wants a wallboard that updates every few seconds. What do you recommend?
- [ ] Flex Insights dashboards
- [x] The Real-time Queues view (or a Sync-backed custom wallboard)
- [ ] Scheduled Insights email reports
- [ ] TaskRouter worker statistics polled from every browser
EXPLAIN: Real-time Queues refreshes every 1–3 s ("now" metrics) and 15 s (interval metrics). Insights refreshes about hourly. Polling stats from every browser hits rate limits, so cache them and fan out through Sync.
REF: 15
:::

---

## Appendix A: Numbers cheat sheet

| Item | Value |
|---|---|
| Worker / Task attributes | 4096 characters each |
| Workers per Workspace | 15,000 (default) |
| TaskQueues / Activities per Workspace | 5,000 / 100 |
| In-flight tasks per Workspace | 25,000 (contact Twilio above) |
| Workflow config size | ~1 MB (1,038,576 bytes) |
| Task TTL | default 86,400 s; max 1,209,600 s (2 weeks) |
| Assigned task lifetime | 24 h |
| Completed / canceled tasks kept | 5 minutes |
| Reservation timeout | default 120 s; max 86,400 s |
| Max reserved workers | 50 |
| Max offers before cancel | 1,000 |
| Assignment callback deadline | 5 s |
| Event callback deadline | 15 s; events kept 30 days |
| Statistics history | 30 days; bulk queue stats 5 req/s, 50 queues |
| Worker stats cap | 100 workers |
| Send to Flex | attributes 1024 chars; timeout default 3600 s, max 2 weeks |
| Voice | 100 waiting per queue (default), 4-hour call limit, 2–250 conference participants, 1 call per agent |
| Interactions API | 20 req/s per endpoint |
| Conversations | 1,000 participants (50 non-chat); 1,000 per identity |
| Email in Flex | 20 MB per email; 25 inbound/s |
| Webchat | 10 deployment keys; 10 allowed origins each |
| Teams view | 200 agents |
| Real-time Queues | now metrics 1–3 s; interval metrics 15 s; ≤20 queues, ≤6 cards, ≤8 metrics |
| Flex Insights | refresh ~60 min; retention ≥24 months (<2,000 agents) |
| Insights SLA defaults | 60 s threshold, 5 s short abandon |
| Pricing | Named User $150/mo · Active User Hour $1/h · User + Usage $35/MAU; 5,000 free hours |
| Audit events | 13 months (Editions), else 30 days |
| Voice network | UDP 10,000–60,000 to 168.86.128.0/18; RTT < 200 ms, jitter < 30 ms, loss < 3% |

## Appendix B: Versions and end-of-life timeline
As of December 2026.

| Item | Status |
|---|---|
| Flex UI 1.x | End-of-life **June 30, 2024** |
| Programmable Chat for Flex (Flex Flows, Proxy) | End-of-life **June 1, 2026**; use Flex Conversations |
| Webchat 2.x | Unsupported; use Webchat 3.x |
| Legacy SSO | Migration deadline **March 31, 2026**; use Enhanced SSO |
| Legacy Dialpad | Unsupported; use the Flex Dialpad |
| Flex UI 2.19.x | Supported (released Dec 3, 2026) |
| Flex UI 2.18.x | Maintained until June 30, 2027 |
| Flex UI 2.17.x | Maintained until Feb 28, 2027 |
| Flex UI 2.16.x and earlier | End-of-life (2.16.x ended Oct 31, 2026) |
| Release cadence | ~5 minors a year; previous minor maintained ~6 months; minor auto-update on by default (7 days' notice) |

## Appendix C: Conflicts in the docs

| Topic | What the docs say |
|---|---|
| Send to Flex priority | Widget text: "0 is the highest". TaskRouter: higher numbers win |
| Hyphens | Task API sample uses `customer-value`; expressions forbid hyphens |
| Max offers before cancel | Older docs said 10; current figure is 1,000 |
| LIFO and priority | Queue-ordering page: LIFO ignores priority. TaskQueue page: higher priority always first |
| Reservation canceled vs timeout | Definitions overlap across pages |
| Reject instruction | `activity_sid` marked required, described as optional |
| Capacity example | Explanation under `available_capacity_percentage <= 50` contradicts the field's meaning |
| Expression case | Keyword and string case undocumented; a lowercase `in` and an uppercase `'THU'` appear in examples |
| Dual-channel recording | Voice concepts page: inbound-only, via Studio/code. Dual-channel page: native Console toggles |
| Flex in subaccounts | Older article: not possible. Newer: allowed if the parent has no Flex, User + Usage only |
| User + Usage trial | "No free trial" vs "30 active user months or 6 months" |
| Text + attachment in one message | Limits page: not possible. 2.0 release notes: new feature |
| SLA real-time vs Insights | Configured separately; numbers can legitimately differ |
| Network requirements | Flex UI page (200 kb/s, 1–3% loss) vs Voice SDK page (40–100 kbps, < 3% loss, < 30 ms jitter) |
| Flex UI 2.16.x status | EOL table says "Maintained" with an EOL date already past |

## Appendix D: Source index
**Flex overview and onboarding:**
- /docs/flex
- /docs/flex/onboarding-guide (including the common-flex-glossary, set-up-your-flex-account, handle-incoming-voice-and-sms-tasks, configure-skill-based-routing and edit-and-deploy-an-ivr pages)
- /docs/flex/admin-guide/core-concepts (voice, flex-ui, conversations, routing, studio-flows-functions-assets-twiml)
- /docs/flex/admin-guide/what-is-twilio-flex
- /docs/flex/how-we-release-flex
- /docs/flex/flex-ui-eol-reference

**TaskRouter:**
- /docs/taskrouter: how-taskrouter-works, expression-syntax, workflow-configuration (including known-agent-routing), lifecycle-task-state, lifecycle-task-workflows-and-assignment, task-evaluation, multitasking, handle-assignment-callbacks, order-workers, worker-presence, queue-ordering-last-first-out-lifo, time-of-day-routing, limits, statistics
- /docs/taskrouter/api: task, task-queue, worker, reservations, workspace, workflow, activity, task-channel, worker-channel, event, workspace-statistics, taskqueue-statistics, worker/statistics, workflow-statistics

**Build:**
- /docs/flex/developer/plugins (cli, deploy-and-release, environment-variables, call-functions, react-versions)
- /docs/flex/developer/ui (use-ui-actions, components, work-with-components-and-props, notifications, redux, migration-guide)
- /docs/flex/developer/ui-and-plugins/themes-branding-styling
- /docs/flex/developer/config/flex-configuration-rest-api
- /docs/studio/widget-library/send-flex
- /docs/flex/developer/conversations (interactions-api, webchat/setup, webchat/security, limits)
- /docs/flex/admin-guide/setup/conversations
- /docs/flex/admin-guide/setup/email
- /docs/flex/developer/email/limitations
- /docs/flex/admin-guide/setup/voice/dialpad-configure
- /docs/flex/developer/voice/dialpad-click-to-dial
- /docs/flex/end-user-guide/warm-transfer
- /docs/flex/developer/insights/enable-dual-channel-recordings

**Operate:**
- /docs/flex/end-user-guide/real-time-reporting (monitor-agent-activity, real-time-queues-view)
- /docs/flex/admin-guide/setup/teams
- /docs/flex/solutions-library/supervisor-barge-in-coach
- /docs/flex/end-user-guide/insights (data-model, metrics/sla, abandoned-conversations, best-practices-and-performance-limits)
- /docs/flex/developer/insights (labels, real-time-adherence, hipaa-flex-insights-historical-reporting)
- /docs/flex/developer/ui/requirements
- /docs/voice/sdks/network-connectivity-requirements
- /docs/flex/end-user-guide/debugger
- /docs/flex/building-checklist
- /docs/flex/admin-guide/setup/sso-configuration
- /docs/flex/admin-guide/setup/flex-ui-users
- /docs/iam/twilio-editions/hippa
- /docs/usage/monitor-events
- /docs/events/event-types/taskrouter

**Help Center (pricing and accounts):** 360010715454, 47882410772123, 360020442333, 52800399722139; twilio.com/en-us/flex/pricing; Flex Fair Usage Policy
