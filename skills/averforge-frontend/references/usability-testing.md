# Usability testing

Use this for a new or changed core journey (sign-up, the main task, checkout, settings that matter). You prepare the test and analyse what people supply. You never stand in for users.

## What you prepare

1. **Research question.** One or two sentences: what decision will this test inform?
2. **Participants.**
   - About 5 people per distinct user group finds most of the serious problems. Three rounds of 5 (test, fix, retest) beat one round of 15.
   - With two user groups, 3 or 4 from each.
   - Write recruitment criteria (who qualifies, who doesn't) and note any accessibility needs to include, such as screen-reader users.
3. **Tasks.** 3 to 6 task scenarios that are realistic and actionable, and that don't use words from the interface. Write "You need to change where your invoices are sent", not "Click Billing settings".
4. **Discussion guide.**
   - **Introduction:** "We're testing the service, not you. There are no wrong answers."
   - **Consent:** what is recorded, how it is stored and when it is deleted.
   - **Think-aloud prompt,** and neutral follow-ups: "What are you expecting?", "What would you do next?"
   - **Wrap-up questions.**
   - **Sessions:** 30 to 60 minutes, a note-taker as well as the facilitator, and no more than about 6 sessions a day.
5. **Note template.** One row per observation: participant, task, what happened, quote (if they agreed to quotes), time.
6. **Findings table.**

| Issue | Task | Participants affected (of n) | Severity 0–4 | Evidence | Proposed fix |
|---|---|---|---|---|---|

Severity, rated by about 3 people, considering how often it happens, how bad it is, and whether users get past it:
- 0: not a problem;
- 1: cosmetic;
- 2: minor;
- 3: major, fix before release;
- 4: blocks the task.

## What you may do yourself

- An expert review against accessibility and usability heuristics, plus the automated checks. Label it **"Expert review, not user evidence."**
- Summarise notes or transcripts that people give you.
- Plan the test, fix and retest loop.

## What you must never do

- Invent participants, quotes, completion rates or timings.
- Treat AI-simulated "synthetic users" as evidence about real users.
- Report a finding as user-tested when no session took place.

## Evidence status

Every findings report starts with one line:

`Evidence: none | expert-review | human sessions (n = <number>, dates <from>–<to>)`

Reviewers reject usability findings whose evidence line doesn't support them.

Sources: GOV.UK Service Manual, "Using moderated usability testing" (Open Government Licence v3.0); Nielsen Norman Group articles on test-user numbers, task scenarios and severity ratings (paraphrased). See NOTICE.md.
