"""Deterministic diff triage helper for the reviewing-code-changes skill.

Usage: python -B diff_triage.py PATH_TO_DIFF
Read-only. Stdlib only. Prints JSON (leads, not verdicts) to stdout.
Exit codes: 0 ok, 2 guard failure (message on stderr, fail closed).
"""
import json
import re
import sys
from pathlib import Path

HUNK = r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@"
DATA = Path(__file__).resolve().parent.parent / "data" / "patterns.json"


def guard(msg):
    sys.stderr.write("GUARD: " + msg + "\n")
    sys.exit(2)


def load_config():
    try:
        cfg = json.loads(DATA.read_text(encoding="utf-8"))
        classes = dict(cfg["file_classes"])
        pats = list(cfg["patterns"])
        for rx in list(classes.values()) + [p["regex"] for p in pats]:
            re.search(rx, "")
    except (OSError, ValueError, KeyError, re.error) as exc:
        guard("pattern data unreadable or invalid: %s" % exc)
    return cfg, classes, pats


def read_diff(arg, max_bytes):
    path = Path(arg)
    if not path.is_file():
        guard("path is missing or not a regular file")
    if path.stat().st_size > max_bytes:
        guard("input larger than %d bytes; split the diff" % max_bytes)
    return check_raw(path.read_bytes())


def check_raw(raw):
    """Validate raw bytes and return decoded text; exits with a guard message on failure."""
    if b"\x00" in raw:
        guard("binary input rejected")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        guard("input is not valid UTF-8")
    if not text.strip():
        guard("input is empty")
    return text


def shorten(text, limit):
    return text.strip()[:limit]


def classify(name, classes):
    for kind in ("test", "doc", "manifest", "config"):
        if re.search(classes[kind], name):
            return kind
    return "source"


def parse(text):
    files = {}
    added = []
    cur = None
    old_rem = new_rem = 0
    new_no = 0
    old_name = None
    hunks = 0
    for line in text.splitlines():
        if old_rem > 0 or new_rem > 0:
            tag, body = line[:1], line[1:]
            if tag == "+":
                new_rem -= 1
                files[cur]["added"] += 1
                added.append((cur, new_no, body))
                new_no += 1
                continue
            if tag == "-":
                old_rem -= 1
                files[cur]["removed"] += 1
                continue
            if tag == " " or line == "":
                old_rem -= 1
                new_rem -= 1
                new_no += 1
                continue
            if tag == "\\":
                continue
        if line.startswith("--- "):
            old_name = line[4:].strip()
            if old_name.startswith("a/"):
                old_name = old_name[2:]
        elif line.startswith("+++ "):
            name = line[4:].strip()
            if name == "/dev/null":
                name = old_name or name
            elif name.startswith("b/"):
                name = name[2:]
            if not name:
                guard("empty file name in diff header")
            cur = name
            files.setdefault(cur, {"path": cur, "added": 0, "removed": 0})
        else:
            m = re.match(HUNK, line)
            if m and cur is not None:
                old_rem = int(m.group(2) if m.group(2) is not None else 1)
                new_rem = int(m.group(4) if m.group(4) is not None else 1)
                new_no = int(m.group(3))
                hunks += 1
    if hunks == 0:
        guard("no valid hunk header found")
    return files, added


def analyze(text):
    """Analyze diff text in memory and return the result dict."""
    cfg, classes, pats = load_config()
    files, added = parse(text)
    if not files:
        guard("no unified diff file headers found")
    limit = cfg["limits"]["max_line_chars"]
    hits = []
    for path, no, body in added:
        for p in pats:
            if re.search(p["regex"], body):
                shown = "<redacted>" if p.get("redact") else shorten(body, limit)
                hits.append({"id": p["id"], "severity": p["severity"],
                             "category": p["category"], "file": path,
                             "line": no, "text": shown, "message": p["message"]})
    out_files = []
    for path in sorted(files):
        entry = dict(files[path])
        entry["class"] = classify(path, classes)
        out_files.append(entry)
    classes_seen = [f["class"] for f in out_files]
    gap = "source" in classes_seen and "test" not in classes_seen
    result = {
        "files": out_files,
        "totals": {"files": len(out_files),
                   "added": sum(f["added"] for f in out_files),
                   "removed": sum(f["removed"] for f in out_files)},
        "missing_tests_flag": gap,
        "leads": hits,
        "note": "Leads only. Verify each by reading the code before reporting.",
    }
    return result


def main():
    if len(sys.argv) != 2:
        guard("expected exactly one argument: path to a unified diff")
    cfg = load_config()[0]
    text = read_diff(sys.argv[1], cfg["limits"]["max_bytes"])
    print(json.dumps(analyze(text), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
