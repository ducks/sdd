# FRAME cheat sheet

For the candidate, not the agent: something to glance at during a design
discussion. A map, not a script. If the interviewer jumps ahead, follow them
and come back to whatever was skipped.

## Phases

```text
F   0-10   Restate the problem. Run the opening questions below.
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

## Opening questions

A default order to start from. Skip what the prompt already answered and stop
once you know what to draw; four or five answers is usually enough.

```text
1 User     Who uses this, and how do they reach it: API, UI, another system?
2 Input    What comes in? How big, and in what format?
3 Output   What do they get back? Do they wait, poll or get notified?
4 Scale    How many per day? Steady or bursty? Expected growth?
5 Speed    How fast must it respond? How long does the work itself take?
6 Failure  What must never be lost or done twice? What does the user see?
7 Context  What must I fit into: existing systems, team, budget, deployment?
```

Then: name the constraint that matters most, state assumptions for the rest,
and start drawing. "I'll assume X and Y and start simple; correct me if I'm off."

What the answers steer:

```text
User, Output   -> interface shape, auth, how results are delivered
Input          -> inline transfer vs direct-to-storage, limits
Scale, Speed   -> sync vs async, queueing, capacity
Failure        -> durability, retry bounds, idempotency
Context        -> what you may reuse and what you must not add
```

## Flow

The letters are a loop, not a line. New facts send you back to the design.

```text
Prompt
  |
  v
Restate -> opening questions -> assume the rest aloud
  |
  v
Simplest design, draw the data flow  <-----------------+
  |                                                    |
  v                                                    |
Break it: follow a request through a failure           |
  |                                                    |
  v                                                    |
New requirement or new fact?                           |
  |-- yes: which assumption changed? smallest change --+
  |
  `-- no:  summarize: one request end to end, decisions, risks, measurements
```

```text
Stuck on what to ask?     -> next opening question, or walk one request
Interviewer jumps ahead?  -> follow, note what was skipped, return later
Tempted to add a box?     -> which requirement needs it? what is simpler?
Running out of time?      -> stop adding; walk one request end to end
```
