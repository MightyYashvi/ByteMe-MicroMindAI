from datetime import datetime
from sentiment_analyzer import SentimentAnalyzer
from database import get_articles_by_theme
import yaml

POLICY_TERMS = [
    "fed", "ecb", "rate hike", "rate cut", "inflation", "cpi",
    "war", "sanctions", "tariffs", "recession", "gdp"
]

URGENCY_TERMS = [
    "unexpected", "surge", "plunge", "shock", "emergency",
    "spike", "collapse", "escalates"
]
POSITIVE_WORDS = ["rise", "rises", "surge", "increase", "higher"]

NEGATIVE_WORDS = ["drop", "drops", "fall", "decline", "lower"]

def load_config():
    with open('config.yml', 'r') as f:
        return yaml.safe_load(f)

CONFIG = load_config()

def compute_heat_index(theme):
    articles = get_articles_by_theme(theme)
    now = datetime.now()
    
    time_weighted_score = 0
    
    for article in articles:
        article_time = datetime.fromisoformat(article["timestamp"])
        time_delta = now - article_time
        
        # Apply a decay factor to the score based on the age of the article
        decay_factor = 0.95 ** (time_delta.days)
        time_weighted_score += decay_factor
        
    # Normalize the score to a 0-10 scale
    score = min(time_weighted_score, 10)
    
    return round(score, 2)

def disruption_score(text, sentiment):
    text = text.lower()

    policy = 0
    for term in POLICY_TERMS:
        if term in text:
            policy += 2

    urgency = 0
    for term in URGENCY_TERMS:
        if term in text:
            urgency += 2
            
    # Amplify the score based on negative sentiment
    if sentiment['label'] == 'NEGATIVE':
        urgency *= (1 + sentiment['score'])

    score = min(policy + urgency, 10)
    return score

def alert_level(heat_index, disruption):

    if heat_index >= 8 or disruption >= 8:
        return "critical"

    if heat_index >= 6 or disruption >= 6:
        return "priority"

    if heat_index >= 4 or disruption >= 4:
        return "hot"

    if heat_index >= 2:
        return "warm"

    return "normal"

def get_theme_trend(theme: str):
    articles = get_articles_by_theme(theme)
    trend = [article["timestamp"] for article in articles]
    return trend


def detect_macro_direction(text):

    text = text.lower()

    for word in POSITIVE_WORDS:
        if word in text:
            return "up"

    for word in NEGATIVE_WORDS:
        if word in text:
            return "down"

    return "neutral"