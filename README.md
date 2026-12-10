# FitGenie — AI Personalized Fitness & Wellness Coach

A working prototype chatbot that generates customized workout and wellness
recommendations using a Large Language Model, grounded by a small approved
knowledge base via Retrieval-Augmented Generation (RAG).

## Features

- **Six-element prompt framework** (Role, Goal, Context, Constraints, Style, Output Format)
- **Chain-of-Thought prompting** — toggleable in the sidebar to compare against a baseline prompt
- **RAG grounding** — chunks an approved fitness/wellness knowledge base, embeds it
  with Gemini embeddings, retrieves the top-3 relevant excerpts per query, and
  instructs the model to cite sources and admit missing evidence
- **Responsible AI guardrails** — health disclaimer, required user confirmation,
  keyword-based detection of medical/high-risk requests with professional-consultation
  escalation, input validation, and graceful error states
- **Structured output** — labeled sections: Plan Summary, Workout Recommendations,
  Wellness Recommendations, Safety Notes & Disclaimer, Sources Used

## Setup

```powershell
pip install -r requirements.txt
copy .env.example .env   # then add your GEMINI_API_KEY
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Project structure

```
app.py                  Streamlit UI (profile form, confirmation, chat)
coach.py                Orchestration: validate -> guardrails -> RAG -> LLM -> respond
prompts.py              Six-element system prompt, CoT toggle, guardrail rules
rag.py                  Chunking, embedding, cosine-similarity retrieval
llm.py                  Gemini API wrapper (chat + embeddings)
knowledge_base/*.md     Approved reference documents (4 sources)
embeddings_cache.npy    Cached chunk embeddings (auto-generated, gitignored)
REPORT.md               Full project report
```

## Quality & audit

- `pytest tests -q` — 11 unit tests covering validation, chunking, prompt
  construction, and guardrail detection (no API calls needed)
- `feedback.jsonl` — user 👍/👎 ratings on generated plans
- `audit.jsonl` — every request logged with query, retrieved sources,
  timings, and response (local human-review trail; gitignored)

## Testing without an API key

```powershell
python -c "from prompts import build_system_prompt, build_user_prompt; from rag import chunk_text; from coach import validate; print(validate({'age':'28','fitness_level':'Beginner'}, 'test'), len(chunk_text(open('knowledge_base/strength_training.md').read())))"
```
