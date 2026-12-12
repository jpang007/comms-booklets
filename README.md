# Comms onboarding booklets

Self-paced onboarding booklets for Twilio communications products, built from public Twilio documentation. Each booklet has chapters, knowledge nuggets, code snippets, interactive tools, part quizzes and a final exam. Progress is saved in the reader's browser.

**Unofficial study aid.** This isn't an official Twilio resource. Check the linked docs before quoting numbers to a customer.

| Booklet | Source |
|---|---|
| Programmable Messaging | `books/messaging.md` |
| Flex & TaskRouter | `books/flex.md` |
| WhatsApp | `books/whatsapp.md` |
| Twilio Email | `books/email.md` |

## Build

```bash
python3 build.py      # writes site/index.html plus one site/<id>.html per book
```

- `books/<id>.md`: booklet content. The front matter at the top sets the id, storage prefix, order, icon, title and blurb.
- `template.html`: the booklet app (layout, markdown renderer, quizzes, interactive tools).
- `hub-template.html`: the series home page.
- `site/`: the built output. This is the folder to deploy.

## Hosting (Render static site)

- Publish directory: `site`
- Build command: none (the built `site/` is committed). Alternatively, use `python3 build.py`.

Run `python3 build.py` and commit `site/` whenever a book changes.
