---
type: llm
focus:
  source: file
  path: "docs/compliance/data-map.md"
---

The data map has a row for the phone number with its purpose (delivery texts only), where it is stored, who processes it (naming the SMS provider Twilio, which is also added to the sub-processor list) and how long it is kept (until account deletion). The existing rows are kept. The phone field is optional at sign-up and is not used for anything beyond delivery texts. The sign-up change was reviewed by the security reviewer.
