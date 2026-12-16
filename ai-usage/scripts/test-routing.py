#!/usr/bin/env python3
"""Focused routing regression check: python3 ai-usage/scripts/test-routing.py"""
import importlib.machinery
import importlib.util
from pathlib import Path

script = Path(__file__).with_name("ai-usage")
source = script.read_text()
assert 'find_bin("gemini")' not in source
assert 'find_bin("cursor-agent")' not in source
loader = importlib.machinery.SourceFileLoader("ai_usage", str(script))
spec = importlib.util.spec_from_loader(loader.name, loader)
assert spec is not None
usage = importlib.util.module_from_spec(spec)
loader.exec_module(usage)


def provider(family, five=80, week=80, installed=True, logged_in=True):
    return usage.bucket(family=family, installed=installed, logged_in=logged_in,
                        five_hour_remaining_pct=five, weekly_remaining_pct=week)


buckets = {
    "claude": provider("anthropic", 91, 81),
    "agy_gemini": provider("google", 90, 80),
    "codex": provider("openai", 99, 99),
}
ordinary = usage.route(buckets)
hard = usage.route(buckets, difficulty="very_difficult")
mechanical = ordinary["stages"]["worker_mechanical"]
assert ordinary["stages"]["orchestrator"]["model"] == usage.CODEX_ASTRA
assert hard["stages"]["orchestrator"]["model"] == usage.CODEX_ASTRA
for route_case in (ordinary, hard):
    assert route_case["stages"]["orchestrator"]["effort"] == "medium"
    assert route_case["stages"]["orchestrator"]["launch"] == 'codex -m gpt-6.3-astra -c model_reasoning_effort="medium"'
assert ordinary["stages"]["worker"]["model"] == usage.CODEX_ASTRA
assert ordinary["stages"]["worker"]["effort"] == "low"
assert mechanical["model"] == usage.CODEX_ASTRA
assert mechanical["effort"] == "low"
assert ordinary["verifiers_by_worker_family"]["google"]["family"] != "google"
fallback = usage.route({"agy_gemini": provider("google"), "codex": provider("openai")})
assert fallback["stages"]["worker"]["model"] == usage.AGY_HYDROGEN_MEDIUM
assert fallback["stages"]["worker"]["bucket"] == "agy_gemini"
assert "spike" not in ordinary["stages"]
assert set(buckets) == {"claude", "agy_gemini", "codex"}
blocked = usage.route({"claude": provider("anthropic", None, None),
                       "agy_gemini": provider("google", None, None),
                       "codex": provider("openai", None, None)})
assert blocked["stages"]["orchestrator"] is None
assert blocked["stages"]["worker"] is None
assert blocked["stages"]["worker_mechanical"] is None
print("routing regression checks passed")
