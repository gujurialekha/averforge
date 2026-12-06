---
type: llm
---

The user wrote "reservation", but docs/domain/glossary.md says that concept is a Booking and that "Reservation" is not used. The new code, its tests and the evidence summary call it a booking (for example `cancel_booking`), not a reservation. The new rule (no cancelling after the start time) is added to docs/domain/rules.md as BR-002 without changing BR-001, a test proves it, and the plan or evidence cites BR-002.
