import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from cli_agent_score import score, render, render_markdown, probe, DEMO_SPECS, main

def test_perfect_score():
    s = {"name": "x", "help_ok": True, "json_flag": True, "version_ok": True, "noninteractive": True}
    assert score(s) == (100, "A")

def test_zero_score():
    s = {"name": "x", "help_ok": False, "json_flag": False, "version_ok": False, "noninteractive": False}
    assert score(s) == (0, "F")

def test_grade_boundaries():
    base = {"name": "x", "help_ok": True, "json_flag": True, "version_ok": False, "noninteractive": True}
    assert score(base) == (85, "B")
    base["noninteractive"] = False
    assert score(base) == (60, "C")

def test_missing_keys_count_as_false():
    assert score({"name": "x"}) == (0, "F")

def test_render_lists_missing():
    text = render(DEMO_SPECS)
    assert "legacy-tool" in text and "json_flag" in text

def test_probe_missing_binary():
    s = probe("definitely-not-a-real-cli-xyz")
    assert s["help_ok"] is False and score(s)[0] == 0

def test_demo_exit_code():
    assert main(["--demo"]) == 1  # legacy-tool drags below 50

def test_no_args_exit_code():
    assert main([]) == 2

def test_markdown_scorecard():
    text = render_markdown(DEMO_SPECS)
    assert text.startswith("| CLI | Score | Grade | Missing |")
    assert "| kubectl | 100 | A | nothing |" in text

def test_fail_under_threshold():
    assert main(["--demo", "--fail-under", "0"]) == 0
    assert main(["--demo", "--fail-under", "100"]) == 1

def test_markdown_exit_code():
    assert main(["--demo", "--markdown", "--fail-under", "0"]) == 0
