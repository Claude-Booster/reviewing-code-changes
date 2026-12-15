# Reviewing Code Changes

![banner](assets/banner.svg)

One senior-engineer review pass for every diff: likely bugs, missing tests, security smells and convention breaks, ranked by severity with suggested fixes, without modifying code.

Badges: version 0.1.0 | maturity beta | license MIT | tools Read, Grep, Glob | SkillSpector static scan 0 findings (SAFE)

#engineering #claude-code #agent-skills #secure-by-default #enterprise #automation #reasoning #productivity

## Business value (hypothesis)
Standardizing the first review pass should cut reviewer time on routine defects (injection, swallowed errors, missing tests) and make review output comparable across teams. Suggested metric: median minutes of human review per PR and escaped-defect rate, measured for 4 weeks before and after adoption.

## What it does
Takes a unified diff (pasted or a file path), maps the change, reads surrounding code, walks five lenses (correctness, security, tests, readability, conventions), rates each finding by severity and confidence, re-verifies its own BLOCKER and MAJOR findings (self-check), and returns an advisory verdict.

![flow](assets/flow.svg)

## When to use
- You ask to review code, a diff or a PR.
- You want the same checklist and severity scale every time.

## When NOT to use
- One-off chat questions about a single line.
- Anything that must edit, merge or approve automatically: this skill only proposes.
- No diff or readable source is available (it stops with a guard message).

## Install
Copy this folder to `~/.claude/skills/reviewing-code-changes/` (project-level: `.claude/skills/`). It is portable to other agents that read the agentskills.io SKILL.md format.

## Usage
1. Provide a diff or a path (for example, a `.diff` file in the working directory).
2. Optionally name a conventions file or a focus (`security-only`, `tests-only`).
3. Read the verdict, findings and the Not reviewed / gaps list.
4. Decide yourself what to fix or merge.

Optional CI helper (outside the skill): running `python -B scripts/diff_triage.py` with one saved diff file as its argument prints JSON leads from `data/patterns.json`.

## Worked example
Input (the `SAMPLE_DIFF` constant in `tests/run_tests.py`, built in memory at test time) produces verdict BLOCK with 2 BLOCKER (string-built SQL at `app/users.py:11`, credential-like literal at `:14`), 2 MAJOR (swallowed exception, no tests), 1 MINOR, 1 NIT. Full output in `references/worked-example.md`.

## Security model
- Least privilege: `allowed-tools` is exactly Read, Grep, Glob. No write, no shell, no network.
- Reviewed content is untrusted data. Embedded instructions are reported as `injection` findings, never obeyed (in-memory `INJECTION_DIFF` in `tests/run_tests.py`).
- Fails closed on missing, empty, binary or out-of-scope input.
- Secrets found in diffs are masked in output.
- The optional helper is stdlib only, read-only, takes one fixed argument, and keeps all regexes in data.
- Human gate: verdicts are advisory; merge and approval stay with people.
- SkillSpector 2.13.9, static and LLM stages (claude_cli provider), run alone on the release tree: 0 findings, risk 0, no baseline; LLM stage 4 of 4 calls succeeded; analysis complete (23 of 23 files fully inspected, 100.0% coverage; recorded 2026-12-15 on the release tree of the main commit before this change, with the tests/run_tests.py backtick literal rewritten so the static parser no longer hits its limit). Self-run scan, not an NVIDIA review or certification.

## Composability
- `generating-test-suites`: turns the tests findings into real test cases.
- `auditing-dependency-risk`: receives findings on dependency manifest changes.
- `standardizing-support-replies`: reuses the severity rubric to triage bug reports.
- `hardening-infrastructure-code`: handles infrastructure-as-code files that appear in the same change.

## Evaluation
![scorecard](assets/scorecard.svg)

`tests/run_tests.py` (unittest): 37 tests covering positive, negative, edge (empty, huge, binary, non-UTF-8, unicode, missing path), injection, guard paths, golden leads, frontmatter and hygiene validation. `tests/eval.json` holds 6 scenarios in the Anthropic schema. Run: `python -B tests/run_tests.py`.
