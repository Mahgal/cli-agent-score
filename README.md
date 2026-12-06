# cli-agent-score

![cli-agent-score demo](demo.png)

**Score any CLI on the four things an AI agent needs from it — working `--help`, machine-readable output, `--version`, and no interactive prompts — in one 0–100 scorecard.** Scoring the three bundled fixtures takes **0.090 s** (median of 7 `--demo` runs, measured 2026-12-06). Stdlib only.

**Status 2026-12-06:** agent tooling still owns the charts — RinDig/icm-architect leads the 2026-12-05 star-velocity window at +2,464 and mattpocock/skills gained +1,125 in a day (ghtrends.dev and CopoHub, checked 2026-12-06). This refresh adds a Markdown scorecard for PR comments, a `--fail-under` CI gate, and wider machine-readable-output detection (`--format`, `-o json`).

## Why now

"Make all software usable by agents through a CLI" hit #3 on GitHub Trending on 2026-11-27 (HKUDS/CLI-Anything, +746 stars). Building agent-ready CLIs is the wave; cli-agent-score is the measuring stick: point it at your own CLI before shipping and see exactly which agent-readiness checks fail, instead of finding out when an agent hangs on a prompt.

## Quick start (30 seconds, zero setup)

```bash
git clone https://github.com/Mahgal/cli-agent-score.git
cd cli-agent-score
python3 cli_agent_score.py --demo          # bundled fixtures
python3 cli_agent_score.py git curl jq     # probe real CLIs on your PATH
python3 cli_agent_score.py mytool --markdown --fail-under 70   # PR comment + CI gate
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

Scoring: `--help` exits 0 with usage (30), machine-readable output present (`--json`, `--output`, `--format`, `-o json`) (30), runs with stdin closed without hanging (25), `--version` works (15). Grades A–F. Exit code is 1 if any checked CLI scores below `--fail-under` (default 50; the demo exits 1 by design because of `legacy-tool`), 0 otherwise, 2 on usage error. `--json` emits the full scorecard for CI and `--markdown` emits a table you can paste into a PR.

Honest limits: the probe reads `--help` text for JSON flags rather than exercising every subcommand, and "noninteractive" means the help probe returned promptly with stdin closed — a CLI can still prompt deeper in a subcommand. It is a fast first screen, not a certification.

## Tests

```bash
python3 tests/run_tests.py   # 11/11, stdlib only
```

Covers scoring weights, grade boundaries, missing-key handling, missing-binary probing, Markdown rendering, the `--fail-under` gate, and exit codes.

## License

MIT
