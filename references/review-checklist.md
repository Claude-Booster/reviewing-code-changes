# Review Checklist

Walk the lenses in order. Each question is answered from evidence in the diff or surrounding code, never from assumption.

## 1. Correctness
- Does the change do what its stated or inferred intent says?
- Off-by-one, inverted conditions, wrong operator (`=` vs `==`), unhandled null/empty/zero.
- Error paths: swallowed exceptions, missing cleanup, resources not closed, partial writes.
- Concurrency: shared mutable state, races, missing awaits, non-atomic check-then-act.
- Changed signatures or return shapes: are all callers updated (Grep them)?
- Edge inputs: empty collections, huge inputs, unicode, time zones, negative numbers.

## 2. Security
- Injection: string-built SQL, shell commands, HTML, paths from user input.
- Secrets or tokens committed; credentials in logs.
- Authentication and authorization checks present on new endpoints and actions.
- Unsafe deserialization, dynamic code execution, disabled TLS verification, weak hashes.
- Sensitive data in error messages or telemetry.
- New dependencies or loosened version pins (escalate to auditing-dependency-risk).

## 3. Tests
- Is every new branch, error path and bug fix covered by a test in the same change?
- Do tests assert behaviour (outputs, effects), not just that code runs?
- Skipped, disabled or deleted tests; assertions weakened; snapshots regenerated blindly.
- Flaky patterns: sleeps, real network, shared global state, wall-clock time.
- Source files changed with no test file touched is a gap to report, with the specific cases missing.

## 4. Readability and maintainability
- Names reveal intent; functions do one thing; nesting depth reasonable.
- Dead code, commented-out blocks, stray debug output, unexplained magic numbers.
- Comments explain why, and still match the code.
- Duplication that a nearby helper already covers (Grep before claiming).

## 5. Conventions
- Matches the supplied conventions file; otherwise matches neighbouring code.
- Formatting, import order, naming case, file layout, public API docs.
- Commit and PR hygiene: scope matches title, unrelated changes flagged, migrations and config documented.
- Backward compatibility and rollout: flags, versioning, changelog where the project uses them.

## Not in scope
Running the code or tests, auto-fixing, style rewrites unrelated to the change, and judging product decisions.
