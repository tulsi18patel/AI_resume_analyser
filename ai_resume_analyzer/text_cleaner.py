import re

def clean_text(text: str) -> str:
    if not text:
        return ""
    text = text.lower()
    # Extra spaces ko remove karna
    text = re.sub(r'\s+', ' ', text)
    # Alphanumeric aur technical symbols (+, #, ., @, -) ko allow karna
    text = re.sub(r'[^a-z0-9\s\+\#\.\@\-]', ' ', text)
    return text.strip()