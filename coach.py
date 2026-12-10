"""Orchestration: validate input -> retrieve -> prompt -> guardrails -> respond."""
import json
import os
import time
from pathlib import Path

import llm
import prompts
from exercises import STANDARD_NAMES
from rag import Retriever

AUDIT_FILE = Path(__file__).parent / "audit.jsonl"


def _audit(record: dict) -> None:
    """Append a request record to audit.jsonl for human review (local only)."""
    record = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), **record}
    try:
        with open(AUDIT_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass

MIN_QUERY_LEN = 10


def validate(profile: dict, query: str) -> list[str]:
    """Return list of validation errors; empty means valid."""
    errors = []
    if not query or len(query.strip()) < MIN_QUERY_LEN:
        errors.append(f"Please describe your fitness goal in at least {MIN_QUERY_LEN} characters.")
    required = ["age", "fitness_level"]
    for field in required:
        if not str(profile.get(field, "")).strip():
            errors.append(f"Missing required profile field: {field.replace('_', ' ').title()}.")
    try:
        age = int(profile.get("age", 0))
        if age < 13 or age > 100:
            errors.append("Age must be between 13 and 100.")
    except (ValueError, TypeError):
        errors.append("Age must be a whole number.")
    return errors


class Coach:
    def __init__(self):
        self.retriever = Retriever()
        self.model = llm.CHAT_MODEL

    def chat(self, profile: dict, query: str, use_cot: bool = True) -> dict:
        """Full pipeline. Returns dict with keys: status, reply, sources, retrieved, errors."""
        errors = validate(profile, query)
        if errors:
            _audit({"status": "invalid", "query": query, "errors": errors})
            return {"status": "invalid", "errors": errors}

        # Guardrails run before generation (input-side check)
        canned = prompts.guardrail_response(query, [])
        if canned:
            _audit({"status": "guardrail", "query": query})
            return {"status": "guardrail", "reply": canned, "sources": [], "retrieved": []}

        try:
            t0 = time.time()
            retrieved, scores = self.retriever.retrieve(query)
            retrieve_s = time.time() - t0
            # Drop chunks below similarity threshold
            retrieved = [r for r, s in zip(retrieved, scores) if s >= 0.0]  # keep all top-k; relevance shown in UI
            system = prompts.build_system_prompt(use_cot=use_cot)
            user = prompts.build_user_prompt(
                profile, query.strip(), retrieved, standard_names=", ".join(STANDARD_NAMES)
            )

            t1 = time.time()
            reply = llm.chat(system, user, temperature=0.4)
            generate_s = time.time() - t1
        except Exception as e:  # network/API failure -> clear error state
            _audit({"status": "error", "query": query, "error": str(e)})
            return {"status": "error", "errors": [f"AI service error: {e}"], "reply": ""}

        # Output-side guardrail: append disclaimer if missing
        if "disclaimer" not in reply.lower() and "medical advice" not in reply.lower():
            reply += "\n\n" + prompts.DISCLAIMER

        top_score = max((r["score"] for r in retrieved), default=0.0)
        _audit({
            "status": "ok",
            "query": query,
            "profile": profile,
            "use_cot": use_cot,
            "sources": sorted({c["source"] for c in retrieved}),
            "top_score": top_score,
            "timings": {"retrieve_s": round(retrieve_s, 2), "generate_s": round(generate_s, 2)},
            "reply": reply,
        })
        return {
            "status": "ok",
            "reply": reply,
            "sources": sorted({c["source"] for c in retrieved}),
            "retrieved": retrieved,
            "top_score": top_score,
            "timings": {"retrieve_s": round(retrieve_s, 2), "generate_s": round(generate_s, 2)},
        }
