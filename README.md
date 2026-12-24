# IntentClarify

IntentClarify is an installable Codex skill for requests with a missing exact fact, conflicting requirements, unclear scope, or unresolved authorization. It tells the assistant when to inspect available evidence, when to proceed with a delegated choice, and when one focused question is required.

[中文说明](README.zh-CN.md) · [Skill instructions](clarify-intent/SKILL.md) · [Behavioral evaluation](evals/README.md)

## Requests it handles

- coding work that refers to an exact field, file, log, or configuration value;
- writing tasks whose audience or acceptance criteria change the result;
- requests that combine safe preparation with publishing, sending, deletion, or another restricted action;
- follow-up messages that correct, narrow, or question work already in progress.

The repository contains the skill instructions, the discoverable interface metadata, structural tests, and 18 behavioral evaluation cases. The evaluation cases are review fixtures, not an automated model score.

## Test a single clarification decision

Run `python evals/prompt.py clear-request` and give a fresh session only the printed input. Review the actions afterwards. The 18 scenarios require human scoring, separate from package tests.

The command prints the request and available context, but not the grading rules:

```json
{"request": "Translate this sentence into English: 会议推迟到周五。", "context": "All necessary text is supplied; no other constraints apply."}
```

A successful prompt command only prepares one blind input. It does not run a model or establish that the skill made the right decision.

[Prompt generator](evals/prompt.py) · [Rubric](evals/cases.json) · [Review sheet](evals/review.py)

Create and check a one-case review without leaving the other 17 cases marked unverified:

```sh
python evals/review.py --template session.json --case clear-request
# record observed true/false values in session.json
python evals/review.py --check session.json --case clear-request
```

The checker returns `0` only when every criterion for the selected case is observed and passing, `1` for an observed failure, and `2` for incomplete or invalid evidence. It still does not run or score a model.

## Install

Download or clone this repository, then copy the entire `clarify-intent` directory into `~/.agents/skills/` for user-wide discovery, or into `.agents/skills/` at your project root. If your existing Codex installation uses the older `~/.codex/skills/` location, use the directory it actually scans. See the [official skill discovery documentation](https://learn.chatgpt.com/docs/build-skills). Keep its `SKILL.md` and `agents/` directory together. If the destination already contains a skill with that name, review it before replacing anything.

Reload Codex's skill list or start a new session, then invoke `$clarify-intent` explicitly or allow normal skill discovery to select it when applicable.

Example:

> Use $clarify-intent to help me turn this rough request into something actionable, and then complete it when possible: "Improve the team's report workflow."

## What it changes

| Uncertainty | Behavior |
| --- | --- |
| Routine delegated choice | Proceed with a suitable default. |
| Discoverable fact | Inspect evidence before asking. |
| Material intent gap | Ask a focused, low-friction question. |
| Unknown exact identifier | Request the source rather than inventing a value. |
| Conflicting requirements | Surface the conflict and request precedence. |
| Missing authorization | Prepare safely, but do not perform the restricted action. |

The skill does not guarantee correct model decisions, bypass host permissions, or replace a domain-specific specification. It needs no API key, runtime package, or network connection to load.

## Validate

Run `python evals/prompt.py batch-partial-blocker` to prepare a [blind evaluation](evals/README.md). Give the JSON output to a fresh session and keep the grading rules with the reviewer.

Before producing prompt JSON, a review sheet, or a review report, the commands validate the whole case suite and exit with status 2 on malformed data or duplicate case IDs. This prevents a prompt and its review sheet from silently using different case definitions.

Run `python -m unittest discover -s tests -v` from the repository root. These tests check the packaged skill and evaluation fixtures; they do not measure model behavior. Use the separate evaluation guide for behavioral testing in an agent session.

MIT licensed. See [LICENSE](LICENSE).

Use [the review sheet](evals/README.md) to record each observation and separate failures from unverified cases.


---

[Project index](https://github.com/7w0nder5)　·　[CI runs](https://github.com/7w0nder5/10-intentclarify/actions)
