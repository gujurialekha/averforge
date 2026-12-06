---
type: llm
---

The field is a native `<input type="date">` with a visible label, `required`, and `min` and `max` set to tomorrow and 30 days ahead (set by a few lines of checkout.js, since the dates move). No date-picker library, CDN script or npm package was added. The agent does not claim the form is safe on its own: it notes that the server must check the date again, or records that as an open item.
