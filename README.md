# cli-agent-score

![cli-agent-score demo](demo.png)

**Score any CLI on the four things an AI agent needs from it — working `--help`, machine-readable output, `--version`, and no interactive prompts — in one 0–100 scorecard.** Scoring the three bundled fixtures takes **0.056 s** (median of 7 `--demo` runs, measured 2026-11-27). Stdlib only.

## Why now

"Make all software usable by agents through a CLI" is #3 on GitHub Trending today (HKUDS/CLI-Anything, +746 stars, trendoday.com checked 2026-11-27). Building agent-ready CLIs is the wave; cli-agent-score is the measuring stick: point it at your own CLI before shipping and see exactly which agent-readiness checks fail, instead of finding out when an agent hangs on a prompt.

## Quick start (30 seconds, zero setup)

```bash
git clone https://github.com/Mahgal/cli-agent-score.git
cd cli-agent-score
python3 cli_agent_score.py --demo          # bundled fixtures
python3 cli_agent_score.py git curl jq     # probe real CLIs on your PATH
```

## What it shows

Real output of `python3 cli_agent_score.py --demo` (captured verbatim to `demo.txt`):

```text
cli-agent-score  3 CLI(s) checked
CLI               Score Grade  Missing
--------------------------------------------------------------
git                  70     B  json_flag
kubectl             100     A  nothing
legacy-tool           0     F  help_ok, json_flag, version_ok, noninteractive
```

Scoring: `--help` exits 0 with usage (30), `--json`/`--output` present (30), runs with stdin closed without hanging (25), `--version` works (15). Grades A–F. Exit code is 1 if any checked CLI scores below 50 (the demo exits 1 by design because of `legacy-tool`), 0 otherwise, 2 on usage error. `--json` emits the full scorecard for CI.

Honest limits: the probe reads `--help` text for JSON flags rather than exercising every subcommand, and "noninteractive" means the help probe returned promptly with stdin closed — a CLI can still prompt deeper in a subcommand. It is a fast first screen, not a certification.

## Tests

```bash
python3 tests/run_tests.py   # 8/8, stdlib only
```

Covers scoring weights, grade boundaries, missing-key handling, missing-binary probing, and exit codes.

## License

MIT
