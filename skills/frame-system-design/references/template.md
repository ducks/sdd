# Design notes: <problem>

Copy this file and fill it in while you talk. Headings follow
[flow.md](flow.md). Leave a line blank rather than inventing an answer;
mark guesses with "assume:".

## Problem

Restated in one sentence:

## 1. Open

### User

### Input

### Output

### Scale

### Speed / uptime

### Data (read/write, staleness)

### Access

### Failure (never lost / never twice)

### Context

## 2. Commit

Constraint that shapes this most:

Assumptions:

-
-

Out of scope:

-

## 3. Draw

```text
client -> 
```

Source of truth:

Components, each with the requirement it serves:

-
-

## Decisions

Copy this block per decision.

### Decision:

- Assumption:
- Choice:
- Alternative:
- Trade-off:
- Validate by:

## 4. Break

### Call times out

- User sees:
- Recovery:
- Noticed by:

### Sent twice

- User sees:
- Recovery:
- Noticed by:

### Worker dies mid-way

- User sees:
- Recovery:
- Noticed by:

### Arrivals outrun capacity

- User sees:
- Recovery:
- Noticed by:

## 5. Evolve

Copy this block per change.

### Change:

- Assumption it breaks:
- Smallest change:
- Validate by:

## 6. Close

One request, end to end:

Open risks:

-

Measure first:

-
