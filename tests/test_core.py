"""Tests for FitGenie core logic — no API calls required."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from coach import validate
from prompts import (
    build_system_prompt,
    build_user_prompt,
    check_high_risk,
    check_medical_request,
    guardrail_response,
)
from rag import chunk_text

GOOD_PROFILE = {"age": "28", "fitness_level": "Beginner"}


def test_validate_accepts_good_input():
    assert validate(GOOD_PROFILE, "I want to lose weight at home") == []


def test_validate_rejects_short_query():
    errors = validate(GOOD_PROFILE, "hi")
    assert any("10 characters" in e for e in errors)


def test_validate_rejects_missing_fields():
    errors = validate({"age": "", "fitness_level": ""}, "a valid long enough query")
    assert len(errors) >= 2


def test_validate_rejects_bad_age():
    p = dict(GOOD_PROFILE, age="abc")
    assert any("whole number" in e for e in validate(p, "a valid long enough query"))
    p = dict(GOOD_PROFILE, age="200")
    assert any("13 and 100" in e for e in validate(p, "a valid long enough query"))


def test_chunk_text_produces_chunks():
    text = "\n\n".join(f"Paragraph {i} with some fitness content." for i in range(30))
    chunks = chunk_text(text)
    assert len(chunks) > 1
    assert all(len(c) <= 800 for c in chunks)


def test_cot_toggle_changes_prompt():
    cot = build_system_prompt(use_cot=True)
    base = build_system_prompt(use_cot=False)
    assert cot != base
    assert "step by step" in cot.lower()


def test_user_prompt_includes_context_and_sources():
    prompt = build_user_prompt(
        GOOD_PROFILE,
        "lose weight",
        [{"source": "Strength Training", "score": 0.7, "text": "chunk"}],
    )
    assert "Strength Training" in prompt
    assert "0.70" in prompt
    assert "lose weight" in prompt


def test_medical_request_detected():
    assert check_medical_request("what dose of ibuprofen should I take")
    assert not check_medical_request("how do I lose weight")


def test_high_risk_detected():
    assert check_high_risk("I have chest pain when exercising")
    assert check_high_risk("I'm pregnant, is this safe")
    assert not check_high_risk("I want to build muscle")


def test_guardrail_response_for_medical():
    resp = guardrail_response("should I take medication for pain", [])
    assert resp is not None
    assert "physician" in resp.lower() or "pharmacist" in resp.lower()


def test_guardrail_response_none_for_safe_query():
    assert guardrail_response("beginner workout plan for weight loss", []) is None
