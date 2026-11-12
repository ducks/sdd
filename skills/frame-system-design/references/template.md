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

| Component | Why it exists (requirement) |
|---|---|
| | |

## Decisions

| Assumption | Choice | Alternative | Trade-off | Validate by |
|---|---|---|---|---|
| | | | | |

## 4. Break

| Failure | User sees | Recovery | How I'd notice |
|---|---|---|---|
| Call times out | | | |
| Sent twice | | | |
| Worker dies mid-way | | | |
| Arrivals outrun capacity | | | |

## 5. Evolve

| New requirement | Assumption it breaks | Smallest change | Validate by |
|---|---|---|---|
| | | | |

## 6. Close

One request, end to end:

Open risks:

-

Measure first:

-
