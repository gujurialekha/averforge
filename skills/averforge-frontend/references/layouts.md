# Layouts

A vocabulary of page shapes, keyed by the job a page does. Decide the job first, then the shape that serves it, then name it in the brief's Screens table. The theme supplies the material ([themes/index.md](themes/index.md)); the layout decides what leads, where the action sits and how the page ends. Sameness across pages almost always means the layout was copied from the last page instead of chosen for this one.

## Page jobs
| Job | What leads | Where the action sits | How it ends | Usual shapes |
|---|---|---|---|---|
| Persuade (landing) | What the product does, in concrete words, with the one call to action | Top, repeated once at the end | The call to action again, then plain facts (price, contact) | L1, L2 |
| Sign up or buy | The offer and its price | Beside or below the offer, never after long scrolling | Confirmation with what happens next | L3, L5, L8 |
| Book | The search: what, where, when | A summary that follows the user, total price visible | Confirmation with the booking details | L3, A3 |
| Inform (article, changelog) | The content itself, newest or most important first | Inline links; subscribe at the end | Related items or next steps | L4, L6 |
| Decide (compare, pricing) | The options side by side on the same criteria | One action per option | A recommendation or contact for the unsure | L7 |
| Find (search, directory) | The search and its results | Each result | Pagination or "no results" with suggestions | L6, A3 |
| Act (work queue, dashboard) | What needs attention now | Inline on each item | Nothing: the queue is the page | A2, A1 |
| Manage (records) | The records, filterable | Row actions and a bulk bar | Pagination with a count | A1, A3 |
| Create (editor) | The thing being made | Toolbar and inspector | Save state always visible | A5, A4 |
| Configure (settings) | The groups of settings | Per section, saved per section | Danger zone last, separated | A6 |
| Learn (docs) | The task or concept, with a working example | Copyable code | Next page and related pages | D1, D2 |
| Sign in | The form | The form | Recovery and help links | L8 |

## Marketing and content shapes
| Shape | What it is | Leads with | Fits |
|---|---|---|---|
| **L1** Claim and proof | A short concrete claim, then sections that each prove one part of it with the product, a fact or a sourced quote | The claim and the action | Landing pages for a clear single product |
| **L2** Product in frame | A real screen, video or demo of the product, with the claim beside or above it | The product itself | Tools whose value is visible in the interface |
| **L3** Split with form | Offer and details on one side, the form or booking panel on the other; stacks on phones | The offer and the form together | Sign-up, booking, quotes |
| **L4** Reading column | One narrow column at reading width; images may break wider | The headline and standfirst | Articles, essays, case studies, policies |
| **L5** Catalogue grid | Filters and a grid of items with the facts needed to choose (price, size, availability) | The items | Shops, galleries, template libraries |
| **L6** Index list | A dated or ordered list with anchors, one row per entry | The newest or most relevant entry | Changelogs, release notes, directories, archives, events |
| **L7** Comparison matrix | A table with the options as columns and the same criteria as rows | The table | Pricing, compare pages, plan choice |
| **L8** Single task | One form or decision, nothing else on the page | The form | Sign-in, password reset, confirmation steps |

## App shapes
| Shape | What it is | Leads with | Fits |
|---|---|---|---|
| **A1** Sidebar and table | Navigation at the side, a filterable table as the page | The table | Back offices, admin, records |
| **A2** Work queue | The items needing action now, then supporting figures; figures sit next to their target | The queue | Operations dashboards, inboxes, review queues |
| **A3** List and detail | A list on one side, the selected item's detail on the other; on phones, two pages | The list | Messages, tickets, search results, bookings |
| **A4** Stepper | One step per page with a visible count and a summary before submitting | The current step | Onboarding, applications, checkout |
| **A5** Canvas and inspector | The object being edited in the middle, properties at the side, tools on top | The canvas | Editors, builders, designers |
| **A6** Settings sections | Grouped sections with a side index; each section saves on its own | The first group | Account, workspace and app settings |
| **A7** Timeline | A reverse-chronological stream with filters | The newest item | Activity, audit logs, feeds |

## Docs shapes
| Shape | What it is | Leads with | Fits |
|---|---|---|---|
| **D1** Docs three-column | Section navigation, the page, and an on-page contents list; the middle column at reading width | The task and its first command | Guides and tutorials |
| **D2** Reference page | One entity per page (an endpoint, a command, a component) with signature, parameters, examples and errors | The signature | API, CLI and component reference |

## Recording a layout
Each screen gets a row in the brief's Screens table with a fingerprint of six parts:

`<shape>; lead: <what is first and largest>; grid: <one column | split | sidebar | asymmetric>; separation: <space | rules | tonal bands | cards>; action: <top | inline | aside | sticky | end | none>; imagery: <product | photo | illustration | data | type only>`

For example, a changelog: `L6; lead: newest release; grid: one column; separation: rules; action: none; imagery: type only`.

## Not converging
- **Shape follows the job.** Two screens with different jobs don't share a shape, and differ in at least two other parts of the fingerprint.
- **No hero by default.** Only a page whose job is to persuade opens with a large hero. A changelog, a comparison, docs, settings and app screens open with their content.
- **No card rows by default.** Three identical cards are a shape only when the content really is three parallel items with the same parts; a comparison is a table, a process is a sequence, a list of releases is a list.
- **The swap test.** If this page's layout could be moved onto another page of the site and nobody would notice, it isn't following its job. Change the shape or the lead.
- **Sibling pages with the same job** (all product pages, all docs pages) share a shape on purpose; that's consistency, not convergence.

## Responsive
Each shape names what happens below about 48rem: splits (L3, A3) stack with the action first; sidebars (A1, A6, D1) become a menu; tables (L7, A1) scroll inside their container with the first column sticky; grids (L5) drop to two columns, then one. The lead element stays first at every width.
