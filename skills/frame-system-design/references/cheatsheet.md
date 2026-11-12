# FRAME cheat sheet

For the candidate, not the agent: one screen to glance at during a design
discussion. A map, not a script. If the interviewer jumps ahead, follow them
and come back to whatever was skipped. The step-by-step questions are in
[flow.md](flow.md).

```text
F   0-10   Restate the problem. Ask the opening questions:
           user / input / output / scale / speed / data / access /
           failure / context.
           Assume the rest out loud.

R          Essential vs optional.
           Name the one constraint that shapes the design most.

A   10-20  Simplest thing that works. Draw the data flow.
           Where does state live? What is the source of truth?
           Every box maps to a requirement.

M   20-40  Follow a request through a failure.
           Timeout, retry bound, idempotency, backpressure.
           How would I know it is broken?

E   40-55  Which assumption changed? What does it break?
           Smallest justified change. How to validate it.

    55-60  Walk one request end to end.
           Key decisions, open risks, what I would measure first.
```

Times assume 60 minutes; scale them to the actual budget.
Every important decision: assumption -> choice -> trade-off -> validation.
