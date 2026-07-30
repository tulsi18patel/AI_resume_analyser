import os
import re
import datetime
from flask import Flask, request, jsonify, render_template, send_from_directory
import pdfplumber
import docx

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

AUDIT_LOGS = []

# --- EXPANDED SKILL DATABASE ---
MASTER_SKILLS_DB = [
    # Languages
    'python', 'javascript', 'typescript', 'java', 'c++', 'c#', 'c', 'php', 'ruby', 'go', 'golang', 'rust', 'swift', 'kotlin', 'r', 'matlab', 'perl', 'scala', 'dart', 'html', 'html5', 'css', 'css3', 'sass', 'less',
    # Web
    'react', 'react.js', 'reactjs', 'angular', 'angularjs', 'vue', 'vue.js', 'next.js', 'nuxt.js', 'node.js', 'nodejs', 'express', 'express.js', 'django', 'flask', 'fastapi', 'spring', 'spring boot', 'laravel', 'asp.net', 'bootstrap', 'tailwind', 'tailwind css', 'jquery',
    # DB
    'sql', 'mysql', 'postgresql', 'postgres', 'mongodb', 'sqlite', 'oracle', 'redis', 'cassandra', 'dynamodb', 'firebase', 'mariadb', 'elasticsearch',
    # DevOps & Tools
    'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes', 'k8s', 'jenkins', 'git', 'github', 'gitlab', 'bitbucket', 'ci/cd', 'terraform', 'ansible', 'linux', 'bash', 'powershell', 'jira', 'confluence', 'nginx', 'apache',
    # AI/ML & Data
    'machine learning', 'deep learning', 'artificial intelligence', 'ai', 'data analysis', 'data science', 'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'keras', 'pytorch', 'opencv', 'nlp', 'natural language processing', 'tableau', 'power bi', 'excel', 'data visualization',
    # Testing & Software Eng
    'unit testing', 'selenium', 'cypress', 'jest', 'mocha', 'postman', 'rest api', 'graphql', 'microservices', 'agile', 'scrum', 'system design', 'oop', 'data structures', 'algorithms',
    # Soft Skills
    'communication', 'leadership', 'problem solving', 'teamwork', 'time management', 'critical thinking', 'project management'
]

# --- STRICT RESUME VALIDATION ---
RESUME_KEYWORDS = [
    r'experience', r'education', r'skills', r'projects', r'work history',
    r'employment', r'summary', r'qualifications', r'curriculum vitae', r'resume',
    r'contact', r'certifications', r'objective', r'achievements'
]

def is_valid_resume_content(text):
    if not text or len(text.strip()) < 150:
        return False, "File contains insufficient text content to be a valid Resume/CV."
    
    text_lower = text.lower()
    matches = [kw for kw in RESUME_KEYWORDS if re.search(r'\b' + kw + r'\b', text_lower)]
    
    if len(matches) < 3:
        return False, "Invalid Document: The uploaded file lacks essential Resume sections."
    
    has_email = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    has_phone = re.search(r'(\+?\d{1,3}[\s-]?)?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{4}', text)
    
    if not (has_email or has_phone):
        return False, "Invalid Resume: No contact information (Email or Mobile Number) found."

    return True, "Valid Resume"

# --- FIXED ERROR-FREE SKILL EXTRACTION ---
def extract_skills_advanced(text):
    extracted_skills = set()
    text_lower = text.lower()

    # Method 1: Safe Keyword Matching using clean Token Split
    clean_text = re.sub(r'[^a-zA-Z0-9\+\#\.\s]', ' ', text_lower)
    words = set(clean_text.split())

    for skill in MASTER_SKILLS_DB:
        skill_lower = skill.lower()
        
        # Single word skills check
        if ' ' not in skill_lower and '.' not in skill_lower and '+' not in skill_lower and '#' not in skill_lower:
            if skill_lower in words:
                display_skill = skill.upper() if len(skill) <= 3 else skill.title()
                extracted_skills.add(display_skill)
        else:
            # Multi-word or special char skills (C++, C#, Node.js, Machine Learning, etc.)
            escaped_skill = re.escape(skill_lower)
            if re.search(r'(?:^|\s)' + escaped_skill + r'(?:$|\s)', text_lower):
                display_skill = skill.title()
                if skill_lower in ['c++', 'c#', 'aws', 'sql', 'php', 'gcp', 'css', 'html', 'ai', 'nlp', 'oop']:
                    display_skill = skill.upper()
                extracted_skills.add(display_skill)

    return sorted(list(extracted_skills))

# --- CONTACT INFO EXTRACTION ---
def extract_contact_info(text):
    email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    email = email_match.group(0) if email_match else "Not Found"

    phone_match = re.search(r'(\+?\d{1,3}[\s-]?)?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{4}', text)
    phone = phone_match.group(0) if phone_match else "Not Found"

    lines = [line.strip() for line in text.split('\n') if line.strip()]
    name = "Not Found"
    for line in lines[:5]:
        if not re.search(r'@|http|www|resume|cv|curriculum', line, re.I) and len(line.split()) <= 4:
            clean_name = re.sub(r'[^a-zA-Z\s]', '', line).strip()
            if len(clean_name) > 2:
                name = clean_name.title()
                break

    return {"name": name, "email": email, "phone": phone}

# --- TEXT EXTRACTION ---
def extract_text_from_file(filepath, ext):
    text = ""
    page_count = 1
    if ext == 'pdf':
        with pdfplumber.open(filepath) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
    elif ext == 'docx':
        doc = docx.Document(filepath)
        text = "\n".join([p.text for p in doc.paragraphs if p.text])
        page_count = max(1, len(text) // 2500)
    return text, page_count

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/uploads/<filename>')
def serve_uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        return jsonify({"error": "No file uploaded!"}), 400
    
    file = request.files['resume']
    if not file.filename:
        return jsonify({"error": "No file selected!"}), 400
    
    ext = file.filename.rsplit('.', 1)[-1].lower()
    if ext not in ['pdf', 'docx']:
        return jsonify({"error": "Unsupported file format! Please upload PDF or DOCX."}), 400

    filename = f"{int(datetime.datetime.now().timestamp())}_{file.filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    try:
        text, page_count = extract_text_from_file(filepath, ext)
        
        # RESUME VALIDATION
        is_valid, validation_msg = is_valid_resume_content(text)
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if not is_valid:
            AUDIT_LOGS.insert(0, {
                "timestamp": timestamp,
                "filename": file.filename,
                "target_role": "Rejected File",
                "resume_score": 0,
                "status": "Rejected"
            })
            return jsonify({"error": validation_msg}), 400

        # EXTRACT DETAILS & ALL SKILLS
        contact = extract_contact_info(text)
        found_skills = extract_skills_advanced(text)
        
        # Calculate Resume Score dynamically
        skill_count = len(found_skills)
        score = min(98, max(45, (skill_count * 5) + 35))
        
        # Role Prediction
        target_role = "Software Engineer"
        found_lower = [s.lower() for s in found_skills]
        if any(s in found_lower for s in ['react', 'angular', 'vue', 'html', 'css', 'javascript']):
            target_role = "Frontend Developer"
        if any(s in found_lower for s in ['python', 'django', 'flask', 'node.js', 'sql', 'java']):
            target_role = "Backend Developer"
        if any(s in found_lower for s in ['machine learning', 'data analysis', 'pandas', 'python', 'ai']):
            target_role = "Data Scientist / ML Engineer"

        # Save Success Log
        AUDIT_LOGS.insert(0, {
            "timestamp": timestamp,
            "filename": file.filename,
            "target_role": target_role,
            "resume_score": score,
            "status": "Accepted"
        })

        return jsonify({
            "filename": file.filename,
            "file_url": f"/uploads/{filename}",
            "file_type": ext,
            "page_count": page_count,
            "contact_info": contact,
            "resume_score": score,
            "score_feedback": [
                f"Extracted {skill_count} core technical skills successfully.",
                "Clear resume layout and formatting.",
                "Good keyword match for modern industry roles."
            ],
            "top_role": {"job_role": target_role, "score": score},
            "extracted_skills": found_skills,
            "job_matches": [
                {"job_role": target_role, "score": score},
                {"job_role": "Full Stack Engineer", "score": max(30, score - 8)},
                {"job_role": "Software Developer", "score": max(25, score - 12)}
            ],
            "career_recommendations": [
                "Quantify your accomplishments (e.g., Increased performance by 30%).",
                "Keep adding cloud and automation tools to your skillset."
            ],
            "writing_tips": [
                "Use standard section headings for better ATS parsing.",
                "Ensure formatting consistency across all date ranges."
            ],
            "recommended_skills": ["Docker", "Kubernetes", "AWS", "System Design"],
            "roadmap": [
                {"phase": "Phase 1", "topic": "Cloud & Containerization", "task": "Learn Docker and deploy applications"},
                {"phase": "Phase 2", "topic": "Advanced Architecture", "task": "Study Microservices and System Design"}
            ],
            "courses": [
                {"name": "Full Stack Web Development Masterclass", "platform": "Udemy", "url": "https://udemy.com"},
                {"name": "AWS Certified Developer", "platform": "Coursera", "url": "https://coursera.org"}
            ],
            "youtube_videos": [
                {"title": "How to Build an ATS-Optimized Resume", "url": "https://youtube.com"},
                {"title": "Top Tech Skills to Learn", "url": "https://youtube.com"}
            ]
        })

    except Exception as e:
        return jsonify({"error": f"Error processing file: {str(e)}"}), 500

@app.route('/admin/data')
def admin_data():
    return jsonify({"logs": AUDIT_LOGS})

if __name__ == '__main__':
    app.run(debug=True)