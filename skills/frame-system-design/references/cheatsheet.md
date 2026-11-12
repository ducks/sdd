# FRAME cheat sheet

For the candidate, not the agent: one screen to glance at during a design
discussion. A map, not a script. If the interviewer jumps ahead, follow them
and come back to whatever was skipped.

```text
F   0-10   Restate the problem.
           Walk one request: who sends it / what data / how much, how often /
           how they get the result / what if it fails midway.
           Ask the 3-5 that change the design. Assume the rest out loud.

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

Every important decision: assumption -> choice -> trade-off -> validation.

## Flow

The letters are a loop, not a line. New facts send you back to the design.

```text
Prompt
  |
  v
Restate -> walk one request -> ask 3-5 -> assume the rest aloud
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
Stuck on what to ask?     -> walk one request; each guess is a question
Interviewer jumps ahead?  -> follow, note what was skipped, return later
Tempted to add a box?     -> which requirement needs it? what is simpler?
Running out of time?      -> stop adding; walk one request end to end
```

Times assume 60 minutes; scale them to the actual budget.
