import re

SKILL_DICTIONARY = [
    "python", "c", "c++", "c#", "java", "javascript", "typescript", "html", "css", "html5", "css3",
    "react", "angular", "vue", "node.js", "express", "django", "flask", "fastapi", "spring boot",
    ".net", "php", "sql", "mysql", "postgresql", "sqlite", "mongodb", "redis", "power bi", "tableau",
    "excel", "machine learning", "ml", "deep learning", "ai", "data science", "pandas", "numpy",
    "scikit-learn", "tensorflow", "keras", "pytorch", "opencv", "nlp", "llm", "rag", "langchain",
    "transformers", "hugging face", "yolo", "aws", "azure", "docker", "kubernetes", "git", "github",
    "rest api", "graphql", "microservices", "android", "kotlin", "swift", "flutter", "firebase"
]

def extract_contact_info(raw_text: str) -> dict:
    # 1. Email Extraction
    email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', raw_text)
    email = email_match.group(0) if email_match else "Not Found"

    # 2. Phone Number Extraction
    phone_match = re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', raw_text)
    phone = phone_match.group(0) if phone_match else "Not Found"

    # 3. Name Extraction (First line heuristic or standard pattern)
    lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
    name = "Not Detected"
    if lines:
        first_line = lines[0]
        if len(first_line.split()) <= 4 and not re.search(r'@|http|resume|cv', first_line, re.I):
            name = first_line.title()
        elif len(lines) > 1 and len(lines[1].split()) <= 4 and not re.search(r'@|http|resume|cv', lines[1], re.I):
            name = lines[1].title()

    return {
        "name": name,
        "email": email,
        "phone": phone
    }

def extract_skills(cleaned_text: str) -> list:
    found = set()
    text_padded = f" {cleaned_text} "
    for skill in SKILL_DICTIONARY:
        pattern = r'(?<=[\s,.\/\(\)\[\]])' + re.escape(skill) + r'(?=[\s,.\/\(\)\[\]])'
        if re.search(pattern, text_padded, re.IGNORECASE):
            found.add(skill.upper() if len(skill) <= 3 else skill.title())
    return sorted(list(found))