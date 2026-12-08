import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from skills import SKILLS, SKILL_CATEGORY

SECTIONS = {
    "Education": ["education", "academic", "qualification"],
    "Skills": ["skills", "technical skills", "key skills"],
    "Projects": ["projects", "project work"],
    "Experience": ["experience", "internship", "work history", "employment"],
    "Certifications": ["certification", "certifications", "courses"],
}

ACTION_VERBS = [
    "developed", "built", "designed", "implemented", "created", "led", "managed",
    "analyzed", "improved", "optimized", "deployed", "automated", "collaborated",
    "achieved", "reduced", "increased", "trained", "tested", "integrated",
    "engineered", "launched", "organized", "researched", "presented", "maintained",
    "delivered", "streamlined", "coordinated", "established", "produced",
    "mentored", "designed", "debugged", "evaluated",
]

BULLET_PATTERN = re.compile(r"^\s*[•●▪■◦\-\*–]\s+", re.MULTILINE)
PERCENT_PATTERN = re.compile(r"\d+(?:\.\d+)?\s?%")
COUNT_PATTERN = re.compile(
    r"\b\d+\+?\s+(?:users|projects|students|customers|clients|records|models|"
    r"datasets|features|apps|applications|endpoints|members|tests|hours)\b",
    re.IGNORECASE,
)


def clean_text(text):
    text = text.lower()
    return re.sub(r"\s+", " ", text).strip()


def extract_skills(text):
    """Return the list of known skills found in the text."""
    text = clean_text(text)
    found = []
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9+#])" + re.escape(skill) + r"(?![a-z0-9+#])"
        if re.search(pattern, text):
            found.append(skill)
    return found


def text_similarity(resume_text, jd_text):
    """Cosine similarity between resume and job description (0 to 1)."""
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform([clean_text(resume_text), clean_text(jd_text)])
    return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])


def check_sections(resume_text):
    text = clean_text(resume_text)
    result = {}
    for section, keywords in SECTIONS.items():
        result[section] = any(k in text for k in keywords)
    return result


def group_by_category(skills):
    """Group a list of skills by their category."""
    grouped = {}
    for skill in skills:
        category = SKILL_CATEGORY.get(skill, "Other")
        grouped.setdefault(category, []).append(skill)
    return grouped


def has_email(resume_text):
    return bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", resume_text))


def ats_check(resume_text, sections, email_found):
    """Simple ATS readability check. Returns a score out of 100 and tips."""
    text = clean_text(resume_text)

    bullets = len(BULLET_PATTERN.findall(resume_text))
    verbs_found = [v for v in dict.fromkeys(ACTION_VERBS) if re.search(r"\b" + v + r"\b", text)]
    metrics = len(PERCENT_PATTERN.findall(resume_text)) + len(COUNT_PATTERN.findall(resume_text))
    has_links = bool(re.search(r"linkedin\.com|github\.com", text))

    score = 0
    score += 10 if email_found else 0
    score += 10 if has_links else 0
    score += 15 if bullets >= 5 else (8 if bullets >= 1 else 0)
    score += min(len(verbs_found), 8) / 8 * 20
    score += min(metrics, 3) / 3 * 20
    score += 5 * sum(1 for present in sections.values() if present)

    tips = []
    if bullets < 5:
        tips.append("Use bullet points to describe your projects and experience (at least 5 in total).")
    if len(verbs_found) < 5:
        tips.append("Start bullet points with action verbs like developed, built, designed or deployed.")
    if metrics < 2:
        tips.append("Add numbers to your achievements, for example 'improved accuracy by 15%'.")
    if not has_links:
        tips.append("Add your LinkedIn or GitHub link.")
    if not tips:
        tips.append("Your resume is well structured for ATS systems.")

    return {
        "score": round(score, 1),
        "bullets": bullets,
        "action_verbs": verbs_found,
        "metrics": metrics,
        "has_links": has_links,
        "tips": tips,
    }


def build_suggestions(missing_skills, sections, word_count, email_found):
    tips = []

    if missing_skills:
        tips.append(
            "Add these skills if you genuinely have them: "
            + ", ".join(missing_skills[:8]) + "."
        )
    for section, present in sections.items():
        if not present:
            tips.append(f"Add a '{section}' section to your resume.")
    if not email_found:
        tips.append("Add a professional email address to your contact details.")
    if word_count < 150:
        tips.append("Your resume looks too short. Add more details about projects and achievements.")
    elif word_count > 1000:
        tips.append("Your resume looks too long. Try to keep it to 1 page (fresher) or 2 pages.")
    if not tips:
        tips.append("Great resume! Keep it updated with your latest projects.")
    return tips


def analyze_resume(resume_text, jd_text):
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)

    matched = [s for s in jd_skills if s in resume_skills]
    missing = [s for s in jd_skills if s not in resume_skills]

    # Skill score
    skill_score = (len(matched) / len(jd_skills) * 100) if jd_skills else 0

    # Similarity score (scaled, since raw cosine values are usually low)
    similarity = text_similarity(resume_text, jd_text)
    similarity_score = min(similarity * 2.5, 1) * 100

    # Final score: 70% skills + 30% text similarity
    if jd_skills:
        final_score = 0.7 * skill_score + 0.3 * similarity_score
    else:
        final_score = similarity_score

    sections = check_sections(resume_text)
    word_count = len(resume_text.split())
    email_found = has_email(resume_text)
    ats = ats_check(resume_text, sections, email_found)

    if final_score >= 75:
        verdict = "Strong match"
    elif final_score >= 50:
        verdict = "Moderate match"
    else:
        verdict = "Weak match"

    return {
        "score": round(final_score, 1),
        "verdict": verdict,
        "skill_score": round(skill_score, 1),
        "similarity_score": round(similarity_score, 1),
        "resume_skills": resume_skills,
        "categories": group_by_category(resume_skills),
        "matched": matched,
        "missing": missing,
        "sections": sections,
        "word_count": word_count,
        "ats": ats,
        "suggestions": build_suggestions(missing, sections, word_count, email_found),
    }