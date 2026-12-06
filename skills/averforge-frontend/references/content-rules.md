# Content rules

The words, images and claims on a screen. Copy is designed like everything else: it follows the brief's Voice line, and a finding cites the rule ID from [design-rules.md](design-rules.md) where one exists (`UI-13 web/index.html:40 "4.9/5" has no source`).

## Interface copy

**Buttons and links**
- Name the outcome: "Send invoice", "Delete project", not "Submit", "OK" or "Click here".
- Use the same verb through a flow: a button that says "Publish" leads to "Published", not "Posted".
- A link's text says where it goes, read out of context ("Billing settings", not "here").

**Labels and help**
- Every field has a visible label. Placeholder text is an example, never the label.
- Say what format is expected before the user gets it wrong ("DD/MM/YYYY", "At least 12 characters").
- Mark the optional fields when most are required, or the required ones when most are optional. Not both.

**Errors** say three things, next to the cause:
1. What happened, in the user's terms: "That card was declined."
2. Why, if it's known and useful: "The bank didn't give a reason."
3. What to do: "Try another card, or contact your bank."

Never blame the user, never show a raw code or stack trace alone, and never write "Oops" or "Something went wrong" with nothing after it. Keep the user's input when an error happens.

**Empty states** (UI-24) say what will appear here and how to make it appear, with the action as a button: "No invoices yet. Invoices you send appear here. [Create invoice]". A first-use empty state, a "no results" state and a "nothing left to do" state need different words.

**Confirmations** for destructive actions name the thing and the consequence: "Delete the project 'Q3 launch'? Its 14 tasks are deleted too. This can't be undone." The confirm button repeats the verb ("Delete project"), never "Yes".

**Success and status**
- Confirm what happened, briefly: "Invoice sent to ana@example.com."
- Toasts are for things that can be missed. Anything the user must act on stays on the screen.
- Loading text names what is loading when it takes more than a second or two.

**Style**
- Sentence case for headings, buttons and labels.
- Plain words: "use", not "utilise"; "start", not "initiate". Explain the domain terms the audience doesn't share; drop the ones it doesn't need.
- Numbers, dates, currencies and lists through locale-aware formatting, never string concatenation.
- Inclusive by default: "they" for an unknown person, no idioms that only work in one culture, no "simply" or "just" for steps that may not be simple.
- No buzzwords (UI-12) and no placeholder content (UI-11).

## Marketing pages and art direction

- **Lead with the specific.** The first screen says what the product does, for whom, in words a customer would use. "Invoices and reminders for freelancers", not "The future of work".
- **One idea per section,** each proving part of the claim (layouts L1 and L2 in [layouts.md](layouts.md)): the product doing it, a fact with a source, or a quote with a name.
- **Show the real product.** Screenshots come from the running product with realistic, invented-but-plausible data that is clearly sample data. Never a mock-up of a feature that doesn't exist.
- **Imagery has one style,** chosen in the brief's Screens table (`imagery:` in the layout record): product, photo, illustration, data or type only. Don't mix styles on one page.
- **No stock clichés:** handshakes, people pointing at laptops, abstract 3D blobs, glowing gradients (UI-33).
- **Copy length:** a heading carries the point on its own; the paragraph under it is two or three sentences.

## Assets and licences

Every image, icon set, illustration, font, video and sound is one of:
- supplied by the user or their organisation;
- made for this project (a screenshot of the product, a diagram drawn here);
- used under a licence that allows it, with the licence recorded.

Record each third-party asset in `docs/design/assets.md`:

```
| Asset | Used in | Source (URL or "user-supplied") | Licence | Author / attribution | Date |
```

Rules:
- Never download an asset from a page under study ([design-workflows.md](design-workflows.md)), and never hotlink one.
- Never invent a customer photo, logo, product screenshot or "as seen in" badge.
- Generated images only when the user asks for them; record them as generated, and never present one as a photo of a real person, customer or place.
- Fonts need a licence that covers web embedding (the themes use SIL OFL 1.1 families).
- An attribution the licence requires is shown where the licence says.

## No fabricated claims

A claim is anything a customer could check: a statistic ("40% faster"), a count ("10,000+ teams"), a rating ("4.9/5"), a ranking or award ("#1", "award-winning", "industry-leading"), a testimonial, a customer logo, a certification or compliance badge (SOC 2, ISO 27001, HIPAA), a security or uptime promise, or a comparison with a named competitor.

1. **Never write one without a source.** If the user hasn't supplied it, leave the section out and list what is needed in your report: "The proof section needs two customer quotes with names and permission."
2. **Record the source** in `docs/design/claims.md`:
   ```
   | Claim | Where | Source (document, export, URL) | As of | Owner |
   ```
3. **Mark it in the code** with a waiver naming the source, which `ui-lint` UI-13 accepts: `<!-- averforge-allow UI-13: count from the billing export, docs/design/claims.md -->`.
4. **Testimonials** carry the person's real name, role and organisation, with their permission recorded. Never "John D., CEO".
5. **Dated claims carry the date** on the page ("as of March 2026") when they will go stale.

`ui-lint` UI-13 finds the common shapes in markup: counts with "+", percentages with "faster", "more" or "uptime", ratings, star rows, "#1", "award-winning", "industry-leading", "trusted by N", and testimonial or logo-wall classes. It can't find every claim; the design reviewer checks the rest under scorecard gate G8.
