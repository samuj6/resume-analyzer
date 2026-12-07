import db

fake_result = {
    "score": 55.5,
    "verdict": "Moderate match",
    "skill_score": 50.0,
    "similarity_score": 60.0,
    "matched": ["python", "flask"],
    "missing": ["docker"],
}

print("Saved:", db.save_analysis(fake_result))