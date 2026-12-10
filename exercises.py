"""Exercise library: standard names the model is nudged to use, plus local
images (free-exercise-db, CC0) for exercises mentioned in a plan."""
from pathlib import Path

ASSETS_DIR = Path(__file__).parent / "assets" / "exercises"

EXERCISES = {
    "goblet squat": {"display": "Goblet Squat", "muscle": "Quads / Glutes", "image": "goblet_squat.jpg",
                     "cues": "Brace core, sit between hips, drive through heels."},
    "squat": {"display": "Squat", "muscle": "Quads / Glutes", "image": "squat.jpg",
              "cues": "Brace core, sit between hips, drive through heels."},
    "deadlift": {"display": "Deadlift", "muscle": "Hamstrings / Back", "image": "deadlift.jpg",
                 "cues": "Flat back, push floor away, lock out hips."},
    "bench press": {"display": "Bench Press", "muscle": "Chest / Triceps", "image": "bench_press.jpg",
                    "cues": "Retract shoulder blades, control the bar path."},
    "push-up": {"display": "Push-Up", "muscle": "Chest / Triceps", "image": "push-up.jpg",
                "cues": "Rigid plank line, elbows ~45°, full lockout."},
    "pull-up": {"display": "Pull-Up", "muscle": "Back / Biceps", "image": "pull-up.jpg",
                "cues": "Dead hang start, chest to bar, control descent."},
    "inverted row": {"display": "Inverted Row", "muscle": "Back / Biceps", "image": "inverted_row.jpg",
                     "cues": "Body in straight line, pull chest to bar."},
    "plank": {"display": "Plank", "muscle": "Core", "image": "plank.jpg",
              "cues": "Neutral spine, squeeze glutes, breathe steadily."},
    "lunge": {"display": "Lunge", "muscle": "Quads / Glutes", "image": "lunge.jpg",
              "cues": "Torso tall, front knee tracks over toes."},
    "bicep curl": {"display": "Bicep Curl", "muscle": "Biceps", "image": "bicep_curl.jpg",
                  "cues": "Elbows pinned, no swinging."},
    "overhead press": {"display": "Overhead Press", "muscle": "Shoulders", "image": "overhead_press.jpg",
                       "cues": "Ribs down, press straight up."},
    "burpee": {"display": "Burpee", "muscle": "Full body", "image": None,
               "cues": "Chest to floor optional; land softly."},
    "jumping jack": {"display": "Jumping Jack", "muscle": "Full body / Cardio", "image": None,
                     "cues": "Light on feet, steady rhythm."},
    "mountain climber": {"display": "Mountain Climber", "muscle": "Core / Cardio", "image": "mountain_climber.jpg",
                         "cues": "Hips level, drive knees under body."},
    "dumbbell row": {"display": "Dumbbell Row", "muscle": "Back / Biceps", "image": "dumbbell_row.jpg",
                     "cues": "Hinge at hips, pull elbow to hip."},
    "romanian deadlift": {"display": "Romanian Deadlift", "muscle": "Hamstrings", "image": "romanian_deadlift.jpg",
                          "cues": "Soft knees, hips travel back, flat back."},
}

# Names to suggest to the model in the prompt
STANDARD_NAMES = sorted(EXERCISES.keys())


def find_exercises(text: str) -> list[str]:
    """Return library keys mentioned in the plan text (longest match first)."""
    lower = text.lower()
    found = []
    for key in sorted(EXERCISES, key=len, reverse=True):
        if key in lower and key not in found:
            found.append(key)
    return found


def exercise_image_path(key: str) -> Path | None:
    """Local image path for a library key, or None if no image exists."""
    fname = EXERCISES[key].get("image")
    if not fname:
        return None
    path = ASSETS_DIR / fname
    return path if path.exists() else None
