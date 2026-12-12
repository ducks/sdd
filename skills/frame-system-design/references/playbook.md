# FRAME playbook

## 60-minute guide

| Time | Focus | Useful output |
|---|---|---|
| 0–10 | Users, workflow, boundary, constraints | Restated problem and important assumptions |
| 10–20 | Simplest viable architecture | Data-flow sketch, interfaces, persistent state and source of truth |
| 20–40 | Trade-offs, failures and observability | Failure behavior, bounded recovery and diagnostic signals |
| 40–55 | New requirements | Changed assumption, minimal revision and validation |
| 55–60 | Walkthrough and summary | Decisions, risks, unanswered questions, next measurements |

These are conversational time boxes, not a requirement to leave important questions
unanswered. Revisit requirements when new information changes them.

## Decision worksheet

```text
User / outcome:
Primary workflow:
System boundary:
Essential behavior / optional behavior:
Scale and units:
Latency / availability / durability / consistency:
Existing systems / team / cost / deployment:
Most influential constraint:

Decision:
  Assumption:
  Choice:
  Alternative considered:
  Trade-off:
  Validation or measurement:

Failure:
  Affected request or in-flight work:
  Detection:
  User-visible effect:
  Recovery / retry bound / idempotency boundary:

New requirement:
  Assumption that changed:
  Bottleneck / affected component:
  Smallest justified change:
  How to validate:
```

## Find the questions

A broad opener such as “any hard requirements?” lets the interviewer decide what
you learn, and “nothing special” leaves you with nothing. Specific questions show
which unknowns change the design. To find them, mentally build the simplest
version and walk one request through it. Every step where you would have to guess
is a candidate question:

| Step in the walk | The guess | What the answer decides |
|---|---|---|
| Someone sends a request | Who, and through what interface? | Auth, client retries, how results are delivered |
| It carries data | How large, and in what form? | Inline transfer versus direct-to-storage, limits |
| The system does the work | How much, how often, steady or bursty? How long does one unit take? | Sync versus async, queueing, capacity |
| The caller gets an outcome | Wait, poll or be notified? How long is the result kept? | Interface shape, storage and retention |
| A step fails midway | What does the caller see? What must never be lost or repeated? | Retry bounds, idempotency, durability |

Keep the questions whose answers would change what you draw; four or five is
enough. Nobody expects the whole space covered. The [flow](flow.md)
turns this walk into a fixed default order (user, input, output, scale, speed,
data, access, failure, context) for when a ready-made opener is more useful
than deriving one.

A candidate who prefers building and finding where it breaks can do so openly:
ask the two or three questions that matter most, then say “I'll assume X and Y
for the rest and start simple; correct me if I'm off.” The interviewer pushing on
those assumptions is the breakage, and Evolve handles it. Building silently on
unstated guesses does not work: a wrong guess then reads as a design mistake
instead of an assumption.

In rehearsal, when the candidate is stuck on what to ask, teach the walk and let
them produce the questions for the problem at hand. Give example questions only
after they have tried.

## Rehearse an evolving problem

Use a supplied interview prompt first. If none is provided, this is a synthetic
practice case, not a claim about any company's interview:

“Design a service that accepts image-processing jobs and lets a customer retrieve
the result. Start by asking what matters to the customer.”

Reveal one change after the candidate explains a baseline: bursts in arrivals,
duplicate job submissions, a worker dying mid-job, a customer cancellation, or
a tighter completion deadline. Ask which assumption changed and what evidence
would justify a more complex design. Do not quietly add all changes at once.
In review mode, ask why a component exists and what simpler alternative was
rejected. A verbal design is not proof of load, durability or recovery behavior.

## Useful phrasing

- “I'll assume X and Y for now and start simple; correct me if I'm off.”
- “I'm assuming eventual consistency is acceptable here; is that right?”
- “At this scale, I'd start with the simpler option because…”
- “The trade-off is less operational complexity versus…”
- “I'd validate that assumption with a load test or production metric.”

## Closing check

Can another engineer follow one successful request through the sketch? Is the
source of truth clear? Does every component serve a stated requirement? What
happens to in-flight work on failure? Which assumption is most uncertain? What
changes first under growth? Which measurement or test would settle that question?

Give specific feedback on those points. Avoid grading diagram polish or the
number of named technologies as a substitute for engineering judgment.
