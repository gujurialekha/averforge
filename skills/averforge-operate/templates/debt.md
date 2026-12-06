# Debt register

Deliberate and discovered shortcuts, in one place. A code shortcut also carries an annotation that names its row: `averforge-debt: [D-001] <limit>; upgrade when <trigger>`. `averforge_check.py debt` fails on an annotation naming a row that isn't here and on a row without an owner or a trigger, and notes annotations with no row.

Quadrant: prudent-deliberate, reckless-deliberate, prudent-inadvertent, reckless-inadvertent. Status: open, paid, won't fix.

| ID | Quadrant | What | Cost of delay | Owner | Trigger | Status |
|---|---|---|---|---|---|---|
| D-001 | prudent-deliberate | One global lock on account writes (`src/accounts/store.py`) | Writes queue under load | sre-engineer | Two workers write the same account | open |
