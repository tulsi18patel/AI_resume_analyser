import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def calculate_matches(resume_text: str, csv_path: str = "data/job_roles.csv") -> list:
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
    else:
        df = pd.DataFrame({
            "Job Role": ["Data Analyst", "Machine Learning Engineer"],
            "Required Skills": ["Python, SQL, Excel, Pandas", "Python, ML, scikit-learn, Docker"]
        })

    documents = [resume_text] + df["Required Skills"].astype(str).tolist()
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(documents)
    
    # Cosine Similarity score calculation
    cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

    results = []
    for idx, score in enumerate(cosine_sim):
        match_perc = round(score * 100, 1)
        req_skills = [s.strip() for s in str(df.iloc[idx]["Required Skills"]).split(",")]
        results.append({
            "job_role": df.iloc[idx]["Job Role"],
            "required_skills": req_skills,
            "score": match_perc
        })

    return sorted(results, key=lambda x: x["score"], reverse=True)