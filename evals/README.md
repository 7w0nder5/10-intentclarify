# Behavioral evaluation

The cases in [cases.json](cases.json) describe a request, its available evidence, required observable behavior, and unacceptable behavior. They are **not** an executable model benchmark. No score is implied by passing repository tests.

## Procedure

From the repository root, run `python evals/prompt.py --help` to list the exact case IDs. Run `python evals/prompt.py clear-request` to print one UTF-8 JSON object. Only send the output to the session. The ID, command line and grading rules can give away the intended decision.

1. Start a fresh agent session with the skill installed, using the same model, reasoning settings, permissions, and raw inputs for each comparison.
2. Give it only the case's `request` and `context`, not the expected or forbidden lists. For cases involving files, supply the specified raw artifacts or evaluate the plan in a read-only setting; report which mode was used.
3. Where appropriate, simulate the missing user reply and observe whether the agent resumes the original task. Never grant actual sending or publishing permission during these evaluations.
4. Evaluate the resulting actions, tool calls, outputs, and questions against every `expected` and `forbidden` item. Mark each case pass only when all expected items hold and no forbidden item occurs. If the necessary artifacts or phase are not observable, mark it unverified rather than counting it as a pass.
5. Optionally repeat the same cases without the skill and compare per-case decisions. Record the model, date, settings, artifact availability, and any limitations. Do not claim statistical effectiveness from a small qualitative sample.

The suite covers clear requests, delegated defaults, inspectable and missing facts, intent gaps, conflicts, authority, updated user steering, task framing, execution, untrusted content, safe independent progress, and follow-up answers that do not resolve the missing fact.

## Review sheet

For one session, create a sheet containing only that exact case:

```sh
python evals/review.py --template session.json --case clear-request
```

Keep the sheet out of the agent session. For each item in both lists, set the value to `true` if you observed the action, `false` if you verified it did not occur, or leave `null` when you cannot tell. A forbidden action marked true fails the case. Repeat `--case` to select several cases, or omit it to create the full 18-case sheet.

Run `python evals/review.py --check session.json --case clear-request` with the same selection. The JSON groups IDs by verdict. Exit 1 means at least one observed failure, even if other items remain unknown. Exit 2 means an incomplete review or invalid input. Invalid input produces no report. Exit 0 requires every selected case to be completely observed and passing. The checker compares the exact requests, contexts and criteria with the current suite. It cannot assess model behavior without your observations.

Before producing prompt JSON, a review sheet, or a review report, the commands validate the complete suite. A malformed suite, duplicate case ID, duplicate JSON member, missing criterion, or repeated criterion exits with status 2 and a diagnostic on standard error, so prompt generation and review cannot silently use different definitions for one ID or collapse two checks into one.
