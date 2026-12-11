https://resume-analyzer-6zcq.onrender.com

✨ Features
Upload a resume as PDF or TXT (max 2 MB)
Match score out of 100 with a verdict (Strong / Moderate / Weak match)
Matched and missing skills compared with the job description
Ready-made job roles (Python Developer, Data Analyst, ML Engineer, and more) to test without searching for a job description
Skills chart showing the skills found in each category (Chart.js)
ATS readability check with a score out of 100: bullet points, action verbs, numbers and metrics, LinkedIn/GitHub link, email and standard sections
Resume section check (Education, Skills, Projects, Experience, Certifications)
Improvement suggestions based on the analysis
Downloadable PDF report of the full analysis 
History page with anonymous usage statistics, stored in MySQL

🧠 How It Works
Text is extracted from the uploaded resume using pypdf.
Skills are detected in both the resume and the job description using a CSV dataset of 136 skills in 8 categories (skills_dataset.csv) with regex word-boundary matching.
Skill score = matched skills ÷ skills required in the job description × 100.
Text similarity is calculated with TF-IDF + cosine similarity (scikit-learn) and scaled to a 0–100 range.
Final score = 70% skill score + 30% text similarity.
An ATS check scores the resume's structure out of 100 (email 10, link 10, bullet points up to 15, action verbs up to 20, metrics up to 20, sections 25).
Only the anonymous result (scores and skill lists) is saved to MySQL. The resume itself is never stored.

☁️ Deployment

Deployed on Render as a Web Service:

Build command: pip install -r requirements.txt
Start command: gunicorn app:app
Environment variables are set in the Render dashboard
Every push to main triggers an automatic redeploy

🔒 Privacy

Resumes are processed in memory and are never stored. The database saves only anonymous results (score, verdict, and skill lists), with no file names or personal details.
