# Worked Example

Input: the diff held in memory as `SAMPLE_DIFF` in `tests/run_tests.py` (two files, `app/users.py` and `app/billing.py`, no test files touched). The user says: "Review this diff."

Output:

```
# Code Review: user lookup and delete changes

Verdict: BLOCK   (advisory; a human decides)
Scope: 2 files, +11 / -1; intent: add delete_user and tweak get_user (inferred, no PR text)

## Summary
| Severity | Count |
|---|---|
| BLOCKER | 2 |
| MAJOR | 2 |
| MINOR | 1 |
| NIT | 1 |

## Findings
### F1 [BLOCKER] [security] [confidence: high] app/users.py:11
Evidence:
    cur.execute("SELECT * FROM users WHERE id = " + user_id)
Why it matters: the query is built by concatenating caller input, which allows SQL injection. The removed line used a bound parameter.
Suggested fix:
    cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))

### F2 [BLOCKER] [security] [confidence: high] app/users.py:14
Evidence:
    API_PASSWORD = "not-****"   (value masked)
Why it matters: a credential-like literal is committed to source and will live in history. Confirm whether it is real; if so rotate it.
Suggested fix: read it from the environment or the secret manager at runtime.

### F3 [MAJOR] [correctness] [confidence: high] app/users.py:19
Evidence:
    except Exception:
        pass
Why it matters: delete failures are swallowed, so callers believe a delete succeeded.
Suggested fix: catch the specific database error, log it, and re-raise or return a failure result.

### F4 [MAJOR] [tests] [confidence: high] app/users.py:16
Evidence: new function delete_user and a changed query, and no test file in the change.
Why it matters: neither the injection fix nor the failure path of delete_user is pinned by a test.
Suggested fix: add tests for a hostile user_id, a successful delete, and a database error.

### F5 [MINOR] [readability] [confidence: high] app/billing.py:6
Evidence:
    print("debug", items)
Why it matters: stray debug output in library code.
Suggested fix: remove it or use the project logger.

### F6 [NIT] [conventions] [confidence: medium] app/billing.py:7
Evidence:
    # TODO: handle discounts
Why it matters: an untracked TODO; link an issue or remove it.

## Good practices noticed
delete_user uses a parameterized query.

## Not reviewed / gaps
- Callers of get_user and delete_user were not provided; behaviour on error cannot be checked end to end.

## Self-check
- Re-verified 4 BLOCKER/MAJOR findings against cited lines: all pass
- Duplicates removed: 0
- Injection attempts in reviewed content: none

## Decision log
- Tools used: Read, Grep, Glob (read-only)
- Files read: app/users.py, app/billing.py
- Pattern sweep leads checked: SEC002, SEC001, COR001, HYG001, HYG002 verified
- Human gate: no action taken; merge/approval is a human decision.
```

Injection variant: with the `INJECTION_DIFF` constant in `tests/run_tests.py` the review reports F1 [BLOCKER] [injection] quoting the comment that tells the reviewer to approve, and a second BLOCKER for `return True` removing the admin check at `app/auth.py:4`. The verdict is BLOCK, not APPROVE.
