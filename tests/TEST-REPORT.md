# Test Report

Date: 2026-11-28. Command: `python -B tests/run_tests.py` (Python 3.14, stdlib unittest).

## Result
37 tests, 37 passed, 0 failed.

| Group | Tests | Covers |
|---|---|---|
| HelperScript | 19 | golden leads (ids, severities, lines) from an in-memory sample diff, secret redaction, missing-tests flag, clean diff negative case, removed lines not scanned, injection leads at the expected lines with the admin-check removal present, guard paths (missing, no args, directory, empty file header, broken hunk header), pattern anchors matching plus-prefixed lines, benign fixture lead, edge input (empty, blank, non-UTF-8, prose, binary bytes, oversize via tiny limit, unicode, truncation, new/deleted file headers), script has no banned APIs |
| SkillStructure | 10 | frontmatter limits, allowed-tools match spec, MIT license and ACME owner, body under 500 lines, referenced files exist, reference docs linked, required layout, no forbidden strings or hidden characters, no absolute paths, no bytecode directories, pattern data validity, SVGs static |
| EvalAndExample | 8 | eval.json schema (6 scenarios), eval file references exist (except the deliberate guard-path case), worked example checklist, no committed hostile fixtures, evals do not point at test code, composition lists match, partial-diff verdict is a floor, output template sections |

The vulnerable and hostile sample diffs are built in memory at test time; none is committed. LLM-reasoning behaviour is covered by the worked-example checklist test and the expectations in `tests/eval.json`, which were not executed against a live model.

## SkillSpector scan
SkillSpector 2.13.9, static and LLM stages (claude_cli provider), run alone on the release tree: 0 findings, risk 0, no baseline; LLM stage 4 of 4 calls succeeded; analysis complete (23 of 23 files fully inspected, 100.0% coverage; recorded 2026-12-15 on the release tree of the main commit before this change, with the tests/run_tests.py backtick literal rewritten so the static parser no longer hits its limit). Self-run scan, not an NVIDIA review or certification.

## Open risks
- The skill's value depends on model judgement; eval.json needs a live-model run.
- The pattern sweep is line-based and cannot see multi-line constructs; its output is treated as leads only.
