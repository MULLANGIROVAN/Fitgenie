"""Generate the presentation speaker-script PDF (one section per slide)."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

DARK = HexColor("#16423C")
TEAL = HexColor("#1F5A51")
AMBER = HexColor("#E9A23B")
PANEL = HexColor("#E9F1EE")
INK = HexColor("#17201E")
MUTED = HexColor("#5B6B67")

styles = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=22, textColor=DARK, spaceAfter=6),
    "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=11, textColor=MUTED, spaceAfter=14),
    "slidehead": ParagraphStyle("slidehead", fontName="Helvetica-Bold", fontSize=14, textColor=TEAL, spaceBefore=10, spaceAfter=4),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, textColor=INK, leading=15, spaceAfter=4),
    "say": ParagraphStyle("say", fontName="Helvetica-Oblique", fontSize=10.5, textColor=HexColor("#333333"), leading=15, leftIndent=14, spaceAfter=8),
    "tip": ParagraphStyle("tip", fontName="Helvetica", fontSize=9.5, textColor=MUTED, leading=13, leftIndent=14, spaceAfter=8),
}

SLIDES = [
    ("Slide 1 — Title", "FitGenie",
     "Say: \u201cHi everyone, I'm Mullangi Rovan. Today I'm presenting FitGenie — an AI-powered "
     "personalized fitness and wellness coach. It generates custom workout plans using Gemini, "
     "grounded in an approved knowledge base through RAG, with chain-of-thought prompting and "
     "safety guardrails for health advice.\u201d",
     "Keep it to ~20 seconds. Smile, then advance."),
    ("Slide 2 — Problem & Objective",
     "Generic plans ignore the individual",
     "Say: \u201cGeneric fitness plans don't account for age, fitness level, goals, or equipment. "
     "Worse, LLMs can hallucinate exercises or even give unsafe medical-sounding advice. My "
     "objective was to build a working prototype that generates customized, safe recommendations "
     "grounded in approved sources.\u201d",
     "Point at the spec table on the right — it maps directly to the project sheet."),
    ("Slide 3 — User Journey",
     "User journey: from profile to plan",
     "Say: \u201cThe journey is six steps: enter profile, validate inputs, user confirmation, "
     "the AI workflow, review the result, then refine or start over. Step 4 is highlighted "
     "because that's where guardrails run before the model is ever called.\u201d",
     "Walk left to right with your hand across the six cards."),
    ("Slide 4 — Architecture",
     "Architecture: Streamlit app around Gemini",
     "Say: \u201cThe app is a Streamlit UI calling a coach pipeline: validation, guardrail "
     "pre-check, RAG retrieval of the top-3 knowledge chunks, a six-element prompt with "
     "chain-of-thought, then Gemini for generation. The provider is isolated in one file, "
     "so the model can be swapped without touching anything else.\u201d",
     "Mention the API key lives in .env and is never committed."),
    ("Slide 5 — Prompt & Grounding",
     "Six-element prompt + RAG grounding",
     "Say: \u201cThe system prompt follows the six-element framework: role, goal, context, "
     "constraints, style, and output format. For grounding, five approved documents are "
     "chunked, embedded once and cached, and the top-3 most relevant chunks are retrieved "
     "per query. The model must cite sources and admit when evidence is missing — and it "
     "shows an evidence-strength badge so users see how confident the grounding is.\u201d",
     "If asked about RAG: 'It's retrieval-augmented generation — the model answers only "
     "from retrieved excerpts, which prevents hallucinated fitness claims.'"),
    ("Slide 6 — Chain-of-Thought",
     "Chain-of-Thought vs baseline prompt",
     "Say: \u201cFor the advanced technique I implemented step-by-step chain-of-thought and "
     "compared it against a baseline prompt on the same input. CoT produced complete "
     "five-section coverage, mapped recommendations to specific sources, and flagged safety "
     "caveats more reliably. Both modes are toggleable live in the app.\u201d",
     "Demo tip: toggle CoT off in the sidebar and re-run the same input to show the difference."),
    ("Slide 7 — Responsible AI",
     "Guardrails on every request",
     "Say: \u201cThe primary risk is unsafe health advice, so guardrails run at multiple levels: "
     "medical requests are refused before the model is called, high-risk inputs like chest pain "
     "or injuries get a professional-consultation message, users must confirm their inputs, "
     "and every request is written to an audit log while users can rate each plan — a lightweight "
     "human-review loop.\u201d",
     "Card 1 is the required guardrail from the project sheet — say that explicitly."),
    ("Slide 8 — Demo",
     "Prototype: a plan you can actually follow",
     "Say: \u201cHere's the live demo. I enter a beginner profile with dumbbells only, leave "
     "the query blank and the app builds it from my profile — or I can type specifics. After "
     "confirmation, it retrieves context, generates a five-section plan with cited sources, "
     "exercise photos and form cues, and a health disclaimer.\u201d",
     "Then demo the guardrail: type 'what dose of ibuprofen should I take' → safe refusal."),
    ("Slide 9 — Testing",
     "Testing: unit tests + manual test plan",
     "Say: \u201cI wrote eleven automated tests covering validation, chunking, prompt "
     "construction and every guardrail detector — all passing with no API calls needed. "
     "The manual test plan covers the happy path, missing input, medical requests, high-risk "
     "cases and output format — all pass.\u201d",
     "Mention pytest command if asked how to reproduce."),
    ("Slide 10 — Completion Notes",
     "What worked, what changed, what's next",
     "Say: \u201cWhat worked: the six-element prompt gave consistent structure and RAG kept "
     "advice inside approved sources. What I changed along the way: benchmarked models for "
     "latency, added an advanced-training source, fixed reasoning leaking into output, and "
     "added tests plus audit and feedback logs. Next: a semantic guardrail classifier, "
     "conversation memory, and a larger knowledge base. Thank you — questions?\u201d",
     "End confidently, pause for questions."),
]

doc = SimpleDocTemplate(
    "FitGenie_Presentation_Script.pdf", pagesize=A4,
    leftMargin=0.75 * inch, rightMargin=0.75 * inch,
    topMargin=0.7 * inch, bottomMargin=0.7 * inch,
    title="FitGenie Presentation Script", author="Mullangi Rovan",
)
story = [
    Paragraph("FitGenie — Presentation Script", styles["title"]),
    Paragraph("AI Personalized Fitness &amp; Wellness Coach · Mullangi Rovan (123CS0036) · ~5 minute talk",
              styles["subtitle"]),
]
for head, sub, say, tip in SLIDES:
    story.append(Paragraph(head, styles["slidehead"]))
    story.append(Paragraph(sub, ParagraphStyle("sub", parent=styles["body"], textColor=TEAL, fontName="Helvetica-Bold")))
    story.append(Paragraph("Say: " + say.split("Say: ", 1)[1], styles["say"]))
    story.append(Paragraph("Tip: " + tip, styles["tip"]))
    story.append(Spacer(1, 6))

doc.build(story)
print("saved FitGenie_Presentation_Script.pdf")
