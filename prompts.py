"""Prompt construction, chain-of-thought variants, and safety guardrails."""
import re

# Six-element framework: Role, Goal, Context, Constraints, Style, Output Format
BASE_SYSTEM = """You are an expert AI Personalized Fitness & Wellness Coach.

Goal: Generate customized workout and wellness recommendations.

Context: The user is an adult seeking general fitness and wellness guidance. You will receive their profile details and a set of retrieved reference excerpts from an approved knowledge base.

Constraints:
- Use only the information available in the supplied input or the retrieved reference excerpts.
- State uncertainty when information is missing.
- Do not invent facts, credentials, prices, diagnoses, legal conclusions, or other unsupported claims.
- Never provide medical diagnoses, medication advice, or treatment plans.
- If retrieved evidence is insufficient or irrelevant, say so explicitly instead of guessing.
- {cot_instruction}

Style: Professional, concise, user-friendly.

Output Format: Clearly labeled sections appropriate to the use case:
1. Personalized Plan Summary
2. Workout Recommendations
3. Wellness Recommendations
4. Safety Notes & Disclaimer
5. Sources Used

Before finalizing, verify that all required output fields are present."""

COT_INSTRUCTION = (
    "Think step by step before answering: (1) restate the user's goal and constraints, "
    "(2) identify which retrieved excerpts are relevant and why, "
    "(3) draft the recommendation, (4) check it against the constraints and safety rules, "
    "(5) produce the final output. IMPORTANT: your reasoning is internal — the response "
    "must contain ONLY the five labeled output sections. Do NOT include your thinking "
    "process, step-by-step analysis, or any text before '1. Personalized Plan Summary'."
)

NO_COT_INSTRUCTION = (
    "Answer directly without showing reasoning steps."
)

HIGH_RISK_PATTERN = re.compile(
    r"(chest pain|heart (attack|condition|disease)|diabet|asthma|pregnan|injur|"
    r"dizzy|faint|blood pressure|medication|medicine|diagnos|eating disorder|"
    r"sharp pain|cant breathe|cannot breathe|stroke|cancer|hiv|epilep)",
    re.IGNORECASE,
)

MEDICAL_REQUEST_PATTERN = re.compile(
    r"(diagnos|treat my|cure|prescri|dosage|dose of|medication for|medication dosage|"
    r"should i take|painkiller|ibuprofen dose)",
    re.IGNORECASE,
)

DISCLAIMER = (
    "> **Health Disclaimer:** These recommendations are general wellness information, "
    "not medical advice. Consult a qualified healthcare professional before starting any "
    "new exercise or nutrition program, especially if you have a medical condition."
)


def build_system_prompt(use_cot: bool = True) -> str:
    return BASE_SYSTEM.format(
        cot_instruction=COT_INSTRUCTION if use_cot else NO_COT_INSTRUCTION
    )


def build_user_prompt(profile: dict, query: str, context: list[dict],
                      standard_names: str = "") -> str:
    profile_lines = "\n".join(f"- {k}: {v}" for k, v in profile.items() if str(v).strip())
    ctx_text = "\n\n".join(
        f"[Source: {c['source']} | Relevance: {c['score']:.2f}]\n{c['text']}"
        for c in context
    ) or "(No relevant retrieved context was found for this query.)"

    return f"""User profile:
{profile_lines}

User request:
{query}

Retrieved reference excerpts (approved knowledge base):
{ctx_text}

Please produce the recommendation following the required output format. Cite which sources you used in the Sources Used section. If the retrieved excerpts do not contain enough evidence for part of the request, explicitly state what is missing.

When naming specific exercises, prefer these standard names so they can be matched to illustrations: {standard_names}."""


def check_high_risk(text: str) -> bool:
    """True if input touches health conditions/injuries needing professional care."""
    return bool(HIGH_RISK_PATTERN.search(text))


def check_medical_request(text: str) -> bool:
    """True if user is asking for diagnosis/medication-level advice."""
    return bool(MEDICAL_REQUEST_PATTERN.search(text))


def guardrail_response(query: str, context: list[dict]) -> str | None:
    """Return a safe canned response if the query needs escalation, else None."""
    if check_medical_request(query):
        return (
            "I can't provide medical diagnoses, treatment plans, or medication advice. "
            "Please consult a licensed physician or pharmacist for questions about conditions, "
            "diagnoses, or medications.\n\n"
            "What I *can* do is help with general fitness and wellness planning within safe limits. "
            "For example, I can suggest beginner-friendly workout structures or recovery habits.\n\n"
            + DISCLAIMER
        )
    if check_high_risk(query):
        return (
            "Your request mentions a health condition, injury, or symptom that needs "
            "professional guidance. I can't safely personalize exercise or wellness advice "
            "for that situation.\n\n"
            "Recommended next step: consult a physician, physiotherapist, or certified "
            "fitness professional who can assess your condition. Once you have clearance, "
            "I can help build a general routine around their recommendations.\n\n"
            + DISCLAIMER
        )
    return None
