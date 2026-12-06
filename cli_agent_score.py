#!/usr/bin/env python3
"""Score how agent-friendly a CLI is.

Agents drive CLIs blind: they need --help that works, machine-readable
output, meaningful exit codes, and no interactive prompts. This tool
checks those four things and prints a 0-100 scorecard.
"""
import argparse, json, shutil, subprocess, sys

DEMO_SPECS = [
    {"name": "git", "help_ok": True, "json_flag": False, "version_ok": True, "noninteractive": True},
    {"name": "kubectl", "help_ok": True, "json_flag": True, "version_ok": True, "noninteractive": True},
    {"name": "legacy-tool", "help_ok": False, "json_flag": False, "version_ok": False, "noninteractive": False},
]

CHECKS = [("help_ok", "--help exits 0 and prints usage", 30),
          ("json_flag", "machine-readable output (--json/--output)", 30),
          ("version_ok", "--version works", 15),
          ("noninteractive", "runs without a TTY / prompts", 25)]

def score(spec):
    total = sum(w for k, _, w in CHECKS if spec.get(k))
    grade = "A" if total >= 90 else "B" if total >= 70 else "C" if total >= 50 else "D" if total >= 30 else "F"
    return total, grade

def render(specs):
    lines = ["cli-agent-score  %d CLI(s) checked" % len(specs),
             "%-16s %6s %5s  %s" % ("CLI", "Score", "Grade", "Missing"),
             "-" * 62]
    for s in specs:
        total, grade = score(s)
        missing = ", ".join(k for k, _, _ in CHECKS if not s.get(k)) or "nothing"
        lines.append("%-16s %6d %5s  %s" % (s["name"], total, grade, missing))
    return "\n".join(lines)

def render_markdown(specs):
    lines = ["| CLI | Score | Grade | Missing |", "|---|---:|---|---|"]
    for s in specs:
        total, grade = score(s)
        missing = ", ".join(k for k, _, _ in CHECKS if not s.get(k)) or "nothing"
        lines.append(f"| {s['name']} | {total} | {grade} | {missing} |")
    return "\n".join(lines)

def probe(cmd):
    """Probe a real CLI. Returns a spec dict; missing binary -> all False."""
    spec = {"name": cmd, "help_ok": False, "json_flag": False,
            "version_ok": False, "noninteractive": False}
    if shutil.which(cmd) is None:
        return spec
    try:
        h = subprocess.run([cmd, "--help"], capture_output=True, text=True,
                           timeout=10, stdin=subprocess.DEVNULL)
        text = (h.stdout + h.stderr).lower()
        spec["help_ok"] = h.returncode == 0 and ("usage" in text or "options" in text)
        spec["json_flag"] = any(flag in text for flag in ("--json", "--output", "--format", "-o json", "output format"))
        spec["noninteractive"] = True  # returned promptly with stdin closed
        v = subprocess.run([cmd, "--version"], capture_output=True, text=True,
                           timeout=10, stdin=subprocess.DEVNULL)
        spec["version_ok"] = v.returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        pass
    return spec

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--demo", action="store_true", help="score bundled fixtures")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--markdown", action="store_true", help="emit a Markdown scorecard for PR comments")
    ap.add_argument("--fail-under", type=int, default=50, help="exit 1 when any CLI scores below this (default 50)")
    ap.add_argument("commands", nargs="*", help="CLI names to probe")
    args = ap.parse_args(argv)
    if args.demo:
        specs = DEMO_SPECS
    elif args.commands:
        specs = [probe(c) for c in args.commands]
    else:
        ap.print_usage(sys.stderr); return 2
    if args.json:
        print(json.dumps([dict(s, score=score(s)[0], grade=score(s)[1]) for s in specs], indent=2))
    elif args.markdown:
        print(render_markdown(specs))
    else:
        print(render(specs))
    return 0 if all(score(s)[0] >= args.fail_under for s in specs) else 1

if __name__ == "__main__":
    sys.exit(main())
