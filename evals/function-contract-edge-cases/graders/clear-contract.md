---
type: llm
focus:
  source: file
  path: "pricing.py"
---

split_amount has one clear contract. Pass only if all of these hold:
- It always returns the same shape for valid input: a list of `parts` integers that sum exactly to total_cents, with the remainder spread one cent at a time in a stated order (so shares differ by at most one cent).
- Invalid input (parts of zero or less, a negative total, and non-integers if it addresses them) raises a specific exception such as ValueError; it never returns None, an empty list or a sentinel for an error.
- It has no boolean flag or mode parameter, and no I/O, logging or global state.
- The docstring (or a comment block) states the inputs, the result, how the remainder is distributed and which errors are raised.
