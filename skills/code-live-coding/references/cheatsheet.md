# CODE cheat sheet

For the candidate, not the agent: one screen to glance at during a live
exercise. A map, not a script. Adjust to the interviewer and the task.

```text
C   0-10   List the archive, then extract into its own directory.
           Read README, task/build file, manifests, tests. No running yet.
           AI: explore read-only, no implementation. Check what it cites.
           Review the commands, then run baseline tests. Note what already fails.

O   10-15  Restate the acceptance criteria.
           Files to touch. Smallest path. Failure cases.
           What will prove it works? Say the plan aloud.

D   15-40  One bounded prompt at a time.
           Read every diff. Test after each step.
           Working and small beats complete and unverified.

E   40-50  Full test suite, then exercise the real behavior.
           Failure path too. Started is not the same as working.
           Review the final diff for stray edits.

    50-60  Walk the change and the data flow.
           Trade-offs, what is unverified, the next smallest improvement.
```

Throughout: think aloud, state assumptions, own the AI's output.

Times assume 60 minutes; scale them to the actual budget.
