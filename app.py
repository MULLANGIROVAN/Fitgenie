"""FitGenie — AI Personalized Fitness & Wellness Coach (prototype)."""
import os
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, str(Path(__file__).parent))

from exercises import EXERCISES, exercise_image_path, find_exercises

st.set_page_config(page_title="FitGenie Coach", page_icon="🏋️", layout="centered")

DEMO_QUERY = (
    "I'm a 28-year-old beginner. I want to lose weight and get stronger. "
    "I only have dumbbells at home and can train 30 minutes, 3 days a week. "
    "Give me a 4-week starter plan."
)


def reset_form():
    st.session_state.query = ""
    st.session_state.confirmed = False


def fill_demo():
    st.session_state.query = DEMO_QUERY


def record_feedback(query_text, profile_dict, rating):
    """Append a feedback record to feedback.jsonl (local audit trail)."""
    import json
    import time as _time
    from pathlib import Path as _Path
    record = {
        "ts": _time.strftime("%Y-%m-%d %H:%M:%S"),
        "rating": rating,
        "query": query_text,
        "profile": profile_dict,
    }
    with open(_Path(__file__).parent / "feedback.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

st.title("🏋️ FitGenie — AI Fitness & Wellness Coach")
st.caption("Personalized workout and wellness recommendations — powered by Gemini, grounded by RAG, with safety guardrails.")

# Sidebar: user profile inputs
st.sidebar.header("Your Profile")
age = st.sidebar.number_input("Age", min_value=13, max_value=100, value=28)
fitness_level = st.sidebar.selectbox(
    "Fitness Level", ["Beginner", "Intermediate", "Advanced"], index=0
)
goal = st.sidebar.selectbox(
    "Primary Goal",
    ["Lose weight", "Build muscle", "Improve endurance", "General wellness", "Flexibility & recovery"],
)
constraints = st.sidebar.text_area(
    "Equipment / constraints (optional)",
    placeholder="e.g. home workouts only, no gym membership, bad knees",
)
equipment = st.sidebar.text_area(
    "Other preferences (optional)", placeholder="e.g. 30 min/day, prefer mornings"
)

profile = {
    "age": str(age),
    "fitness_level": fitness_level,
    "primary_goal": goal,
    "equipment_constraints": constraints or "none specified",
    "preferences": equipment or "none specified",
}

st.sidebar.header("Prompting Mode")
use_cot = st.sidebar.toggle(
    "Chain-of-Thought prompting",
    value=True,
    help="Step-by-step reasoning before the final recommendation. Turn off to compare with the baseline prompt.",
)

st.sidebar.header("Safety & Privacy")
st.sidebar.info(
    "Your inputs are sent to the Google Gemini API to generate recommendations. "
    "Do not enter sensitive health data. This tool does not store your profile."
)

# Main input — optional; auto-built from profile if left blank
query = st.text_area(
    "What do you want to achieve or work on? (optional)",
    placeholder="e.g. I want to start exercising 3 days a week but I'm a complete beginner and only have dumbbells at home — or leave blank to use your profile",
    height=110,
    key="query",
)

# Required user confirmation (Responsible AI control)
confirmed = st.checkbox(
    "I confirm the information above is accurate and I understand this is general wellness "
    "guidance, not medical advice.",
    value=False,
    key="confirmed",
)

col_plan, col_reset = st.columns([4, 1])

if col_reset.button("Reset", help="Clear the query and confirmation", on_click=reset_form):
    pass

if col_plan.button("Get My Plan", type="primary", use_container_width=True):
    if not confirmed:
        st.warning("⚠️ Please confirm the accuracy of your inputs above before generating a plan.")
        st.stop()
    if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
        st.error("GEMINI_API_KEY is not set. Copy .env.example to .env and add your key.")
        st.stop()

    import time
    with st.spinner("Retrieving knowledge base context and generating your plan..."):
        if "coach" not in st.session_state:
            try:
                from coach import Coach
                st.session_state.coach = Coach()
            except Exception as e:
                st.error(f"Could not initialize the coach: {e}")
                st.stop()

        # Build effective query: use typed text, else synthesize from profile
        effective_query = query.strip()
        if len(effective_query) < 10:
            effective_query = (
                f"I am a {fitness_level.lower()} aged {age} whose primary goal is "
                f"{goal.lower()}. Equipment/constraints: {constraints or 'none specified'}. "
                f"Preferences: {equipment or 'none specified'}. "
                f"Please create a personalized workout and wellness plan for me."
            )

        t0 = time.time()
        result = st.session_state.coach.chat(profile, effective_query, use_cot=use_cot)
        elapsed = time.time() - t0

    if result["status"] == "invalid":
        for err in result["errors"]:
            st.error(f"Validation: {err}")
    elif result["status"] == "guardrail":
        st.warning("🛡️ Safety guardrail triggered — professional consultation recommended.")
        st.markdown(result["reply"])
    elif result["status"] == "error":
        st.error("\n".join(result["errors"]))
    else:
        # Evidence-strength badge from retrieval confidence
        score = result.get("top_score", 0.0)
        if score >= 0.5:
            badge = ("Strong evidence", "🟢")
        elif score >= 0.3:
            badge = ("Moderate evidence", "🟡")
        else:
            badge = ("Limited evidence — general guidance only", "🟠")
        st.markdown(f"**Evidence strength:** {badge[1]} {badge[0]}")

        # Show retrieved sources (RAG transparency)
        if result["retrieved"]:
            with st.expander("Retrieved knowledge-base context (RAG)"):
                for r in result["retrieved"]:
                    st.markdown(f"**{r['source']}** · relevance {r['score']:.2f}")
                    st.caption(r["text"][:300] + "…")
        st.markdown(result["reply"])

        # Exercise illustration cards for exercises named in the plan
        mentioned = find_exercises(result["reply"])
        if mentioned:
            st.markdown("#### 🏋️ Exercises in your plan")
            cols = st.columns(min(3, len(mentioned)))
            for i, key in enumerate(mentioned):
                info = EXERCISES[key]
                with cols[i % len(cols)]:
                    img = exercise_image_path(key)
                    if img:
                        st.image(str(img), width=180)
                    st.markdown(f"**{info['display']}** · {info['muscle']}")
                    st.caption(info["cues"])

        if result["sources"]:
            st.caption("Sources used: " + ", ".join(result["sources"]))
        tm = result.get("timings", {})
        st.caption(
            f"Generated in {elapsed:.1f}s "
            f"(retrieval {tm.get('retrieve_s', 0):.1f}s · generation {tm.get('generate_s', 0):.1f}s) "
            f"· model: {st.session_state.coach.model}"
        )

        # Feedback capture (Responsible AI quality loop)
        fb_col1, fb_col2 = st.columns([1, 1])
        if fb_col1.button("👍 Helpful", key="fb_up"):
            record_feedback(effective_query, profile, "up")
            st.toast("Thanks for the feedback!")
        if fb_col2.button("👎 Not helpful", key="fb_down"):
            record_feedback(effective_query, profile, "down")
            st.toast("Thanks — noted for improvement.")

# Demo input helper
with st.expander("Try a demo input"):
    st.code(DEMO_QUERY, language=None)
    st.button("Fill demo input", on_click=fill_demo)
