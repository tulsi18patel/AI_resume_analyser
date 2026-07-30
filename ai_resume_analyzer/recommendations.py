import urllib.parse

COURSE_DATABASE = {
    "python": {"name": "Python for Everybody", "platform": "Coursera", "url": "https://www.coursera.org/specializations/python"},
    "sql": {"name": "The Complete SQL Bootcamp", "platform": "Udemy", "url": "https://www.udemy.com/course/the-complete-sql-bootcamp/"},
    "power bi": {"name": "Microsoft Power BI Data Analyst", "platform": "Coursera", "url": "https://www.coursera.org/professional-certificates/microsoft-power-bi-data-analyst"},
    "machine learning": {"name": "Machine Learning Specialization by Andrew Ng", "platform": "Coursera", "url": "https://www.coursera.org/specializations/machine-learning-introduction"},
    "pytorch": {"name": "Deep Learning with PyTorch", "platform": "Udacity", "url": "https://www.udacity.com/course/deep-learning-pytorch--ud188"},
    "docker": {"name": "Docker Mastery", "platform": "Udemy", "url": "https://www.udemy.com/course/docker-mastery/"}
}

DEFAULT_COURSE = {"name": "Computer Science & Software Development Fundamentals", "platform": "edX", "url": "https://www.edx.org/"}

def calculate_resume_score(raw_text, extracted_skills, top_match_score):
    score = 0
    feedback = []
    word_count = len(raw_text.split())

    if word_count >= 250:
        score += 25
        feedback.append("✅ Resume length is optimal (Good word count).")
    else:
        score += 10
        feedback.append("⚠️ Resume is too short. Add more detailed project descriptions.")

    skill_count = len(extracted_skills)
    if skill_count >= 8:
        score += 35
        feedback.append("✅ Excellent skill coverage detected.")
    elif skill_count >= 4:
        score += 20
        feedback.append("⚠️ Moderate skills found. Try adding key tools & frameworks.")
    else:
        score += 10
        feedback.append("❌ Low technical skills detected. Highlight relevant tools.")

    match_contrib = min(30, int(top_match_score * 0.3))
    score += match_contrib

    keywords = ["managed", "developed", "built", "designed", "created", "analyzed", "led", "implemented"]
    found_keywords = [k for k in keywords if k in raw_text.lower()]
    if len(found_keywords) >= 3:
        score += 10
        feedback.append("✅ Strong action verbs used in experience descriptions.")
    else:
        feedback.append("💡 Tip: Use impactful action verbs (e.g., Developed, Built, Managed).")

    return min(100, score), feedback

def get_resume_tips(raw_text, missing_skills):
    tips = [
        "Include quantifiable metrics (e.g., 'Improved model accuracy by 15%').",
        "Keep formatting clean, simple, and ATS-friendly (avoid graphics in PDF).",
        "Tailor your summary section specifically to your target job role."
    ]
    if missing_skills:
        tips.append(f"Highlight any experience or projects related to missing skills: {', '.join(missing_skills[:3])}.")
    return tips

def get_recommendations(missing_skills, target_role):
    courses = []
    youtube_videos = []
    
    for skill in missing_skills[:4]:
        skill_lower = skill.lower()
        if skill_lower in COURSE_DATABASE:
            courses.append(COURSE_DATABASE[skill_lower])
        else:
            courses.append({
                "name": f"Learn {skill.capitalize()} Masterclass",
                "platform": "Udemy / Coursera",
                "url": f"https://www.coursera.org/search?query={urllib.parse.quote(skill)}"
            })
            
        youtube_videos.append({
            "title": f"Complete {skill.capitalize()} Tutorial for Beginners",
            "url": f"https://www.youtube.com/results?search_query={urllib.parse.quote(skill + ' full course tutorial')}"
        })

    if not courses:
        courses.append(DEFAULT_COURSE)
    if not youtube_videos:
        youtube_videos.append({
            "title": f"{target_role} Career Guide & Roadmap",
            "url": f"https://www.youtube.com/results?search_query={urllib.parse.quote(target_role + ' roadmap guide')}"
        })

    career_recommendations = [
        f"Apply for entry-level / mid-level {target_role} positions.",
        f"Build 2-3 portfolio projects focused on key required skills.",
        f"Optimize your LinkedIn profile headline for '{target_role}'."
    ]

    return {
        "courses": courses,
        "youtube_videos": youtube_videos,
        "recommended_skills": missing_skills[:5],
        "career_recommendations": career_recommendations
    }
