# Business rules

Each rule the product must enforce, with where it comes from, where the code enforces it and the test that proves it. IDs never change once assigned; plans cite them in Satisfies (`BR-001`) and `plan-check` fails an ID that isn't here.

| BR-ID | Rule | Source | Enforced at | Test |
|---|---|---|---|---|
| BR-001 | Two confirmed Bookings never share a slot | Operations policy, 2026-11 | `src/bookings/service.ts` and a unique index | `test/bookings/overlap.test.ts` |
