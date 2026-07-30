import urllib.parse

def generate_insights(raw_text: str, extracted_skills: list, top_role: dict):
    extracted_set = set([s.lower() for s in extracted_skills])
    required_set = set([s.lower() for s in top_role["required_skills"]])
    missing_skills = sorted(list(required_set.difference(extracted_set)))

    # 1. Resume Score Logic
    words = len(raw_text.split())
    score = 0
    feedback = []

    if words >= 250:
        score += 35
        feedback.append("✅ Optimal resume word density and length.")
    else:
        score += 20
        feedback.append("⚠️ Resume is too concise. Add more project and experience details.")

    if len(extracted_skills) >= 6:
        score += 35
        feedback.append("✅ Strong technical skills detected.")
    elif len(extracted_skills) >= 3:
        score += 20
        feedback.append("⚠️ Moderate technical skills detected. Consider adding target frameworks.")
    else:
        score += 10
        feedback.append("❌ Low technical skill count detected.")

    score += min(30, int(top_role["score"] * 0.3))
    total_score = min(100, score)

    # 2. Resume Writing Tips
    tips = []
    text_lower = raw_text.lower()
    if "github" not in text_lower and "linkedin" not in text_lower:
        tips.append("📌 Add active LinkedIn profile and GitHub repository links at the top.")
    if words < 300:
        tips.append("📌 Use strong action verbs (e.g., Developed, Built, Scaled) for project bullets.")
    if len(missing_skills) > 0:
        tips.append(f"📌 Explicitly include missing core skills like '{', '.join(missing_skills[:3])}' in your Skills section.")
    tips.append("📌 Keep clear, standard headings: Education, Work Experience, Projects, Skills.")

    # 3. Career Recommendations
    career_recs = [
        f"🎯 Role Target: Prepare for Entry/Mid-Level {top_role['job_role']} positions.",
        f"💼 Portfolio Development: Build 2 practical projects including: {', '.join(top_role['required_skills'][:3])}.",
        f"🌐 Personal Branding: Update LinkedIn summary/headline to '{top_role['job_role']} Enthusiast'."
    ]

    # 4. Learning Roadmap
    roadmap = []
    if missing_skills:
        for idx, skill in enumerate(missing_skills, 1):
            roadmap.append({
                "phase": f"Phase {idx}",
                "topic": f"Master {skill.capitalize()}",
                "task": f"Learn foundational concepts of {skill} and build a demo project."
            })
    else:
        roadmap.append({
            "phase": "Phase 1",
            "topic": "Skill Profile Complete",
            "task": "Your resume satisfies the primary skills for this role."
        })

    # 5. Recommended Skills, Courses & YouTube Tutorials
    recommended_skills = missing_skills if missing_skills else ["System Design", "Docker Deployment", "CI/CD Pipelines"]
    courses = []
    youtube = []

    for skill in recommended_skills[:4]:
        courses.append({
            "name": f"{skill.capitalize()} Masterclass & Certification",
            "platform": "Coursera / Udemy",
            "url": f"https://www.coursera.org/search?query={urllib.parse.quote(skill)}"
        })
        youtube.append({
            "title": f"Complete {skill.capitalize()} Tutorial & Project Course",
            "url": f"https://www.youtube.com/results?search_query={urllib.parse.quote(skill + ' course tutorial')}"
        })

    return {
        "resume_score": total_score,
        "score_feedback": feedback,
        "writing_tips": tips,
        "career_recommendations": career_recs,
        "roadmap": roadmap,
        "recommended_skills": recommended_skills,
        "courses": courses,
        "youtube_videos": youtube
    }