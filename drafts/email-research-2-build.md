# Report: Building on SendGrid

Research notes for the Twilio SendGrid Email onboarding booklet. Compiled 2026-12-11 from twilio.com/docs/sendgrid and twilio.com/docs/email (sendgrid.com/docs is retired). Where a page shows a `dateModified`, it is given as "mod YYYY-MM-DD".

Legend:
- **FLAG:** dated, deprecated, beta, new, or otherwise needs care
- **CONFLICT:** two docs pages disagree
- **UNVERIFIED:** from SDK READMEs or general knowledge, not confirmed on a docs page this session

---

## 0. The API surface at a glance

| Surface | Host / path | Auth | Notes |
|---|---|---|---|
| v3 Mail Send | `POST https://api.sendgrid.com/v3/mail/send` | `Authorization: Bearer <SG API key>` | Main send path. Returns 202 |
| v3 Mail Send (EU) | `POST https://api.eu.sendgrid.com/v3/mail/send` | EU subuser API key | Needs an EU subuser and an EU dedicated IP |
| SMTP Relay | `smtp.sendgrid.net` on 25/587/2525 (plain/TLS) or 465 (SSL) | user `apikey`, password = API key | X-SMTPAPI header for extras |
| Event Webhook | SendGrid POSTs to your URL | ECDSA signature and/or OAuth 2.0 | `/v3/user/webhooks/event/settings` |
| Inbound Parse | MX record pointing to `mx.sendgrid.net`, SendGrid POSTs to your URL | Security policy: ECDSA and/or OAuth | multipart/form-data |
| Templates | `/v3/templates` (+ `/versions`) | API key | Dynamic templates have `d-` IDs |
| Scheduled sends | `/v3/mail/batch`, `/v3/user/scheduled_sends` | API key | batch_id based |
| Suppressions | `/v3/asm/...`, `/v3/suppression/...` | API key | Six suppression types |
| Email Activity | `GET /v3/messages` | API key + paid add-on | 6 req/min. FLAG: overlaps with the new Email Logs |
| Email Logs | `/v3/logs`, `/v3/logs/{sg_message_id}` | API key | FLAG: newer API (mod 2026-10-23), 30-day retention for all customers |
| Stats | `/v3/stats`, `/v3/categories/stats`, etc. | API key | Category stats kept 13 months |
| Email Address Validation | `POST /v3/validations/email`, `/v3/validations/email/jobs` | **Separate** Validation API key | Pro/Premier only |
| Twilio Email API (separate product) | `POST https://comms.twilio.com/v1/Emails` | Twilio Basic auth (API key SID:secret, or Account SID:Auth Token) | Not SendGrid credentials. Liquid templating, 10k recipients |

Every v3 reference page lists two servers: `https://api.sendgrid.com` ("for global users and subusers") and `https://api.eu.sendgrid.com` ("for EU regional subusers"). Exceptions seen: the Email Activity, Email Validation and Activity CSV pages list only `api.sendgrid.com`. This matches the data-residency FAQ, which says EU subusers can't use Activity or Validation.

Common header: `on-behalf-of: <subuser username>` or `on-behalf-of: account-id <id>` lets a parent account's key act for a subuser. The docs warn: "use the Base URL that corresponds to the region of the account or Subuser you specify."

---

## 1. v3 Mail Send API

Sources: Mail Send reference (mod 2025-09-25), Mail Send overview, v3 Mail Send FAQ, Attachments page.

### 1.1 Request structure (top level)

| Field | Req? | Type / limits | Notes |
|---|---|---|---|
| `personalizations` | **Yes** | array, `maxItems: 1000` | Each one is "a mail envelope" |
| `from` | **Yes** | `{email, name}` | Must be a verified sender or on an authenticated domain. Unicode is not supported in `from` |
| `reply_to` | no | `{email, name}` | Mutually exclusive with `reply_to_list`. Sending both rejects the call |
| `reply_to_list` | no | array, max 1,000, unique | Invalid addresses are omitted over SMTP |
| `subject` | cond. | string, minLength 1 | Global subject. A personalization's subject overrides it |
| `content` | cond. | array of `{type, value}`, at least one | `text/plain` must come first if you include several types. Not needed when `template_id` is used |
| `attachments` | no | array of `{content (base64), filename, type, disposition, content_id}` | `content` and `filename` are required. `disposition` is `attachment` (default) or `inline`. `content_id` is used for inline/CID images |
| `template_id` | no | string | IDs starting with `d-` are dynamic templates (Handlebars). Other IDs are legacy templates (substitutions). The template's subject and content override what you send |
| `headers` | no | object | You can't set: `x-sg-id`, `x-sg-eid`, `received`, `dkim-signature`, `Content-Type`, `Content-Transfer-Encoding`, `To`, `From`, `Subject`, `Reply-To`, `CC`, `BCC` |
| `categories` | no | array of strings, `maxItems: 10`, unique, each ≤255 chars | Not PII (see 1.4) |
| `custom_args` | no | Total must be under 10,000 bytes | Personalization-level values override message-level ones. CONFLICT (minor): the reference types the message-level field as a string and the personalization-level field as an object |
| `send_at` | no | Unix timestamp | Max 72 hours in advance. A personalization-level value overrides it |
| `batch_id` | no | string | Groups sends so they can be cancelled or paused together (section 5) |
| `asm` | no | `{group_id (int, required), groups_to_display (≤25)}` | Unsubscribe group (section 8) |
| `ip_pool_name` | no | 2–64 chars | Dedicated IP pool |
| `mail_settings` | no | object | `bypass_list_management`, `bypass_spam_management`, `bypass_bounce_management`, `bypass_unsubscribe_management`, `footer {enable,text,html}`, `sandbox_mode {enable}` |
| `tracking_settings` | no | object | `click_tracking {enable, enable_text}`, `open_tracking {enable, substitution_tag}`, `subscription_tracking {enable, text, html, substitution_tag}`, `ganalytics {enable, utm_source, utm_medium, utm_term, utm_content, utm_campaign}` |

### 1.2 Personalization object fields

`to` (required; array of `{email, name}`), `cc`, `bcc` (each `maxItems: 1000`), `from` (per-envelope override), `subject`, `headers`, `substitutions` (legacy only; ≤100,000 bytes per personalization; don't combine with `d-` templates), `dynamic_template_data` (object for Handlebars with `d-` templates), `custom_args`, `send_at`.

- Each personalization becomes a separate message. Everyone in one personalization's `to`/`cc`/`bcc` sees the other recipients.
- For "one email per recipient, nobody sees anyone else", use one personalization per recipient. In Node use `sendMultiple`/`isMultiple`, in Python `is_multiple=True`.

### 1.3 Limits

| Limit | Value | Source |
|---|---|---|
| Total message size (headers + body + attachments) | **< 30 MB** | Mail Send overview; Attachments page |
| Recommended attachment size | ≤ 10 MB | Attachments page |
| Base64 encoding overhead | up to ~30% bigger | Attachments page |
| v2 Mail Send total size (legacy) | 20,480,000 bytes (~19.5 MB); attachments ≤7 MB recommended | Attachments page |
| Total recipients per request | **1,000** across all `to`+`cc`+`bcc` in all personalizations | Mail Send overview |
| Personalizations per request | 1,000 (`maxItems`) | Mail Send reference |
| Categories | 10 per message, ≤255 chars each | Reference; Categories page |
| custom_args | < 10,000 bytes total | Overview; Reference |
| substitutions | 100,000 bytes per personalization | Reference |
| send_at | ≤ 72 h ahead | Reference |
| asm.groups_to_display | 25 | Reference; Suppression Groups page |
| ip_pool_name | 2–64 chars | Reference |
| Request rate | "up to 10,000 requests per second to the endpoint" | v3 Mail Send FAQ |
| Gzip body | `Content-Encoding: gzip` only. Some high-volume accounts can enable it via support. The compressed file must also be < 30 MB | Overview |

- **CONFLICT:** The reference schema allows 1,000 personalizations and 1,000 each for `cc` and `bcc`. On its face that permits far more than 1,000 recipients. The overview caps total recipients at 1,000 across everything. **The overview's 1,000-total figure is the binding one.**
- **CONFLICT:** The v3 FAQ says "Each email you send may include up to 1000 recipients" without saying whether that's per request or per personalization.
- **FLAG:** The 30 MB figure appears on the overview and Attachments pages but not in the reference schema. The reference only lists a 413 "content too large" response.
- Plan-level sending volume caps still apply on top of the 10k rps endpoint limit.

### 1.4 PII warning (applies to categories and custom_args/unique_args)

"Categories and Unique Arguments will be stored as a 'Not PII' field … generally cannot be redacted or removed … may be visible to SendGrid employees, stored long-term, and may continue to be stored after you have left SendGrid's platform." Never put emails, names or account numbers here. Use opaque IDs instead.

### 1.5 Responses

| Code | Meaning |
|---|---|
| **202 Accepted** | Queued for delivery. Body is empty. Includes the **`X-Message-Id`** header |
| 200 OK | Only with `sandbox_mode.enable=true`: the request validated and nothing was sent |
| 400 | Invalid request. Body is `{"errors":[{"message","field","help"}], "id"?}`. SendGrid "will attempt to identify and return as many issues as possible" |
| 401 | Authorization required (bad or missing key) |
| 403 | Forbidden. Examples: the key lacks `mail.send`, an unverified sender, or the EU regional error |
| 404, 405 | Not found / method not allowed |
| 413 | Content too large (> 30 MB) |
| 429 | Rate limit hit (general v3 behavior) |
| 500 | Server error. Retry with backoff |

**X-Message-Id vs sg_message_id.** The 202 response's `X-Message-Id` header is the prefix of every `sg_message_id` the Event Webhook reports for that request. Example `sg_message_id`: `XBg2anf2TqCy6WXKQFhieQ.filter0905p1mdw1-4434-59E0C6FF-3.0`. The part before the first `.` matches `X-Message-Id`. A request with many personalizations shares one X-Message-Id, and each recipient gets a distinct suffix. Store X-Message-Id to correlate sends with webhook events. The glossary says to "store this X-Message-ID header data." The SendGrid Message ID is not the same as the RFC `Message-ID` header.

EU misconfiguration error: `"User is not authorized to send mail based on their regional attribute."` This fires when the key, endpoint or IP region don't match.

### 1.6 Rate limits (general v3)

- Every v3 response carries `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset` (Unix epoch). Going over returns 429 `{"errors":[{"field":null,"message":"too many requests"}]}`.
- Limits are per endpoint and per refresh period. The docs examples show 500 and 150, which are illustrative only.
- Some per-endpoint limits stated in the docs:
  - Mail Send: 10,000 rps
  - Email Activity API: 6 req/min
  - Activity CSV download: 1 per 12 h
  - Real-time validation: 7 req/s
  - Recipients' Data Erasure: 100 req/min, 5,000 addresses or 256 KB per request

### 1.7 Code samples

**curl**
```bash
curl -X POST https://api.sendgrid.com/v3/mail/send \
  -H "Authorization: Bearer $SENDGRID_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "personalizations": [{
      "to": [{"email": "ada@example.com", "name": "Ada"}],
      "custom_args": {"order_id": "A-1001"}
    }],
    "from": {"email": "orders@mail.example.com", "name": "Example Orders"},
    "reply_to": {"email": "support@example.com"},
    "subject": "Your order shipped",
    "content": [
      {"type": "text/plain", "value": "Your order shipped."},
      {"type": "text/html",  "value": "<p>Your order <strong>shipped</strong>.</p>"}
    ],
    "categories": ["transactional", "shipping"],
    "asm": {"group_id": 12345, "groups_to_display": [12345, 12346]},
    "tracking_settings": {"click_tracking": {"enable": true, "enable_text": false}}
  }' -i    # -i shows the X-Message-Id response header
```

**Node (@sendgrid/mail)**
```js
const sgMail = require('@sendgrid/mail');
sgMail.setApiKey(process.env.SENDGRID_API_KEY);
// sgMail.setDataResidency('eu'); // UNVERIFIED: SDK v8+ helper, points the client at api.eu.sendgrid.com (EU subuser key required)

const msg = {
  to: 'ada@example.com',
  from: { email: 'orders@mail.example.com', name: 'Example Orders' },
  templateId: 'd-0123456789abcdef0123456789abcdef', // dynamic template
  dynamicTemplateData: { first_name: 'Ada', order: { id: 'A-1001', items: [{ name: 'Mug', qty: 2 }] } },
  categories: ['transactional'],
  customArgs: { order_id: 'A-1001' },
  asm: { groupId: 12345 },
  mailSettings: { sandboxMode: { enable: process.env.NODE_ENV !== 'production' } },
};

try {
  const [res] = await sgMail.send(msg);
  console.log(res.statusCode, res.headers['x-message-id']); // 202 (200 in sandbox)
} catch (err) {
  console.error(err.code, err.response?.body?.errors);
}
// sgMail.sendMultiple(msg) with to: [a, b, c] gives each recipient their own personalization, so nobody sees the others
```

**Python (sendgrid)**
```python
import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Asm, Category, CustomArg

message = Mail(
    from_email=("orders@mail.example.com", "Example Orders"),
    to_emails="ada@example.com",
)
message.template_id = "d-0123456789abcdef0123456789abcdef"
message.dynamic_template_data = {"first_name": "Ada", "order": {"id": "A-1001"}}
message.category = Category("transactional")
message.custom_arg = CustomArg("order_id", "A-1001")
message.asm = Asm(12345)

sg = SendGridAPIClient(os.environ["SENDGRID_API_KEY"])
# sg.set_sendgrid_data_residency("eu")  # UNVERIFIED: sendgrid-python 6.11+ helper for the EU host
resp = sg.send(message)
print(resp.status_code, resp.headers.get("X-Message-Id"))
# Mail(..., to_emails=[...], is_multiple=True) gives one personalization per recipient
```

### 1.8 EU regional endpoint and data residency

Sources: Data Residency (EU) overview, FAQ, EU subuser how-to, Migrate subusers.

- What's covered: SendGrid stores and processes recipient PII, email content and event data in EU data centres. Both the EU APIs and SMTP are covered.
- Requirements (all three needed):
  1. An **EU regional subuser**, created with `"region": "eu", "include_region": true` on `POST /v3/subusers`
  2. An **EU dedicated IP**. Self-serve allows one new IP per month. Shared-IP customers must upgrade to Pro/Premier
  3. Sending through **`https://api.eu.sendgrid.com`** with the EU subuser's key
- Sending through the parent account or a global subuser, even on an EU IP, goes to the global endpoint and is **not** data-resident.
- Global IPs can't be linked to EU subusers.
- Existing subusers can't be migrated in place. You create new EU subusers and new API keys (keys can't be exported).
- The same domain can be used globally and in the EU, but it must be authenticated separately with "Make domain EU-pinned".
- EU subusers **can't use**: Marketing Campaigns, Activity (feed), Email Address Validation, or Geostats.
- Data may leave the EU for support requests, Point Delete, the Whitelist mail setting, or engineering troubleshooting.
- Pricing: core functionality is included in standard plans. Extra EU IPs cost extra.
- EU is the only region. Other regions are "being evaluated".
- **CONFLICT:** Every Webhooks API reference page says "Currently, data staged to be posted through the webhooks is stored in the US." The data-residency page says event data is stored in the EU. Treat webhook staging as US-resident unless Twilio confirms otherwise.
- **CONFLICT:** The Email Activity Feed page says "Twilio stores all Email Activity data in the United States." The newer Email Logs page says EU-subaccount logs "remain within EU-based infrastructure."
- **FLAG (EU SMTP host):** No EU SMTP hostname was found on twilio.com/docs this session. The overview just says "and SMTP." Confirm the hostname with Twilio before documenting one.

---

## 2. SMTP Relay

Sources: Integrating with the SMTP API (mod 2026-07-17), Getting started with SMTP (mod 2026-11-13), Building an X-SMTPAPI header (mod 2026-07-17).

- **Host:** `smtp.sendgrid.net`. Use the hostname, not IPs, because the IPs "occasionally change without notice."
- **Ports:** 25, 587 and 2525 (unencrypted or STARTTLS), and 465 (SSL). The docs recommend TLS on 587. 2525 helps where ISPs block 25/587.
  - **CONFLICT (scope):** The getting-started page mentions only 587. The integrating page lists all four.
- **Auth:** username is the literal string `apikey`, which base64-encodes to `YXBpa2V5`. The password is an API key with Mail Send permission. Watch for newline or whitespace in base64 strings, because "SMTP is a line-oriented protocol."
- **Connection limits:** up to 5,000 messages per SMTP connection and up to 10,000 concurrent connections from a single server.
- **Size:** 30 MB is the cited total size for the platform. The SMTP pages don't state a separate limit.
- **2FA:** If 2FA is on and you try username/password auth, you get `535 Authentication failed: Basic authentication is not allowed with 2FA enabled`.
- **X-SMTPAPI header:** a JSON object in one header that SendGrid strips and acts on. Keys:
  - `to` (array; each recipient gets an individual envelope)
  - `sub` (substitution arrays matched to `to` order)
  - `section` (FLAG: deprecated)
  - `category`
  - `unique_args` (the SMTP equivalent of `custom_args`)
  - `filters` (per-send app settings, e.g. `footer`, `clicktrack`, `opentrack`, `templates`, `bypass_list_management`)
  - `asm_group_id`, `asm_groups_to_display`
  - `send_at`, `send_each_at`, `batch_id`
  - `ip_pool`
- **X-SMTPAPI limits:**
  - Hard limit of 10,000 addresses in `to`. The recommended batch is ~1,000, or fewer if you use heavy substitutions.
  - Fold header lines to ≤1,000 characters, because MTAs can split longer lines and insert spaces.
  - Only one X-SMTPAPI header per message. If there are several, only the first is honored.
  - Don't combine multiple `RCPT TO`s with the header `to` field, because that duplicates sends.
  - Parse errors bounce to MAIL FROM.
  - Escape Unicode as `á`.
- **FLAG:** X-SMTPAPI does **not** support dynamic (`d-`) templates. Only legacy templates work, via `filters.templates.settings.template_id`. For dynamic templates use v3 Mail Send.

```json
{"to":["a@example.com","b@example.com"],
 "sub":{"%name%":["Ann","Bob"]},
 "category":["Orders"],
 "unique_args":{"orderNumber":"12345"},
 "asm_group_id":1,
 "send_at":1409348513,
 "filters":{"footer":{"settings":{"enable":1,"text/plain":"Thanks"}}}}
```

---

## 3. API keys and authentication

Sources: API Keys API reference, Authentication page, Upgrade-to-API-keys page, 2FA page, Validation overview.

- **Types:**
  - **Full Access**: all GET/POST/PUT/PATCH/DELETE except billing and Email Address Validation
  - **Restricted Access**: chosen scopes
  - **Billing Access**: billing endpoints only
  - A separate **Email Address Validation Access** key is needed for Validation. It's visible only on Pro/Premier
  - **CONFLICT (naming):** The API reference calls the scoped type "Custom Access." The UI and setup docs call it "Restricted Access." They're the same thing.
- **Format:** keys start with `SG.` and are **69 characters** long. "Twilio can't make exceptions for third-party infrastructure unable to support a key of 69 characters."
- **Limit:** 100 API keys per account. Creating the 101st returns `403`.
- **First key:** must be created in the UI. After that, `POST /v3/api_keys` with `{name, scopes[]}`. **Leaving out `scopes` creates a Full Access key**, which is a gotcha.
- **Shown once:** the key is returned only at creation and can't be retrieved later. The `GET` endpoints return names and IDs only. `DELETE /v3/api_keys/{id}` revokes a key "after some small propagation delay."
- **Scopes:** examples include `mail.send`, `suppression.*`, `asm.*`, `templates.*`, `user.webhooks.*` and `recipients.erasejob.*`. `GET /v3/scopes` lists your key's scopes.
- **Auth header:** `Authorization: Bearer <key>` for v3. Basic auth is used only where the username is `apikey` (SMTP).
- **2FA:** "Twilio SendGrid requires enabling two-factor authentication (2FA) for all users." **All endpoints reject new API requests and SMTP configs that use username/password Basic auth.** With 2FA on, Basic username/password returns `invalid authentication method` (API) or `535 ...` (SMTP). Twilio Unified Login users manage 2FA in the Twilio Console instead. TFA codes are 7 digits.
- **Best practices from the docs:**
  - Least privilege: a send-only key gets only Mail Send (`mail.send`) access
  - Keep keys in env vars or a secrets manager
  - Test the switch to keys in staging
  - Upgrade mail/send integrations first
  - Rotate a key by creating a new one, deploying it, then deleting the old one. Keys can be revoked without touching account credentials
  - Never call Validation (or any keyed API) from client-side JS
- FLAG: In SendGrid, "API key" means an `SG.` string. In the Twilio Email API, "API key" means a Twilio `SK…` SID plus a secret. They aren't interchangeable.

---

## 4. Dynamic templates (and legacy templates)

Sources: How to send with dynamic templates (mod 2026-05-13), Using Handlebars (mod 2025-09-25), Transactional Templates Versions API, Legacy templates page (mod 2026-10-08).

### 4.1 Model

- **Template**: a container with an ID. Dynamic IDs are `d-` plus 32 hex characters in practice.
  - **CONFLICT:** The how-to page says "`d-` followed by 62 hexadecimal characters." Real IDs are `d-` + 32 hex. Don't validate on length.
- **Versions**: each has its own subject, preheader, HTML/plain content, and Design or Code editor. Exactly one version is **active** (UI: "Make Active"; API: `POST /v3/templates/{id}/versions/{vid}/activate`). Mail Send always uses the active version.
- List dynamic templates with `GET /v3/templates?generations=dynamic` (or `legacy`, or `legacy,dynamic`).
- **Limits:**
  - "Each user can have up to 300 versions across all templates" (Versions API).
  - The legacy page says the combination of templates and versions is limited to 300 per user ID.
  - Templates are account- and subuser-specific. A parent's templates aren't visible to subusers.
  - FLAG: The how-to page mentions hitting "your template limit" and a support article for raising it, so the limit can be raised.
- **Test data:** the editor has a Test Data JSON pane for previewing. The docs warn that Preview mis-renders coerced comparisons, so check real sends.
- **Send:** `template_id: "d-..."` + `personalizations[].dynamic_template_data`. Subject, preheader, text and HTML all support Handlebars. If the template version defines a subject, it overrides the request's `subject`.
- Don't mix `substitutions` with `d-` templates (reference).
- FLAG (unverified limit): No `dynamic_template_data` size limit was found on the docs this session.

### 4.2 Handlebars helpers supported (SendGrid subset: "most but not all")

| Helper | Syntax |
|---|---|
| Variable | `{{first_name}}`, deep `{{user.profile.firstName}}` (renders empty if missing) |
| Unescaped | `{{{html_snippet}}}`. Also used in subject lines containing `'`, `"`, `&` |
| Default | `{{insert name "default=Customer"}}` |
| formatDate | `{{formatDate timeStamp "MMMM DD, YYYY"}}` or `{{formatDate timeStamp dateFormat timezoneOffset}}`. Epoch or ISO8601 input. Tokens: YYYY, MMMM, DD, dddd, h, mm, ss, A, Z/ZZ |
| if / else if / else | `{{#if a}}…{{else if b}}…{{else}}…{{/if}}` |
| unless | `{{#unless user.active}}…{{/unless}}` |
| equals / notEquals | `{{#equals code winningCode}}…{{else}}…{{/equals}}`. **Type-coercing**: `3` equals `"3"` |
| greaterThan / lessThan | `{{#greaterThan scoreOne scoreTwo}}…{{/greaterThan}}` |
| and / or | `{{#and a b}}…{{/and}}`, `{{#or a b}}…{{/or}}`. Both support `{{else}}` |
| length | `{{length cartItems}}`. String chars, array items, else 0. Combines as `{{#greaterThan (length cartItems) 0}}` |
| each | `{{#each items}}{{this.name}}{{/each}}` |
| @root | `{{@root.supportPhone}}` reaches top-level data inside a block |

- Truthiness: `""`, `0` and `0.0` are false. Non-empty strings and non-zero numbers (including negatives) are true.
- FLAG: `with` and other stock Handlebars helpers aren't documented. Don't promise them.
- Doc errata: one example writes `notequals` in lowercase, and there are sample output typos.

### 4.3 Legacy templates

- Legacy transactional templates use the `-subject-`/`-body-` style plus `substitutions` (`%name%`, `-name-`). They're the only template type usable over SMTP/X-SMTPAPI and v2 (`filters.templates`).
- The old "Template" mail setting (`/v3/mail_settings/template`, which wraps HTML around content) is the original Template App. FLAG: the docs call it "legacy" and recommend migrating ("Migrating from Legacy Templates").
- Legacy Marketing Campaigns API pages are labelled "obsolete."
- FLAG: v2 Mail Send (`/api/mail.send.json`) is still documented as an option "for customers who are unable to use the Web API v3." It's legacy, with a lower ~19.5 MB size cap.

```html
<!-- dynamic template body snippet -->
<p>Hi {{insert first_name "default=there"}},</p>
{{#if order.items}}
<ul>{{#each order.items}}<li>{{this.qty}} × {{this.name}}</li>{{/each}}</ul>
{{else}}<p>No items.</p>{{/if}}
<p>Shipped {{formatDate order.shipped_at "MMMM DD, YYYY"}}</p>
```

---

## 5. Scheduling and cancelling sends

Sources: Cancel Scheduled Sends API reference; Stopping a scheduled send.

1. **Create a batch ID** with `POST /v3/mail/batch`, which returns `{"batch_id": "..."}`. You can validate one with `GET /v3/mail/batch/{batch_id}`. That returns 200 if the ID exists, even if it hasn't been assigned to a send.
2. **Send** with `send_at` (Unix, ≤72 h ahead) and `batch_id`. Many Mail Send requests can share one batch_id.
3. **Pause or cancel** with `POST /v3/user/scheduled_sends` and body `{"batch_id": "...", "status": "pause" | "cancel"}`. Returns `201`, no body.
4. **Change the status** with `PATCH /v3/user/scheduled_sends/{batch_id}`. **Resume** (remove the pause/cancel) with `DELETE /v3/user/scheduled_sends/{batch_id}`. List all with `GET /v3/user/scheduled_sends`, or one with `GET .../{batch_id}`.

Rules:
- You can't pause or cancel more than **10 different batches at one time**. Going over returns 400.
- You must pause or cancel **no later than 10 minutes before** `send_at`. "Scheduled sends cancelled less than 10 minutes before the scheduled time are not guaranteed to be cancelled."
- When a **cancelled** batch reaches `send_at`, its messages are discarded.
- When a **paused** batch reaches `send_at`, its messages are held. If it's still paused **72 hours after** `send_at`, the messages are discarded as **Expired**. Resuming delivers them.
- Setting a status on a batch that already has one returns 400. Use PATCH instead.
- Marketing Campaigns Single Sends aren't bound by the 72 h limit and are unscheduled in the UI.
- Twilio Email API comparison: `schedule.sendAt` (RFC 3339), up to **7 days** ahead (section 12).

```bash
BATCH=$(curl -s -X POST https://api.sendgrid.com/v3/mail/batch -H "Authorization: Bearer $SENDGRID_API_KEY" | jq -r .batch_id)
# ...send with "send_at": <unix>, "batch_id": "$BATCH"...
curl -X POST https://api.sendgrid.com/v3/user/scheduled_sends \
  -H "Authorization: Bearer $SENDGRID_API_KEY" -H "Content-Type: application/json" \
  -d "{\"batch_id\":\"$BATCH\",\"status\":\"cancel\"}"
```

---

## 6. Sandbox mode and safe testing

Source: Sandbox Mode page; Safely Test Your Sending Speed.

- Set `"mail_settings": {"sandbox_mode": {"enable": true}}`. Use a real boolean: the quoted string `"true"` errors with "The sandbox mode enable param should be a boolean value."
- It validates form, type and shape: each parameter and the JSON structure.
- If a `template_id` is present, SendGrid assumes the template supplies subject and body and **doesn't validate the template content**.
- A valid request returns **200 OK**, not 202. Nothing is delivered, **no Event Webhook or Email Activity events are generated, and no credits are used.**
- Sandbox mode exists only on Mail Send.
- For load and speed tests, send to `anything@sink.sendgrid.net`. Mail is accepted and then deleted, and it **does consume credits**. It doesn't count toward IP warmup.

---

## 7. Event Webhook

Sources: Event Webhook reference (mod 2026-11-05), Event Webhook overview (mod 2026-07-23), Getting started (mod 2026-07-23), Security features (mod 2026-07-23), Webhooks API pages, Deferrals concept page.

### 7.1 Event types

**Delivery events** (common fields: `email`, `event`, `timestamp`, `smtp-id`, `sg_event_id`, `sg_message_id`, `category`, `asm_group_id`, `unique_args`/custom args merged at top level, `marketing_campaign_id`, `marketing_campaign_name`):

| `event` | Meaning | Extra fields |
|---|---|---|
| `processed` | SendGrid accepted the message and can deliver it | `pool {name, id}` |
| `dropped` | SendGrid won't attempt delivery | `reason`, `status` |
| `delivered` | The receiving server accepted it (250) | `ip`, `response`, `tls` |
| `deferred` | Temporary rejection by the receiver. Retried | `attempt`, `reason`, `response` |
| `bounce` with `type: "bounce"` | Hard bounce: permanent rejection | `bounce_classification`, `reason`, `status`, `tls`, `type` |
| `bounce` with `type: "blocked"` | Soft bounce or block: can't accept now | same as bounce |

Drop reasons: Invalid SMTPAPI header, Unsubscribed Address, Bounced Address, Spam Reporting Address, Invalid (suppressed malformed/deprecated/typo domains), Group Unsubscribe, Invalid Template, Template Render Failure, Domain is not allowed, Expired.

**Bounce classifications** (`bounce_classification`): Invalid Address, Technical, Content, Reputation, Frequency/Volume, Mailbox Unavailable, Unclassified.

**Engagement events** (common fields: `email`, `event`, `timestamp`, `sg_event_id`, `sg_message_id`, `unique_args`, `marketing_campaign_*`; `category` on most):

| `event` | Requires | Extra fields |
|---|---|---|
| `open` | Open tracking (pixel) | `sg_machine_open` (bool), `ip`, `useragent`, `asm_group_id` |
| `click` | Click tracking | `url`, `url_offset {index, type}`, `ip`, `useragent`, `asm_group_id` |
| `spamreport` | ISP feedback loop | core fields |
| `unsubscribe` | Subscription tracking (global "Opt Out of All") | core fields + `category` |
| `group_unsubscribe` | ASM group link or preferences page | `asm_group_id`, `ip`, `useragent`, `url` |
| `group_resubscribe` | Preferences page | `asm_group_id`, `ip`, `useragent`, `url` |

**Account events:** `account_status_change` with `type` ∈ `compliance_suspend`, `compliance_deactivate`, `compliance_ban`, `reactivate`. This is opt-in per webhook (`account_status_change: true`). To see the field, call `GET .../settings/all?include=account_status_change`.
- `compliance_suspend`: mail is queued and then bounces.
- `compliance_deactivate`: queues are deleted and the user is banned after 48 h.
- `compliance_ban`: also removes console access, IPs and billing.

**Machine opens / Apple MPP:** `sg_machine_open: true` means the open came from a recipient using Apple Mail Privacy Protection (a proxy prefetch). `false` means a conventional open. Filter on it when computing human open rates.

**Marketing Campaigns fields:** `singlesend_id`, `singlesend_name`, `marketing_campaign_version` (A/B letter), and `marketing_campaign_split_id`. Legacy Marketing Email unsubscribes include a `newsletter` object.

**Field notes:**
- `sg_event_id` is unique per event and is the **dedupe key**. **CONFLICT:** the reference table says IDs are ≤100 chars, the reference detail says they "can exceed 100 characters", and the overview says "a string up to 100 characters that is Base64url encoded." Size the DB column generously.
- `sg_message_id` is missing on delayed/asynchronous bounces. Its prefix equals `X-Message-Id`.
- `smtp-id` is the ID attached by the originating system.
- `timestamp` is Unix seconds. The reference types it as String, but examples show integers.
- `attempt` is typed Integer, but examples show `"5"`.
- `status` uses `X.Y.Z` SMTP enhanced codes.
- `ip`: the sending IP on delivered events and the recipient IP on open/click. It's absent on bounces and deferrals.
- `url_offset` is typed Integer, but examples show `{index, type}`.
- `custom_args` (v3) and `unique_args` (SMTP/v2) are merged into the top level of the event. Reserved keys like `event` and `email` win over your values. Note that the **Email Logs** schema does NOT merge them; it nests them under `custom_args` to avoid collisions.
- **CONFLICT:** the `event` enum lists `spam report` with a space. The payload uses `spamreport`, so match on `spamreport`.

### 7.2 Delivery mechanics

- **Batching:** "Events post within approximately 30 seconds or when the batch size reaches 768 kilobytes." Batching is per server, so high-volume senders can see "tens or even hundreds of posts per second." Each POST body is a **JSON array** of events. Load-test your receiver.
- **Retries:** anything other than a 2xx response is retried "at increasing intervals for up to **24 hours** after the event occurs." The window is rolling and per event. The Test endpoint uses different retry logic.
- **Duplicates happen.** Dedupe on `sg_event_id`. Ordering isn't guaranteed (the docs are silent), so sort by `timestamp`.
- No redirects are followed. HTTPS needs TLS 1.2. Don't IP-allowlist, because SendGrid IPs change.
- **Thin receiver pattern:** verify the request, enqueue it, and return 2xx fast.
- **Deferral retry (sending side):** SendGrid retries deferred mail for up to **72 hours** with exponential backoff. **CONFLICT on the end state:**
  - The Deferrals concept page says after 72 h the event "changes status to `blocked`."
  - The "Expired" glossary says it shows as `Bounced - Expired`.
  - The drop-reason list has `Expired`.
  - Handle all three.
- **End-to-end time** = `delivered.timestamp − processed.timestamp`. Use it to judge whether deferrals actually hurt.

### 7.3 Multiple webhooks

- The number allowed depends on the plan. `GET /v3/user/webhooks/event/settings/all` returns **`max_allowed`** plus a `webhooks[]` array. The docs give an example of "five Webhooks" on one plan and "two" after a downgrade, but no table.
- On downgrade, the newest webhooks (by Created Date) are auto-disabled and **not** re-enabled on upgrade. Disabled webhooks still count toward the limit. A Created Date of "-" means the webhook predates multi-webhook support.
- Each webhook has an `id`, an optional non-unique `friendly_name`, its own URL (two webhooks can't share a URL), its own event toggles, and its own security.
- Endpoints:

| Action | Method and path |
|---|---|
| Create | `POST /v3/user/webhooks/event/settings` |
| Get | `GET .../settings/{id}`. With no id, returns the **oldest** webhook |
| Update | `PATCH .../settings/{id}` |
| Delete | `DELETE .../settings/{id}` |
| List all | `GET .../settings/all` |
| Toggle signature | `PATCH .../settings/signed/{id}` |
| Get public key | `GET .../settings/signed/{id}` |
| Test | `POST /v3/user/webhooks/event/test` |

- Signature verification **can't be enabled at create time**. Use the signed endpoint afterwards. OAuth *can* be set at create time with `oauth_client_id`, `oauth_client_secret` and `oauth_token_url`.
- FLAG: The overview notes SDK support for multiple webhooks is "not universal." It names Java and Python as supporting it.

### 7.4 Security

**Signed Event Webhook (ECDSA):**
- Headers: `X-Twilio-Email-Event-Webhook-Signature` (base64 ASN.1 DER ECDSA signature) and `X-Twilio-Email-Event-Webhook-Timestamp`.
- Verify by taking a SHA-256 over `timestamp + raw_body` (raw bytes) and checking it with the webhook's public key, which you get from the UI after saving or from the signed-settings GET.
- **Use the raw body.** Re-serializing the JSON breaks verification.
- Clicking "Test Integration" before you save doesn't test signing, because the keys don't exist yet.
- Helper packages exist for Node (`@sendgrid/eventwebhook`), Python (`sendgrid.helpers.eventwebhook`), C#, Go, Java, PHP and Ruby. The docs page's inline samples are Go only.

**OAuth 2.0 (client credentials):**
- Configure Client ID, Client Secret (stored, sent once) and Token URL (e.g. Okta). SendGrid fetches a token and sends `Authorization: Bearer <token>`. "It is your responsibility to verify the access token."
- For a bad or expired token, return 4xx with `invalid_request`, `invalid_token` or `insufficient_scope`. SendGrid will then refresh the token and retry.
- One OAuth configuration can be shared across webhooks.
- Signing and OAuth can be used together.

```js
// Node: Express raw body + @sendgrid/eventwebhook
const express = require('express');
const { EventWebhook, EventWebhookHeader } = require('@sendgrid/eventwebhook');
const app = express();
const ew = new EventWebhook();
const key = ew.convertPublicKeyToECDSA(process.env.SG_WEBHOOK_PUBLIC_KEY);

app.post('/sg/events', express.raw({ type: 'application/json' }), (req, res) => {
  const sig = req.get(EventWebhookHeader.SIGNATURE());
  const ts  = req.get(EventWebhookHeader.TIMESTAMP());
  if (!ew.verifySignature(key, req.body, sig, ts)) return res.sendStatus(403);
  const events = JSON.parse(req.body);          // array
  queue.push(...events);                          // dedupe on sg_event_id downstream
  res.sendStatus(204);
});
```

```python
# Python: Flask + sendgrid.helpers.eventwebhook
from flask import Flask, request, abort
from sendgrid.helpers.eventwebhook import EventWebhook, EventWebhookHeader
app = Flask(__name__)
ew = EventWebhook()
key = ew.convert_public_key_to_ecdsa(os.environ["SG_WEBHOOK_PUBLIC_KEY"])

@app.post("/sg/events")
def events():
    sig = request.headers.get(EventWebhookHeader.SIGNATURE)
    ts = request.headers.get(EventWebhookHeader.TIMESTAMP)
    if not ew.verify_signature(request.get_data(as_text=True), sig, ts, key):
        abort(403)
    for e in request.get_json():
        enqueue(e)            # key on e["sg_event_id"]
    return "", 204
```

---

## 8. Suppressions

Sources: Suppressions index (mod 2026-08-26), Suppression Groups page, Unsubscribe Groups API, Global Suppressions API, Bounces page (mod 2026-11-13), Mail Settings page, Bounce Purge API.

### 8.1 The six suppression types

| Type | Who rejects | Future sends suppressed? | Event / drop reason | API |
|---|---|---|---|---|
| **Block** | Receiving server: IP or content issue, temporary | **No**, kept as a record only | `bounce` with `type: blocked` | `/v3/suppression/blocks` |
| **Bounce** | Receiving server: bad address | **Yes** | `bounce` → later `dropped: Bounced Address` | `/v3/suppression/bounces` |
| **Invalid Email** | Malformed, or the server says the address doesn't exist | **Yes** | `dropped: Invalid` | `/v3/suppression/invalid_emails` |
| **Spam Report** | The recipient, via ISP FBL | **Yes** | `spamreport` → `dropped: Spam Reporting Address` | `/v3/suppression/spam_reports` |
| **Global Unsubscribe** | The recipient: opt out of everything | **Yes**, all mail | `unsubscribe` → `dropped: Unsubscribed Address` | `/v3/asm/suppressions/global` (also `/v3/suppression/unsubscribes`) |
| **Group Unsubscribe** | The recipient: one group only | **Yes**, for mail tagged with that `asm.group_id` | `group_unsubscribe` → `dropped: Group Unsubscribe` | `/v3/asm/groups/{id}/suppressions` |

- Each attempted send to a suppressed address still **consumes one credit**.
- Repeat bounces: an address that bounced is logged, and any later send is suppressed.
- Address Allow List mail setting: addresses or domains listed there are never suppressed, and bounces, blocks and unsubscribes for them are ignored.

### 8.2 Unsubscribe groups (ASM)

- Up to **200** suppression groups per account. `name` ≤30 chars and `description` ≤100 chars are both required and shown to recipients. One group can be `is_default`.
- One group per send, set with `asm.group_id` (an integer, not a string). **Wait ~1 minute after creating a group before using it.**
- `asm.groups_to_display` takes ≤25 groups for the Manage Preferences page. If you leave it out, the default groups show.
- The `<%asm_group_unsubscribe_raw_url%>`, `<%asm_preferences_raw_url%>` and `<%asm_global_unsubscribe_raw_url%>` substitution tags (and the Code/Design editor modules) insert the links. UNVERIFIED tag names: they're standard in SendGrid but weren't re-read this session.
- Deleting a group: anyone who then uses one-click unsubscribe on mail from that group lands on the **global** list. Deleting also removes the group's suppressions, so mail resumes to those addresses.
- Subscription Tracking (`tracking_settings.subscription_tracking`) is the simpler global-only alternative. The docs recommend ASM for granularity.

### 8.3 Bypass filters (mail_settings)

| Filter | What it bypasses | Notes |
|---|---|---|
| `bypass_list_management` | **All** lists (bounce, spam, global unsub, group unsub) | Can't be combined with the others. SMTP: `filters.bypass_list_management.settings.enable=1` |
| `bypass_spam_management` | Spam reports | v3 only |
| `bypass_bounce_management` | Bounces | v3 only |
| `bypass_unsubscribe_management` | Global unsubscribes **only**, not group | v3 only |

Use these only for mandatory notices, e.g. regulatory, password reset, or legal. They're all off by default.
- **CONFLICT:** The Suppressions index page's bypass matrix contradicts the reference. It shows the unsubscribe filter ignoring bounces and the bounce filter ignoring global unsubscribes. Trust the Mail Send reference description above.

### 8.4 Deleting and purging

- **Delete one:** `DELETE /v3/suppression/{bounces|blocks|spam_reports|invalid_emails}/{email}`, `DELETE /v3/asm/suppressions/global/{email}`, or `DELETE /v3/asm/groups/{group_id}/suppressions/{email}`.
- **Delete many:** `DELETE` on the collection with `{"emails":[...]}` or `{"delete_all": true}`.
- The docs say to delete only when the recipient has re-opted-in or the underlying problem is fixed.
- **Add to global:** `POST /v3/asm/suppressions/global` with `{"recipient_emails":[...]}` returns 201.
- **Bounce Purge** (`PATCH /v3/mail_settings/bounce_purge` with `{enabled, soft_bounces, hard_bounces}`): auto-deletes bounce-list entries older than N days, for soft and hard bounces separately. The range is 1–3650 days. Empty values are ignored.
- **Forward Bounce Messages / Forward Spam** settings email you copies.
- **FLAG:** The BCC mail setting is "removed" (a retired setting).

---

## 9. Email Activity Feed API, Email Logs API, Stats and Categories

### 9.1 Email Activity (Feed) API

Sources: Email Activity API reference; Email Activity Feed UI page; Getting started with the Activity API.

- **Access:** requires buying the **Email Activity history add-on** (Account Details → Your Products → Add-ons). With it, the feed retains **up to 30 days**.
- Endpoints:
  - `GET /v3/messages?query=...&limit=N` (limit 1–1000, default 10; up to **160 filter conditions** per query)
  - `GET /v3/messages/{msg_id}`
  - `POST /v3/messages/download` (CSV of the last 30 days, max **1M events**, **1 request per 12 h**, emailed link expires in 3 days)
- **Rate limit:** 6 requests/min, with 429 above that.
- **Query syntax:** URL-encoded SQL-like expressions, e.g. `to_email="x@y.com"`, `status="delivered"`, `(Contains(events,"processed"))`, `(Contains(categories,"x"))`, `(unique_args['k']="v")`, `outbound_ip=`, `last_event_time>TIMESTAMP "2017-11-07T23:13:58Z"`, `asm_group_id=`, `api_key_id=`, `teammate=`. Compound queries use AND/OR.
- All Email Activity data is stored in the US. EU subusers can't use Activity. Reseller and extra-high-volume accounts only get Legacy Email Activity.
- **FLAG (retention without add-on):** No docs page this session stated the base (non-add-on) retention. Historically it was ~3 days. Treat as UNVERIFIED.

### 9.2 Email Logs API (FLAG: newer, mod 2026-10-23)

- `POST /v3/logs` filters all messages (JSON body containing a query string). `GET /v3/logs/{sg_message_id}` returns the event history for one message.
- "All email customers will have access to **30 days** of email event history. There are **no options to extend** the data retention period beyond 30 days."
- No pagination; use `limit`. Matching is case-sensitive except `containsAll`.
- EU-subaccount logs stay in the EU.
- The response "aligns with the Event Webhook data" but nests `custom_args` rather than merging them.
- **CONFLICT / FLAG:** Email Logs appears to give every customer 30-day event history, while the Email Activity API still says it requires a paid add-on. The docs don't say whether Email Logs replaces the Activity API. Confirm with the product team before the booklet tells customers which one to build on.
- **FLAG:** A related new UI, **Email Insights** (mod 2026-11-05), keeps aggregates for 13 months. "History starts on August 20, 2026." Older ranges show no data. Its "View Logs" drill-down isn't available for older ranges.

### 9.3 Stats API

- Endpoints:
  - `GET /v3/stats?start_date=YYYY-MM-DD&end_date=&aggregated_by=day|week|month` (global)
  - `/v3/categories/stats?categories=a&categories=b` (≤10 categories per call)
  - `/v3/categories/stats/sums`
  - `/v3/subusers/stats`
  - `/v3/mailbox_providers/stats`, `/v3/browsers/stats`, `/v3/devices/stats`, `/v3/clients/stats`, `/v3/geo/stats`
- Metrics: `requests`, `processed`, `delivered`, `deferred`, `bounces`, `bounce_drops`, `blocks`, `invalid_emails`, `opens`, `unique_opens`, `clicks`, `unique_clicks`, `spam_reports`, `spam_report_drops`, `unsubscribes`, `unsubscribe_drops`.
- The Unsubscribes metric counts **global** unsubscribes only; group unsubscribes aren't included.
- Global stats aren't aggregated across parent and subusers.
- Sent, bounces and spam reports are always tracked. Opens, clicks and unsubscribes need the matching tracking settings turned on.

### 9.4 Category stats limits

- 10 categories per message. The docs recommend ≤~100 unique categories in total. A high rate of unique categories can **slow message processing**.
- Stored category stats per day: **1,000** on paid plans and **100** on free plans. Beyond that, the top-N categories by volume are kept and the rest are **permanently deleted** on a 7-day rolling basis. Everything is available for the first 7 days, then trimming starts from day 8.
- Category stats are available for the previous **13 months**.
- Use `custom_args` for unique identifiers, not categories.

---

## 10. Email Address Validation API

Sources: Real-time validation overview; Bulk validation overview; Validate an email reference.

- **Plans:** Email API **Pro and Premier** only. You need a **separate API key** with "Email Address Validation Access". Full Access keys exclude Validation. Not available to EU subusers. Only the `api.sendgrid.com` server is listed.
- **Real-time:** `POST /v3/validations/email` with `{"email": "...", "source": "signup"}` (`source` is an optional one-word tag). Rate limit **7 req/s**. One address per call.
  - Call it server-side only, never from browser JS.
  - Don't let it block form submission if it's slow or down.
- **Response:** `result.{email, verdict, score, local, host, suggestion, checks, source, ip_address}`.
  - `verdict` ∈ `Valid` | `Risky` | `Invalid`.
  - `score` is 0–1, the likelihood the address is valid.
  - `checks.domain.{has_valid_address_syntax, has_mx_or_a_record, is_suspected_disposable_address}`
  - `checks.local_part.is_suspected_role_address`
  - `checks.additional.{has_known_bounces, has_suspected_bounces}`
  - `suggestion` gives typo fixes, e.g. gmial.com → gmail.com.
  - Calibrated for few false negatives. Role and disposable addresses come back as Risky at about 0.5.
- **Bulk:** `PUT /v3/validations/email/jobs` with `{"file_type":"csv"}` (or zip) returns a presigned upload URL and headers. You then upload the CSV. It must have a single `emails` column, be **< 50 MB**, and hold **< 1M** addresses. Throughput is ~**350 addresses/s**. Results are emailed to the account address. `GET /v3/validations/email/jobs` and `GET .../jobs/{job_id}` show status.

```python
sg = SendGridAPIClient(os.environ["SENDGRID_VALIDATION_KEY"])  # validation-scoped key
r = sg.client.validations.email.post(request_body={"email": "ada@gmial.com", "source": "signup"})
```

---

## 11. Inbound Parse Webhook

Sources: Inbound Email Parse Webhook page; Setting up the Inbound Parse Webhook (mod 2026-10-08); Securing your Parse webhooks (mod 2026-10-07).

- **DNS:** create an **MX record** for a dedicated subdomain (e.g. `parse.example.com`) with **priority 10 → `mx.sendgrid.net`**. Add a trailing dot if your DNS provider appends the zone. Example: `parse. MX 3600 mx.sendgrid.net.`
  - Use a hostname that does nothing except parse mail.
  - Don't repoint your root MX, or normal mail stops.
  - Don't change the record afterwards.
  - The hostname/domain combination must be unique.
- **Only authenticated domains** may be used. If the receiving domain matches your authenticated sending domain, **disable Automatic Security**. Otherwise messages "bounce in an infinite loop."
- **Config:** Settings → Inbound Parse → Add Host & URL, or the API: `POST /v3/user/webhooks/parse/settings` with `{hostname, url, spam_check, send_raw}`.
- The URL must be publicly reachable. **Redirects aren't followed.**
- Local parts `abuse`, `postmaster` and `unsubscribe` can't be used for testing.
- **Parsed (default) payload,** multipart/form-data:
  - `headers`, `dkim`, `content-ids`, `to`, `from`, `cc`, `subject`, `text`, `html`, `sender_ip`, `envelope` (JSON `{from, to[]}`)
  - `attachments` (a count), `attachment-info` (JSON of `attachmentN.{filename,type,content-id}`), plus a file part for each attachment
  - `charsets` (JSON; headers are decoded to UTF-8), `SPF`, `spam_report`, `spam_score`
- **Raw (`send_raw: true`, "POST the raw, full MIME message"):** `email` (the full MIME string including attachments) plus `dkim`, `to`, `from`, `subject`, `sender_ip`, `envelope`, `charsets`, `SPF`, `spam_score`, `spam_report`. There are no separate text, html or attachment fields.
- **Spam check:** applies only to messages ≤2.5 MB. Larger messages are marked not-spam.
- **Size:** total message plus attachments up to **30 MB**.
- **Retries:** a 5xx response is queued and retried. Return 2xx to stop the retries. Messages that can't be delivered after **3 days** are dropped without notice.
  - **CONFLICT (minor):** One page says only 5XX responses are retried. The same page also says any non-2xx is treated as failure.
- **Security (FLAG: newer):** create a security policy with `POST /v3/user/webhooks/security/policies` and `{name, oauth{client_id, client_secret, token_url, scopes}, signature{enabled}}`. At least one of the two is required.
  - Attach it with `PATCH /v3/user/webhooks/parse/settings/{hostname}` and `{"security_policy": "<id>"}`.
  - Requests then carry `Authorization: Bearer …` and/or `X-Twilio-Email-Event-Webhook-Signature`/`-Timestamp`. The header names are the same as the Event Webhook's.
  - Verify against the **raw multipart body**. Frameworks that auto-parse multipart break the signature.
  - Store the public key locally rather than fetching it per request.
- Stats: Parse Webhook Stats API (`/v3/user/webhooks/parse/stats`).

---

## 12. Twilio Email API (separate product, not SendGrid)

Sources: twilio.com/docs/email (mod 2026-08-20), API overview (mod 2026-07-17), Getting started (mod 2026-08-20), Email resource reference `/docs/email/api/reference/mail-send-resource` (mod 2026-06-05), Status codes (mod 2026-05-06), Domains (mod 2026-09-25).

**What it is:** Twilio-native transactional and marketing email under the Twilio Console (Communications → Email). It uses Twilio account credentials, not SendGrid `SG.` keys, and the host `comms.twilio.com`, which it shares with Twilio Bulk Messaging `/v1/Messages`. The docs landing page cross-links "SendGrid Email: Full-featured email platform with templates, analytics, and SMTP relay" as a related product.
- The Email resource reserves the same non-overridable headers as SendGrid (`x-sg-id`, `x-sg-eid`, …). That suggests shared infrastructure, but this is an inference; the docs never say so.

**Status:** **FLAG:** No beta/GA label appears on any Email page seen. The Twilio developer-kit skills describe it as distinct from SendGrid. Confirm GA status with Twilio.

**Auth:** HTTP Basic.
- **CONFLICT:** The Getting started page and the landing-page curl use `-u $TWILIO_API_KEY:$TWILIO_API_SECRET`. The Email resource reference uses `-u $TWILIO_ACCOUNT_SID:$TWILIO_AUTH_TOKEN`. Both are standard Twilio Basic auth. Prefer API key/secret in production.

**Prerequisites:** a verified sender or authenticated domain in the Twilio Console that matches the `from` domain.
- Domain setup is under Console → Communications → Email → Domains. Automated DNS setup goes through Entri/Domain Connect, with a manual fallback.
- Options: custom return path, custom DKIM selector, Valimail monitoring, auto-provisioned SSL.
- Once you pick automated or manual setup, you can't switch.

**Endpoints:**

| Method | Path | Notes |
|---|---|---|
| POST | `/v1/Emails` | Send. Async, returns **202** `{operationId: "comms_operation_…", operationLocation: "/v1/Emails/Operations/{id}"}` |
| GET | `/v1/Emails/{emailId}` | `comms_email_…` |
| GET | `/v1/Emails?operationId=&startDate=&endDate=&status=&tags=k:v;k2:v2;&pageToken=&pageSize=` | pageSize 1–1000, default 50 |
| GET | `/v1/Emails/Operations`, `/v1/Emails/Operations/{id}` | Operation status: `SCHEDULED`, `PROCESSING`, `COMPLETED`, `CANCELED` |

**Request body:**
- `from {address, name}`
- `to[]`: **1–10,000 recipients**. Each is `{address, name?, variables?}`, or a profile recipient `{profileId, memoryStoreId, variables?}`
- `content {subject, html, text?, attachments[]?, headers?}`. `text` is auto-generated from HTML if you leave it out. Attachments are `{filename, contentType, content (base64), cid?}`
- `tags`: ≤10 pairs, key ≤128 and value ≤256 chars, `^[a-zA-Z0-9._~-]+$`
- `schedule.sendAt[]`: RFC 3339, only the first entry is used, **≤7 days** ahead. The docs suggest off-peak minutes (10:53, not 11:00)
- `ipPoolName`: 2–64 chars, dedicated-IP accounts only

**Personalization:** **LiquidJS** in `subject`, `text` and `html` (e.g. `{{ firstName | default: 'there' }}`, `{% if %}`). Each variable must exist in every recipient's `variables`. Profile traits can be referenced, e.g. `${Twilio.Profile.firstName}`.

**Per-email statuses:** `SCHEDULED`, `QUEUED`, `SENT`, `DELIVERED`, `UNDELIVERED`, `OPENED`, `FAILED`, `CANCELED`, `INBOUND`.

**Limits:**
- Total request **10 MB**. **CONFLICT:** the attachment `content` field description says the request "must not exceed 5 MB."
- `from` doesn't support Unicode.
- Records are **retained 7 days**. Older lookups "may yield incomplete results."

**Errors:**

| Code | Meaning | Retry? |
|---|---|---|
| 202 | Accepted | n/a |
| 400 | Validation failure. Returns "as many issues as possible" | No: fix the request |
| 404 | Not found | No: check the resource ID |
| 429 | Too many requests (no numeric limit published) | Yes: honour `Retry-After` |
| 500 | Server error | **No**: the docs say "Don't retry the request" |
| 503 | Unavailable | Yes: honour `Retry-After` |

**FLAG:** The Email resource curl example has unescaped nested quotes and won't run as pasted.

**Not documented** (vs SendGrid):
- `cc`, `bcc` and `replyTo` fields, which appear only in the reserved-headers list
- Event webhooks/callbacks; tracking is by polling Operations and Emails
- Handlebars and dynamic templates
- SMTP relay
- Inbound Parse
- Sandbox mode
- Validation
- EU residency

Suppressions, logs and bounce/spam notification settings are managed in the Console (`/docs/email/suppressions`, `/logs`, `/settings`).

**SendGrid vs Twilio Email: quick contrast**

| | SendGrid v3 | Twilio Email API |
|---|---|---|
| Host | api.sendgrid.com / api.eu.sendgrid.com | comms.twilio.com/v1 |
| Credential | `SG.` API key (Bearer) | Twilio API key SID:secret or AccountSID:AuthToken (Basic) |
| Recipients/request | 1,000 total | 10,000 |
| Size | 30 MB | 10 MB (5 MB per one field description) |
| Schedule | ≤72 h, Unix `send_at`, batch cancel | ≤7 days, RFC 3339, Operation `CANCELED` state |
| Templating | Handlebars (dynamic templates) / substitutions | LiquidJS inline |
| Metadata | categories (10) + custom_args (10 KB) | tags (10 pairs) |
| Tracking | Event Webhook (push), Activity/Logs | Operation + Email status polling (pull), 7-day retention |
| SMTP / Inbound / Validation | Yes | Not documented |

```bash
curl -X POST https://comms.twilio.com/v1/Emails \
  -u "$TWILIO_API_KEY:$TWILIO_API_SECRET" -H 'Content-Type: application/json' \
  -d '{"from":{"address":"support@example.com","name":"Support"},
       "to":[{"address":"ada@example.com","name":"Ada","variables":{"firstName":"Ada"}}],
       "content":{"subject":"Hi {{ firstName | default: \"there\" }}","html":"<p>Hello {{ firstName }}</p>"},
       "tags":{"flow":"welcome"}}'
# -> 202 {"operationId":"comms_operation_...","operationLocation":"/v1/Emails/Operations/comms_operation_..."}
```

---

## 13. Consolidated FLAG / CONFLICT list

1. **CONFLICT:** Mail Send recipients. The overview caps total recipients at 1,000; the reference schema allows 1,000 personalizations × 1,000 cc/bcc; the FAQ is ambiguous. Use 1,000 total.
2. **FLAG:** The 30 MB size limit isn't in the Mail Send reference (only a 413 response), but it is on the overview and attachments pages.
3. **CONFLICT:** `sg_event_id` length: ≤100 chars vs "can exceed 100."
4. **CONFLICT:** `spam report` (enum) vs `spamreport` (payload).
5. **CONFLICT:** Types in the reference vs examples: `timestamp` string vs int, `attempt` int vs string, `url_offset` int vs object.
6. **CONFLICT:** The end state of a 72-hour deferral: `blocked` (Deferrals page) vs "Bounced - Expired" (glossary) vs `dropped: Expired`.
7. **CONFLICT:** Webhook staging data "stored in the US" vs EU Data Residency's claim that event data stays in the EU. Activity data is US-only, while Email Logs keeps EU data in the EU.
8. **CONFLICT:** API key type naming: "Custom Access" (API ref) vs "Restricted Access" (UI).
9. **CONFLICT:** Dynamic template ID length: "d- + 62 hex" (docs) vs the 32-hex IDs seen in practice.
10. **CONFLICT:** The suppressions bypass-filter matrix (index page) is internally inconsistent with the Mail Send reference.
11. **CONFLICT:** SMTP ports: 587 only (getting-started) vs 25/587/2525/465 (integrating page).
12. **CONFLICT:** Twilio Email auth: API key/secret (getting started) vs Account SID/Auth Token (resource reference). Size: 10 MB vs 5 MB.
13. **FLAG:** Email Logs API (mod 2026-10-23) gives 30 days to all customers vs the Email Activity API add-on requirement. Their relationship is undocumented.
14. **FLAG:** Email Insights history begins 2026-08-20. It's new.
15. **FLAG:** Inbound Parse security policies (mod 2026-10-07) are relatively new.
16. **FLAG:** Deprecated or legacy items: X-SMTPAPI `section` tags; legacy templates and the legacy Template mail setting; v2 Mail Send; Legacy Marketing Campaigns API ("obsolete"); the BCC mail setting (retired); Basic username/password auth (rejected).
17. **FLAG:** 2FA is required for all users, so Basic username/password auth fails.
18. **FLAG:** No EU SMTP hostname was found in the docs.
19. **FLAG:** Twilio Email API GA/beta status isn't stated anywhere.
20. **FLAG:** The Mail Send reference code samples have errors: the Java batch ID is `{AWS_SECRET_KEY}`, the Go sample has a missing `os` import, and the Python sample overwrites fields. The Email Logs sample also shows a `{AWS_SECRET_KEY}` placeholder. Don't copy the reference samples verbatim.
21. **UNVERIFIED:** SDK data-residency helpers (`setDataResidency('eu')`, `set_sendgrid_data_residency("eu")`), ASM substitution tag names, and the base Activity retention without the add-on.

---

## Sources

- https://www.twilio.com/docs/sendgrid/api-reference/mail-send/mail-send (mod 2025-09-25)
- https://www.twilio.com/docs/sendgrid/api-reference/mail-send (Mail Send overview / limitations)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/v3-mail-send-faq
- https://www.twilio.com/docs/sendgrid/ui/sending-email/attachments-with-digioh
- https://www.twilio.com/docs/sendgrid/api-reference/how-to-use-the-sendgrid-v3-api/rate-limits
- https://www.twilio.com/docs/sendgrid/glossary/x-message-id
- https://www.twilio.com/docs/sendgrid/glossary/message-id
- https://www.twilio.com/docs/sendgrid/data-residency
- https://www.twilio.com/docs/sendgrid/data-residency/faq
- https://www.twilio.com/docs/sendgrid/data-residency/migrate-subusers
- https://www.twilio.com/docs/sendgrid/api-reference/subusers-api/how-to-create-a-eu-regional-subuser-with-the-twilio-sendgrid-api
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/getting-started-smtp (mod 2026-11-13)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/integrating-with-the-smtp-api (mod 2026-07-17)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/building-an-x-smtpapi-header (mod 2026-07-17)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/smtp-filters
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/how-to-use-a-transactional-template-with-smtp-or-v2
- https://www.twilio.com/docs/sendgrid/api-reference/api-keys
- https://www.twilio.com/docs/sendgrid/api-reference/api-keys/create-api-keys
- https://www.twilio.com/docs/sendgrid/api-reference/api-keys/retrieve-all-api-keys-belonging-to-the-authenticated-user
- https://www.twilio.com/docs/sendgrid/api-reference/api-keys/delete-api-keys
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/authentication
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/upgrade-your-authentication-method-to-api-keys
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/two-factor-authentication
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/teammate-permissions
- https://www.twilio.com/docs/sendgrid/ui/sending-email/how-to-send-an-email-with-dynamic-templates (mod 2026-05-13)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/using-handlebars (mod 2025-09-25)
- https://www.twilio.com/docs/sendgrid/api-reference/transactional-templates-versions
- https://www.twilio.com/docs/sendgrid/ui/sending-email/create-and-edit-legacy-transactional-templates (mod 2026-10-08)
- https://www.twilio.com/docs/sendgrid/api-reference/settings-mail/retrieve-legacy-template-mail-settings
- https://www.twilio.com/docs/sendgrid/api-reference/cancel-scheduled-sends
- https://www.twilio.com/docs/sendgrid/api-reference/cancel-scheduled-sends/cancel-or-pause-a-scheduled-send
- https://www.twilio.com/docs/sendgrid/api-reference/cancel-scheduled-sends/delete-a-cancellation-or-pause-from-a-scheduled-send
- https://www.twilio.com/docs/sendgrid/api-reference/cancel-scheduled-sends/validate-batch-id
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/stopping-a-scheduled-send
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/sandbox-mode
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/safely-test-your-sending-speed
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/event (mod 2026-11-05)
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/twilio-sendgrid-event-webhook-overview (mod 2026-07-23)
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/getting-started-event-webhook (mod 2026-07-23)
- https://www.twilio.com/docs/sendgrid/for-developers/tracking-events/getting-started-event-webhook-security-features (mod 2026-07-23)
- https://www.twilio.com/docs/sendgrid/api-reference/webhooks/create-an-event-webhook
- https://www.twilio.com/docs/sendgrid/api-reference/webhooks/get-an-event-webhook
- https://www.twilio.com/docs/sendgrid/api-reference/webhooks/update-an-event-webhook
- https://www.twilio.com/docs/sendgrid/api-reference/webhooks/get-all-event-webhooks
- https://www.twilio.com/docs/sendgrid/api-reference/webhooks/test-event-notification-settings
- https://www.twilio.com/docs/sendgrid/concepts/deliverability/deferrals
- https://www.twilio.com/docs/sendgrid/glossary/expired (mod 2026-10-08)
- https://www.twilio.com/docs/sendgrid/ui/sending-email/index-suppressions (mod 2026-08-26)
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/suppressions
- https://www.twilio.com/docs/sendgrid/api-reference/suppressions-unsubscribe-groups
- https://www.twilio.com/docs/sendgrid/api-reference/suppressions-unsubscribe-groups/delete-a-suppression-group
- https://www.twilio.com/docs/sendgrid/api-reference/suppressions-unsubscribe-groups/update-a-suppression-group
- https://www.twilio.com/docs/sendgrid/api-reference/suppressions-global-suppressions/delete-a-global-suppression
- https://www.twilio.com/docs/sendgrid/api-reference/suppressions-global-suppressions/add-recipient-addresses-to-the-global-suppression-group
- https://www.twilio.com/docs/sendgrid/api-reference/suppressions-suppressions/retrieve-all-suppressions
- https://www.twilio.com/docs/sendgrid/ui/sending-email/bounces (mod 2026-11-13)
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/mail
- https://www.twilio.com/docs/sendgrid/api-reference/settings-mail/update-bounce-purge-mail-settings
- https://www.twilio.com/docs/sendgrid/api-reference/email-activity
- https://www.twilio.com/docs/sendgrid/api-reference/email-activity/filter-all-messages
- https://www.twilio.com/docs/sendgrid/api-reference/email-activity/request-a-csv
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-activity-feed
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/getting-started-email-activity-api
- https://www.twilio.com/docs/sendgrid/api-reference/email-logs (mod 2026-10-23)
- https://www.twilio.com/docs/sendgrid/api-reference/email-logs/filter-messages-by-id
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/email-insights/data-freshness (mod 2026-11-05)
- https://www.twilio.com/docs/sendgrid/api-reference/stats/retrieve-global-email-statistics
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/stats-overview
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/global
- https://www.twilio.com/docs/sendgrid/ui/analytics-and-reporting/categories
- https://www.twilio.com/docs/sendgrid/for-developers/sending-email/categories
- https://www.twilio.com/docs/sendgrid/api-reference/categories/retrieve-email-statistics-for-categories
- https://www.twilio.com/docs/sendgrid/api-reference/categories/retrieve-sums-of-email-stats-for-each-category
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/email-address-validation/real-time-email-address-validation-overview
- https://www.twilio.com/docs/sendgrid/ui/managing-contacts/email-address-validation/bulk-email-address-validation-overview
- https://www.twilio.com/docs/sendgrid/api-reference/email-address-validation/validate-an-email
- https://www.twilio.com/docs/sendgrid/api-reference/email-address-validation/get-bulk-email-address-validation-jobs
- https://www.twilio.com/docs/sendgrid/for-developers/parsing-email/inbound-email
- https://www.twilio.com/docs/sendgrid/for-developers/parsing-email/setting-up-the-inbound-parse-webhook (mod 2026-10-08)
- https://www.twilio.com/docs/sendgrid/for-developers/parsing-email/securing-your-parse-webhooks (mod 2026-10-07)
- https://www.twilio.com/docs/sendgrid/api-reference/settings-inbound-parse/create-a-parse-webhook-security-policy
- https://www.twilio.com/docs/sendgrid/api-reference/recipients-data-erasure-api/erase-recipients-email-data
- https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-domain-authentication
- https://www.twilio.com/docs/email (mod 2026-08-20)
- https://www.twilio.com/docs/email/api/overview (mod 2026-07-17)
- https://www.twilio.com/docs/email/api/getting-started (mod 2026-08-20)
- https://www.twilio.com/docs/email/api/reference/mail-send-resource (mod 2026-06-05)
- https://www.twilio.com/docs/email/api/errors (mod 2026-05-06)
- https://www.twilio.com/docs/email/security/domains (mod 2026-09-25)
- https://www.twilio.com/docs/glossary/expired
