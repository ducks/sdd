# FRAME flow

For the candidate: the concrete sequence to follow through a design
discussion, with the questions written as you would say them. Skip any step
the prompt or the interviewer already covered.

## 1. Open

Restate the problem in one sentence, then ask in this order. Stop once you
know what to draw; you rarely need all nine.

```text
1 User     Who uses this, and how do they reach it: API, UI, another system?
2 Input    What comes in? How big, and in what format?
3 Output   What do they get back? Do they wait, poll or get notified?
4 Scale    How many per day? Steady or bursty? Expected growth?
5 Speed    How fast must it respond? How long does the work itself take?
           How much downtime is acceptable?
6 Data     Mostly reads or mostly writes? Is a slightly stale read acceptable?
7 Access   Who may see whose data? Are customers isolated from each other?
8 Failure  What must never be lost or done twice? What does the user see?
9 Context  What must I fit into: existing systems, team, budget, deployment?
```

What the answers steer:

```text
User, Output   -> interface shape, auth, how results are delivered
Input          -> inline transfer vs direct-to-storage, limits
Scale, Speed   -> sync vs async, queueing, capacity, redundancy
Data           -> datastore choice, caching, consistency model
Access         -> authorization boundaries, tenant isolation
Failure        -> durability, retry bounds, idempotency
Context        -> what you may reuse and what you must not add
```

## 2. Commit

```text
"The constraint that shapes this most is ___."
"I'll assume ___ and ___ for the rest and start simple; correct me if I'm off."
```

## 3. Draw

```text
Client -> entry point -> where the work happens -> where state lives -> result
```

Name the source of truth. Say what each box is for. No box without a
requirement behind it.

## 4. Break

Take one request and stop it at each arrow:

```text
What if this call times out?        -> timeout, bounded retry
What if it is sent twice?           -> idempotency key
What if the worker dies mid-way?    -> who owns the work, how it is reclaimed
What if arrivals outrun capacity?   -> queue depth, backpressure, shedding
How would I notice any of these?    -> the one metric or log per failure
```

## 5. Evolve

When a requirement or fact changes:

```text
Which assumption did that invalidate?
Which component or bottleneck does it hit?
What is the smallest change that fixes it?
How would I validate that change?
```

Then return to step 3 with the revised design.

## 6. Close

```text
One request, end to end.
The two or three decisions that mattered, each with its trade-off.
Open risks.
What I would measure first.
```

## The whole thing

```text
Prompt
  |
  v
1 Open -> 2 Commit
  |
  v
3 Draw  <----------------------------------------------+
  |                                                    |
  v                                                    |
4 Break                                                |
  |                                                    |
  v                                                    |
New requirement or new fact?                           |
  |-- yes: 5 Evolve -----------------------------------+
  |
  `-- no:  6 Close
```

```text
Stuck on what to ask?     -> next opening question, or walk one request
Interviewer jumps ahead?  -> follow, note what was skipped, return later
Tempted to add a box?     -> which requirement needs it? what is simpler?
Running out of time?      -> stop adding; go to 6 Close
```
