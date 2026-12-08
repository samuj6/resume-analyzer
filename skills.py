import csv
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
CSV_PATH = os.path.join(BASE_DIR, "skills_dataset.csv")


def load_skills():
    """Read skills and their categories from skills_dataset.csv"""
    skills = []
    categories = {}
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            name = row["skill"].strip().lower()
            if name and name not in categories:
                skills.append(name)
                categories[name] = row["category"].strip()
    return skills, categories


SKILLS, SKILL_CATEGORY = load_skills()