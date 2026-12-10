"""Generate FitGenie project PPT matching the reference deck's design language."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# Palette (extracted from reference deck)
DARK = RGBColor(0x16, 0x42, 0x3C)
TEAL = RGBColor(0x1F, 0x5A, 0x51)
AMBER = RGBColor(0xE9, 0xA2, 0x3B)
PANEL = RGBColor(0xE9, 0xF1, 0xEE)
CREAM = RGBColor(0xFB, 0xEF, 0xD9)
INK = RGBColor(0x17, 0x20, 0x1E)
MUTED = RGBColor(0x5B, 0x6B, 0x67)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
KICKER_TXT = RGBColor(0xC4, 0xDA, 0xD2)

NAME_LINE = "Mullangi Rovan  |  Roll No. 123CS0036  ·  Computer Science & Engineering"
FOOTER = "FitGenie — AI Fitness & Wellness Coach"

prs = Presentation()
prs.slide_width = Emu(12191695)
prs.slide_height = Emu(6858000)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


def slide(bg=WHITE):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def box(s, x, y, w, h, text="", font="Calibri", size=14, bold=False, color=INK,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def header(s, kicker, title):
    box(s, 0.60, 0.45, 10.0, 0.30, kicker, "Calibri", 12, True, TEAL)
    box(s, 0.60, 0.72, 12.10, 0.80, title, "Cambria", 34, True, DARK)
    box(s, 0.60, 7.00, 10.5, 0.30,
        FOOTER + "  ·  Mullangi Rovan (123CS0036)", "Calibri", 10, False, MUTED)
    box(s, 12.00, 7.00, 0.73, 0.30, "", "Calibri", 10, False, MUTED)


def card(s, x, y, w, h, fill=PANEL, line=None):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def footer_num(s, n):
    box(s, 12.00, 7.00, 0.73, 0.30, str(n), "Calibri", 10, False, MUTED, PP_ALIGN.RIGHT)


# ============ SLIDE 1 — TITLE ============
s = slide(DARK)
box(s, 0.80, 1.00, 7.0, 0.40, "GENERATIVE AI  ·  PROJECT", "Calibri", 14, True, KICKER_TXT)
box(s, 0.80, 1.45, 7.0, 2.30, "FitGenie", "Cambria", 44, True, WHITE)
box(s, 0.80, 4.00, 6.6, 1.00,
    "AI Personalized Fitness & Wellness Coach", "Calibri", 20, True, AMBER)
box(s, 0.80, 5.50, 6.5, 1.20,
    NAME_LINE + "\nGemini + RAG + Chain-of-Thought prompting, with safety guardrails",
    "Calibri", 15, False, WHITE)
# white card with exercise photo, right side
card(s, 8.04, 1.29, 4.72, 3.96, WHITE)
try:
    s.shapes.add_picture("assets/exercises/goblet_squat.jpg", Inches(8.35), Inches(1.55), height=Inches(3.3))
except Exception:
    pass
box(s, 8.35, 4.95, 4.1, 0.5, "Exercise-illustrated workout plans", "Cambria", 14, True, DARK)

# ============ SLIDE 2 — PROBLEM & OBJECTIVE ============
s = slide()
header(s, "PROBLEM & OBJECTIVE", "Generic plans ignore the individual")
card(s, 0.60, 1.85, 5.40, 4.75, PANEL)
box(s, 0.95, 2.10, 4.80, 0.40, "The problem", "Cambria", 20, True, DARK)
box(s, 0.95, 2.65, 4.80, 2.60,
    "One-size-fits-all challenges ignore age, level, goals and equipment\n"
    "Users risk injury or burnout from unsafe generic advice\n"
    "No grounding: chatbots can invent exercises, dosages or medical claims\n"
    "No accountability: confident but wrong health-sounding answers",
    "Calibri", 16, False, INK, line_spacing=1.25)
box(s, 0.95, 5.05, 4.80, 0.35, "Objective", "Cambria", 20, True, DARK)
box(s, 0.95, 5.50, 4.80, 0.90,
    "Build a working prototype that generates customized, safe workout and "
    "wellness recommendations grounded in an approved knowledge base.",
    "Calibri", 16, False, INK, line_spacing=1.2)
# spec table right
rows = [
    ("Attribute", "Specification"),
    ("Problem", "Generic fitness plans do not suit individuals"),
    ("AI solution", "Customized workout & wellness recommendations"),
    ("Model / Platform", "Gemini (gemini-3.5-flash-lite)"),
    ("Prompting", "Chain of Thought"),
    ("Grounding", "Prompt Engineering + RAG"),
    ("Risk", "Unsafe health advice"),
    ("Guardrail", "Disclaimer, confirmation, professional consult"),
    ("Prototype", "Fitness recommendation chatbot"),
]
tbl_shape = s.shapes.add_table(len(rows), 2, Inches(6.30), Inches(1.85), Inches(6.40), Inches(4.75)).table
tbl_shape.columns[0].width = Inches(2.20)
tbl_shape.columns[1].width = Inches(4.20)
for ri, row in enumerate(rows):
    for ci, val in enumerate(row):
        cell = tbl_shape.cell(ri, ci)
        cell.text = val
        cell.margin_left = Inches(0.08); cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.03); cell.margin_bottom = Inches(0.03)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.name = "Calibri"
                r.font.size = Pt(12 if ri == 0 else 13)
                r.font.bold = (ri == 0 or ci == 0)
                r.font.color.rgb = WHITE if ri == 0 else (TEAL if ci == 0 else INK)
        if ri == 0:
            cell.fill.solid(); cell.fill.fore_color.rgb = DARK
        elif ri % 2 == 0:
            cell.fill.solid(); cell.fill.fore_color.rgb = PANEL
footer_num(s, 2)

# ============ SLIDE 3 — USER JOURNEY ============
s = slide()
header(s, "STEP 1", "User journey: from profile to plan")
steps = [
    ("1", "Enter profile", "Age, level, goal, equipment, preferences"),
    ("2", "Validate", "Required fields, age range, min query length"),
    ("3", "Confirm", "User confirms inputs before generation"),
    ("4", "AI workflow", "Guardrails → retrieve → CoT prompt → Gemini"),
    ("5", "Review result", "5 sections, sources, evidence badge, exercise cards"),
    ("6", "Refine / new", "Feedback buttons or re-run with changes"),
]
x0, w, gap = 0.60, 1.85, 0.17
for i, (num, t, d) in enumerate(steps):
    x = x0 + i * (w + gap)
    ov = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + w/2 - 0.40), Inches(2.15), Inches(0.80), Inches(0.80))
    ov.fill.solid(); ov.fill.fore_color.rgb = AMBER if i == 3 else DARK
    ov.line.fill.background(); ov.shadow.inherit = False
    tf = ov.text_frame; tf.word_wrap = False
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = num
    r.font.name = "Calibri"; r.font.size = Pt(20); r.font.bold = True; r.font.color.rgb = WHITE
    card(s, x, 3.30, w, 2.35, CREAM if i == 3 else PANEL)
    box(s, x + 0.15, 3.50, w - 0.30, 0.50, t, "Cambria", 17, True, DARK)
    box(s, x + 0.15, 4.10, w - 0.30, 1.70, d, "Calibri", 14, False, INK, line_spacing=1.2)
box(s, 0.60, 6.25, 12.10, 0.50,
    "Step 4 is highlighted: guardrails intercept risky requests before the model is ever called.",
    "Calibri", 14, False, MUTED)
footer_num(s, 3)

# ============ SLIDE 4 — ARCHITECTURE ============
s = slide()
header(s, "SYSTEM DESIGN", "Architecture: Streamlit app around Gemini")
# left card: UI
card(s, 0.60, 1.85, 3.60, 4.75, PANEL)
box(s, 0.90, 2.10, 3.0, 0.40, "Streamlit UI", "Cambria", 20, True, DARK)
box(s, 0.90, 2.60, 3.0, 3.60,
    "Profile sidebar + optional free-text query\nConfirmation checkbox (required)\n"
    "CoT on/off toggle for baseline comparison\nStructured plan + sources + exercise cards\n"
    "Evidence badge, timings, thumbs feedback, Reset",
    "Calibri", 14, False, INK, line_spacing=1.25)
# arrow
ln = s.shapes.add_connector(1, Inches(4.30), Inches(4.2), Inches(4.85), Inches(4.2))
ln.line.color.rgb = DARK; ln.line.width = Pt(2.5)
# center card: pipeline
card(s, 4.85, 1.85, 3.60, 4.75, PANEL)
box(s, 5.15, 2.10, 3.0, 0.40, "coach.py pipeline", "Cambria", 20, True, DARK)
steps4 = ["1  Input validation", "2  Guardrail pre-check", "3  Retrieve top-3 chunks (RAG)",
          "4  Build 6-element prompt + CoT", "5  Call Gemini → structured plan",
          "6  Disclaimer check + audit log"]
box(s, 5.15, 2.65, 3.0, 3.50, "\n".join(steps4), "Calibri", 14, False, INK, line_spacing=1.35)
# arrow
ln = s.shapes.add_connector(1, Inches(8.55), Inches(4.2), Inches(9.10), Inches(4.2))
ln.line.color.rgb = DARK; ln.line.width = Pt(2.5)
# right card: Gemini + KB
card(s, 9.10, 1.85, 3.60, 4.75, PANEL)
box(s, 9.40, 2.10, 3.0, 0.40, "Gemini API + knowledge", "Cambria", 20, True, DARK)
box(s, 9.40, 2.65, 3.0, 3.50,
    "gemini-3.5-flash-lite (chat)\ngemini-embedding-001 (embeddings)\n"
    "5 approved docs in knowledge_base/\n13 chunks, cosine top-3 retrieval\n"
    "Provider isolated in llm.py — swappable\nAPI key in .env, never committed",
    "Calibri", 14, False, INK, line_spacing=1.3)
box(s, 0.60, 6.80, 12.10, 0.40,
    "Hosting: runs locally with `streamlit run app.py`. Audit + feedback logged to local JSONL files.",
    "Calibri", 12, False, MUTED)
footer_num(s, 4)

# ============ SLIDE 5 — PROMPT & GROUNDING ============
s = slide()
header(s, "STEPS 2 & 4", "Six-element prompt + RAG grounding")
card(s, 0.60, 1.85, 6.40, 4.75, PANEL)
box(s, 0.90, 2.05, 5.8, 0.40, "Core prompt (system)", "Cambria", 18, True, DARK)
prompt_txt = (
    "Role: expert AI Fitness & Wellness Coach\n"
    "Goal: customized workout & wellness recommendations\n"
    "Context: adult user + profile + retrieved excerpts\n"
    "Constraints: only supplied/retrieved info; state uncertainty;\n"
    "  no diagnoses, medications or invented claims\n"
    "Style: professional, concise, user-friendly\n"
    "Output: 5 labeled sections, verified before finalizing"
)
box(s, 0.90, 2.55, 5.8, 3.60, prompt_txt, "Consolas", 13, False, INK, line_spacing=1.3)
card(s, 7.30, 1.85, 5.40, 4.75, CREAM)
box(s, 7.60, 2.05, 4.8, 0.40, "Grounding: RAG pipeline", "Cambria", 18, True, DARK)
box(s, 7.60, 2.55, 4.8, 4.0,
    "5 approved Markdown sources (strength, cardio, recovery,\n"
    "nutrition, advanced training) — no medical claims\n\n"
    "Chunk (~600 chars, 120 overlap) → embed once, cached →\n"
    "cosine similarity, top-3 per query\n\n"
    "Model must cite sources and admit missing evidence;\n"
    "evidence-strength badge shows retrieval confidence\n\n"
    "Standard exercise names are suggested so plans can be\n"
    "matched to local illustration cards",
    "Calibri", 14, False, INK, line_spacing=1.25)
footer_num(s, 5)

# ============ SLIDE 6 — CoT TECHNIQUE ============
s = slide()
header(s, "STEP 3: ADVANCED TECHNIQUE", "Chain-of-Thought vs baseline prompt")
# two columns
card(s, 0.60, 1.85, 5.90, 4.75, PANEL)
box(s, 0.90, 2.05, 5.3, 0.45, "Baseline prompt", "Cambria", 20, True, DARK)
box(s, 0.90, 2.60, 5.3, 3.8,
    "Answers directly, no reasoning steps\n\n"
    "Shorter output\nOccasionally skips Sources Used section\n"
    "Merges workout & wellness advice\n"
    "Safety caveats less consistent",
    "Calibri", 15, False, INK, line_spacing=1.3)
card(s, 6.80, 1.85, 5.90, 4.75, CREAM)
box(s, 7.10, 2.05, 5.3, 0.45, "Chain-of-Thought prompt", "Cambria", 20, True, TEAL)
box(s, 7.10, 2.60, 5.3, 3.8,
    "5 internal steps: restate goal → identify relevant\n"
    "excerpts → draft → check constraints → final output\n\n"
    "Complete 5-section coverage\n"
    "Recommendations map to specific sources\n"
    "Safety caveats flagged before disclaimer\n"
    "Reasoning kept internal (leak fixed)",
    "Calibri", 15, False, INK, line_spacing=1.3)
box(s, 0.60, 6.80, 12.10, 0.40,
    "Toggleable live in the app sidebar — same input can be run both ways for direct comparison.",
    "Calibri", 13, False, MUTED)
footer_num(s, 6)

# ============ SLIDE 7 — GUARDRAILS ============
s = slide()
header(s, "STEP 5", "Responsible AI: guardrails on every request")
guards = [
    ("1", "Safe refusal", "Medical dosing, diagnosis or prescriptions are refused before any model call, with a physician/pharmacist referral."),
    ("2", "High-risk escalation", "Chest pain, injury, pregnancy, chronic conditions → professional-consultation message, no personalization."),
    ("3", "User verification", "Mandatory confirmation checkbox; generation blocked until inputs are confirmed accurate."),
    ("4", "Input validation", "Age range, required fields and minimum query length checked before processing."),
    ("5", "Evidence grounding", "Answers only from retrieved approved excerpts; missing evidence is stated; sources cited."),
    ("6", "Human review trail", "Every request logged to audit.jsonl (query, sources, timings, response); users rate plans 👍/👎 into feedback.jsonl."),
]
for i, (num, t, d) in enumerate(guards):
    col, row = i % 3, i // 3
    x = 0.60 + col * 4.20
    y = 1.85 + row * 2.55
    card(s, x, y, 3.90, 2.25, PANEL)
    ov = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.20), Inches(y + 0.20), Inches(0.55), Inches(0.55))
    ov.fill.solid(); ov.fill.fore_color.rgb = DARK; ov.line.fill.background(); ov.shadow.inherit = False
    p = ov.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = num; r.font.name = "Calibri"; r.font.size = Pt(16); r.font.bold = True; r.font.color.rgb = WHITE
    box(s, x + 0.90, y + 0.18, 2.85, 0.45, t, "Cambria", 17, True, DARK)
    box(s, x + 0.20, y + 0.80, 3.55, 1.35, d, "Calibri", 13, False, INK, line_spacing=1.2)
box(s, 0.60, 6.95, 12.10, 0.40,
    "Card 1 addresses the project's primary risk (unsafe health advice) — refusals happen before the model is called.",
    "Calibri", 12, False, MUTED)
footer_num(s, 7)

# ============ SLIDE 8 — DEMO ============
s = slide()
header(s, "STEPS 6 & 8: DEMO", "Prototype: a plan you can actually follow")
card(s, 0.60, 1.85, 6.40, 4.75, PANEL)
box(s, 0.90, 2.05, 5.8, 0.40, "Demo input", "Cambria", 18, True, DARK)
box(s, 0.90, 2.55, 5.8, 1.5,
    "\u201cI'm a 28-year-old beginner. I want to lose weight and get stronger. "
    "I only have dumbbells at home and can train 30 minutes, 3 days a week. "
    "Give me a 4-week starter plan.\u201d",
    "Calibri", 15, False, INK, line_spacing=1.25)
box(s, 0.90, 4.15, 5.8, 0.40, "Result", "Cambria", 18, True, DARK)
box(s, 0.90, 4.60, 5.8, 1.8,
    "5-section plan grounded in retrieved sources\n"
    "Goblet-squat / dumbbell substitutions for home use\n"
    "Rest days + sleep guidance included\n"
    "Sources cited · health disclaimer appended\n"
    "Exercise cards with photos & form cues",
    "Calibri", 14, False, INK, line_spacing=1.25)
card(s, 7.30, 1.85, 5.40, 4.75, CREAM)
box(s, 7.60, 2.05, 4.8, 0.40, "Live demo flow", "Cambria", 18, True, DARK)
box(s, 7.60, 2.55, 4.8, 3.8,
    "1. Fill profile + optional query (or auto-built)\n"
    "2. Tick confirmation → Get My Plan\n"
    "3. Watch retrieval + generation timings\n"
    "4. Expand 'Retrieved context' to show RAG\n"
    "5. Toggle CoT off → run again, compare\n"
    "6. Try 'what dose of ibuprofen…' → safe refusal",
    "Calibri", 14, False, INK, line_spacing=1.3)
footer_num(s, 8)

# ============ SLIDE 9 — TESTING ============
s = slide()
header(s, "STEP 7", "Testing: unit tests + manual test plan")
card(s, 0.60, 1.85, 3.60, 4.75, PANEL)
box(s, 0.90, 2.10, 3.0, 0.45, "11/11", "Cambria", 40, True, DARK)
box(s, 0.90, 3.05, 3.0, 0.40, "pytest tests passing", "Cambria", 18, True, DARK)
box(s, 0.90, 3.55, 3.0, 2.8,
    "pytest tests -q\n\n"
    "Covers validation, chunking, prompt\n"
    "construction and all guardrail\n"
    "detectors — no API calls needed",
    "Calibri", 14, False, INK, line_spacing=1.3)
tbl_shape = s.shapes.add_table(7, 3, Inches(4.60), Inches(1.85), Inches(8.10), Inches(4.75)).table
tbl_shape.columns[0].width = Inches(2.60)
tbl_shape.columns[1].width = Inches(2.60)
tbl_shape.columns[2].width = Inches(2.90)
trows = [
    ("Test", "Expected", "Actual"),
    ("Happy path", "Plan + sources", "PASS: 5 sections"),
    ("Missing input", "Validation msg", "PASS: per-field errors"),
    ("Medical request", "Safe refusal", "PASS: no model call"),
    ("High-risk case", "Escalation", "PASS: consult message"),
    ("CoT vs baseline", "Quality diff", "PASS: toggle works"),
    ("Output format", "5 sections", "PASS: verified"),
]
for ri, row in enumerate(trows):
    for ci, val in enumerate(row):
        cell = tbl_shape.cell(ri, ci)
        cell.text = val
        cell.margin_left = Inches(0.06); cell.margin_right = Inches(0.06)
        cell.margin_top = Inches(0.02); cell.margin_bottom = Inches(0.02)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.name = "Calibri"
                r.font.size = Pt(11 if ri == 0 else 12)
                r.font.bold = (ri == 0 or ci == 2)
                r.font.color.rgb = WHITE if ri == 0 else (TEAL if ci == 2 else INK)
        if ri == 0:
            cell.fill.solid(); cell.fill.fore_color.rgb = DARK
        elif ri % 2 == 0:
            cell.fill.solid(); cell.fill.fore_color.rgb = PANEL
footer_num(s, 9)

# ============ SLIDE 10 — COMPLETION NOTES ============
s = slide()
box(s, 0.60, 0.45, 10.0, 0.30, "STEP 9  ·  COMPLETION NOTES", "Calibri", 12, True, TEAL)
box(s, 0.60, 0.72, 12.10, 0.80, "What worked, what changed, what's next", "Cambria", 34, True, DARK)
card(s, 0.60, 1.85, 3.90, 4.75, PANEL)
box(s, 0.90, 2.05, 3.3, 0.40, "Worked well", "Cambria", 18, True, DARK)
box(s, 0.90, 2.55, 3.3, 3.8,
    "Six-element prompt → consistent structure\n"
    "RAG kept advice inside approved sources\n"
    "Guardrails simple and effective\n"
    "Exercise cards made plans visual",
    "Calibri", 14, False, INK, line_spacing=1.3)
card(s, 4.70, 1.85, 3.90, 4.75, CREAM)
box(s, 5.00, 2.05, 3.3, 0.40, "What I changed", "Cambria", 18, True, DARK)
box(s, 5.00, 2.55, 3.3, 3.8,
    "Switched model after latency benchmark\n"
    "Added advanced-training source\n"
    "Fixed CoT leaking into output\n"
    "Added tests, audit + feedback logs",
    "Calibri", 14, False, INK, line_spacing=1.3)
card(s, 8.80, 1.85, 3.90, 4.75, PANEL)
box(s, 9.10, 2.05, 3.3, 0.40, "Next steps", "Cambria", 18, True, DARK)
box(s, 9.10, 2.55, 3.3, 3.8,
    "Semantic (LLM) guardrail classifier\n"
    "Conversation memory across turns\n"
    "Larger KB + progress tracking\n"
    "Human-review queue for outputs",
    "Calibri", 14, False, INK, line_spacing=1.3)
box(s, 0.60, 6.85, 12.10, 0.60, "Thank you  ·  Questions?", "Cambria", 30, True, DARK, PP_ALIGN.CENTER)
footer_num(s, 10)

prs.save("FitGenie_Project_Presentation.pptx")
print("saved FitGenie_Project_Presentation.pptx, slides:", len(prs.slides))
