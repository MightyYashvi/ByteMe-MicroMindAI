from transformers import pipeline
import yaml

def load_config():
    with open('config.yml', 'r') as f:
        return yaml.safe_load(f)

CONFIG = load_config()
THEMES = CONFIG.get('themes', {})

# Zero-shot classification model
classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

def classify_theme_zero_shot(text: str):
    """
    Classifies the theme of the text using a zero-shot classification model.
    """
    candidate_labels = list(THEMES.keys())
    result = classifier(text, candidate_labels)
    return result['labels'][0]

def classify_theme(text: str):
    """
    Classifies the theme of the text using a combination of zero-shot classification and keyword matching.
    """
    try:
        # First, try to classify using the zero-shot model
        theme = classify_theme_zero_shot(text)
        if theme:
            return theme
    except Exception:
        # If the zero-shot model fails, fall back to the keyword-based approach
        pass

    # Fallback to keyword-based classification
    text = text.lower()
    scores = {}

    for theme, keywords in THEMES.items():
        score = 0
        for kw in keywords:
            if kw in text:
                score += 1
        scores[theme] = score

    best_theme = max(scores, key=scores.get)

    if scores[best_theme] == 0:
        return "general"

    return best_theme