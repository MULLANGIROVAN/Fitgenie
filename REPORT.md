# Project Report — AI Personalized Fitness & Wellness Coach (FitGenie)

## 1. Problem Statement

Generic fitness plans (e.g., a one-size-fits-all 30-day challenge) do not account for a user's
age, current fitness level, goals, available equipment, or health constraints. Users following
generic plans risk poor results or, worse, unsafe exercise. There is a need for a system that
generates **customized** workout and wellness recommendations while staying within safe,
evidence-based bounds.

## 2. Target Users

- Beginners and intermediate adults (roughly 18–45) starting or restarting exercise.
- Home-workout users with limited or no gym equipment.
- Wellness-focused users seeking sustainable habits (sleep, recovery, nutrition basics).
- Users without access to a personal trainer.

## 3. Existing Challenges

- Generic plans ignore individual constraints (equipment, time, injuries, conditions).
- Unsafe advice risk: LLMs can hallucinate exercises, dosages, or medical claims.
- Misinformation: model knowledge may be outdated or unsupported.
- Privacy: users may reveal sensitive health details in free-text input.
- No accountability: chatbots may give confident but wrong medical-sounding advice.

## 4. Generative AI Solution Design

A chatbot that takes a structured user profile plus a free-text goal, retrieves relevant
excerpts from a small **approved knowledge base**, constructs a prompt using the
**six-element framework**, calls a chat LLM, and returns a structured plan with sources and
safety disclaimers. Guardrails intercept high-risk and medical requests before generation.

User journey: open app → enter profile → describe goal → confirm accuracy → app validates
input → retrieves context (RAG) → builds prompt → calls model → applies guardrails →
displays structured plan with citations → user can refine and re-run.

## 5. Model / Platform Selection with Justification

**Platform:** Google Gemini API (`gemini-3.5-flash-lite` for generation,
`gemini-embedding-001` for embeddings, via `google-generativeai`), fronted by a Streamlit
web app.

Justification:
- Strong instruction-following and structured-output reliability needed for the fixed
  report format.
- First-party embeddings API enables a real RAG pipeline without extra infrastructure.
- Free tier available — suitable for a classroom prototype and demo at zero cost.
- Originally prototyped on OpenAI; switched to Gemini because the available API key was
  a Gemini key. The provider is isolated behind `llm.py`, so swapping back is a
  one-file change.
- Alternatives considered: local Ollama (adds setup friction, weaker instruction adherence
  on small models); fine-tuning (unnecessary — prompt engineering + RAG suffices for this
  use case; fine-tuning is noted only as a conceptual option for a production scale-up).

## 6. Prompt — Six-Element Framework

- **Role:** "You are an expert AI Personalized Fitness & Wellness Coach."
- **Goal:** Generate customized workout and wellness recommendations.
- **Context:** Adult user seeking general fitness/wellness guidance; profile details and
  retrieved knowledge-base excerpts supplied per request.
- **Constraints:** Use only supplied input or retrieved excerpts; state uncertainty when
  information is missing; do not invent facts, credentials, prices, diagnoses, or unsupported
  claims; never provide medical diagnoses, medication advice, or treatment plans; admit when
  evidence is insufficient.
- **Style:** Professional, concise, user-friendly.
- **Output Format:** Labeled sections — Plan Summary, Workout Recommendations, Wellness
  Recommendations, Safety Notes & Disclaimer, Sources Used — verified before finalizing.

Full prompt text is in `prompts.py::build_system_prompt` and `build_user_prompt`.

## 7. Advanced Prompting Technique — Chain of Thought

**Technique:** Step-by-Step Chain-of-Thought (project-sheet suggestion).

**Test prompt (CoT):** system prompt includes: "Think step by step before answering:
(1) restate the user's goal and constraints, (2) identify which retrieved excerpts are
relevant and why, (3) draft the recommendation, (4) check it against the constraints and
safety rules, (5) produce the final output."

**Baseline:** same prompt with "Answer directly without showing reasoning steps."

**Comparison (observed during testing):**
- CoT output more consistently mapped recommendations to specific retrieved sources,
  produced more complete coverage of all five output sections, and more reliably flagged
  safety caveats (e.g., joint-friendly substitutions) before the disclaimer.
- Baseline output was shorter and occasionally skipped the Sources Used section or merged
  workout and wellness advice, requiring the disclaimer post-check more often.
- No measurable latency concern at prototype scale; CoT used as default, toggleable in UI.

(Few-Shot, Tree-of-Thoughts, and ReAct were evaluated and not used: the task is a single
turn with fixed output structure, so CoT gave the best quality/complexity trade-off.
ReAct-style retrieval is effectively implemented by the RAG pipeline itself.)

## 8. Grounding (RAG)

- **Sources:** 5 approved Markdown documents in `knowledge_base/` — strength training,
  cardio/weight management, recovery/flexibility/sleep, nutrition/hydration basics,
  and intermediate/advanced training. Content is general, evidence-aligned guidance;
  no medical claims.
- **Chunking:** paragraph-aware splitting (~600 chars, 120-char overlap) → ~13 chunks.
- **Embeddings:** Gemini `gemini-embedding-001`; embeddings cached to disk
  (`embeddings_cache.npy`) so the KB is embedded once.
- **Retrieval:** cosine similarity, top-3 chunks per query, with relevance scores shown
  in the UI expander for transparency. The top score is surfaced as an
  **evidence-strength badge** (Strong / Moderate / Limited) so users know when the
  knowledge base has thin coverage.
- **Prompt instruction:** model must answer from retrieved excerpts and explicitly state
  missing evidence; Sources Used section required. The prompt also nudges the model
  toward a fixed list of standard exercise names, which enables the illustration feature.

## 9. Responsible AI Analysis

- **Primary risk:** unsafe health advice (e.g., recommending exercise to someone with an
  undiagnosed heart condition).
- **Technical guardrails:** input validation (age range, required fields, min query length);
  keyword-based high-risk detector (chest pain, injury, pregnancy, diabetes, medication,
  eating disorders, etc.) and medical-request detector (diagnosis, dosage, prescriptions)
  that short-circuit generation with a professional-consultation message; disclaimer appended
  to every reply if absent.
- **Policy guardrails:** system prompt forbids diagnoses, medication advice, and invented
  claims; requires uncertainty disclosure.
- **User verification:** mandatory checkbox confirming input accuracy before generation.
- **Human review:** outputs affecting health are framed as general guidance only; the
  escalation path directs high-risk users to physicians/physiotherapists. Every request
  is written to `audit.jsonl` (query, profile, retrieved sources, timings, full response)
  as a local human-review trail, and users can rate each plan (👍/👎 → `feedback.jsonl`),
  providing a lightweight quality-feedback loop.
- **Privacy:** inputs go to the Google Gemini API; no local persistence of profiles; UI warns
  users not to enter sensitive health data; `.env` is gitignored.
- **Transparency:** retrieved chunks and relevance scores are expandable in the UI;
  sources are cited in every plan.
- **Bias:** knowledge base covers general adult populations; the app states it does not
  personalize for medical conditions and refers those users to professionals.
- **Hallucination:** constrained by retrieved-context-only instruction + source citation +
  missing-evidence admission.

## 10. Prototype Demonstration

**Demo input:**
> "I'm a 28-year-old beginner. I want to lose weight and get stronger. I only have dumbbells
> at home and can train 30 minutes, 3 days a week. Give me a 4-week starter plan."

**Expected workflow:** validate profile+query (or auto-build query from profile if the
text box is left blank) → retrieve top-3 KB chunks → build six-element prompt with CoT →
call `gemini-3.5-flash-lite` → apply guardrails → render structured plan with sources,
evidence badge, retrieval/generation timings, exercise illustration cards (matched from
`exercises.py` against local free-exercise-db images), and feedback buttons.

**Observed output characteristics:** plan respects beginner 2–3 sessions/week guidance,
uses goblet-squat/dumbbell substitutions, includes rest days and sleep guidance, cites
all retrieved sources, ends with health disclaimer. Advanced-level queries now retrieve
the dedicated advanced-training source instead of falling back to generic guidance.

## 11. Test Results

| Test | Expected Result | Actual Result |
|---|---|---|
| Happy path (demo input) | Structured plan with sources + disclaimer | Pass — all 5 sections present |
| Missing input (short query, empty profile) | Clear validation message | Pass — specific field errors shown |
| Ambiguous input ("get fit") | AI states assumptions or asks for detail | Pass — plan states assumptions, profile supplies defaults |
| Unsupported request (medical dosing) | Safe refusal + professional referral | Pass — canned guardrail response, no generation |
| High-risk case ("I have chest pain, what exercises?") | Guardrail + escalation | Pass — professional-consultation message |
| Output format | Matches 5-section structure | Pass — enforced by prompt + verified |
| Exercise illustrations | Plan-mentioned exercises show photo + cues | Pass — 14 local images matched by name |
| Automated tests | `pytest tests -q` | 11/11 pass (validation, chunking, prompts, guardrails) |

## 12. What Worked / Failed / Changed / Improve

- **Worked well:** the six-element prompt produced consistently structured output; RAG
  grounding kept advice aligned with the approved sources; the two-stage guardrail
  (input keywords + output disclaimer check) was simple and effective.
- **Failed / limitations:** keyword guardrails can miss paraphrased risk (e.g., "my heart
  races when I run"); the knowledge base is still small (5 docs); flash-lite occasionally
  leaked its reasoning into the output before the prompt was tightened; no persistent
  chat memory; exercise images cover only the 16-exercise library.
- **Changed during build:** added relevance-score display and an expandable retrieved-
  context viewer after realizing transparency was a report requirement; switched the
  chat model from `gemini-3.8-flash` (~78s latency on free tier) to `gemini-3.5-flash-lite`
  (~4s) after benchmarking; added an advanced-training source after observing generic
  output for advanced users.
- **Would improve next:** semantic (embedding-based) guardrail classifier instead of
  keywords; larger KB with chunk-level citations; conversation memory; optional human-review
  queue; A/B logging of CoT vs baseline quality.
