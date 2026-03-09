from fastapi import FastAPI
from models import NewsInput, ScoreResponse
from theme_classifier import classify_theme
from scoring_engine import (
    compute_heat_index,
    disruption_score,
    alert_level,
    detect_macro_direction,
    get_theme_trend
)
from sentiment_analyzer import SentimentAnalyzer
from database import create_table, insert_article
import json
from nlp_engine import generate_agent_debate
import random
from typing import List
import yaml

app = FastAPI()
sentiment_analyzer = SentimentAnalyzer()

@app.on_event("startup")
def on_startup():
    create_table()

@app.get("/")
def home():
    return {"message": "MacroMind backend is running"}

@app.post("/score", response_model=ScoreResponse)
def score_news(item: NewsInput):

    text = item.headline + " " + item.summary

    theme = classify_theme(text)
    sentiment = sentiment_analyzer.analyze_sentiment(text)
    
    insert_article(item.headline, item.summary, theme)

    heat = compute_heat_index(theme)
    disruption = disruption_score(text, sentiment)
    direction = detect_macro_direction(text)
    alert = alert_level(heat, disruption)

    debate = generate_agent_debate(item.headline, item.summary)
    risks = next((arg.argument for arg in debate.debate if arg.agent_name == "Risk Manager"), [])

    return {
        "theme": theme,
        "direction": direction,
        "heat_index": heat,
        "disruption_score": disruption,
        "alert_level": alert,
        "risk_implications": risks,
        "sentiment": sentiment
    }

@app.get("/api/analyze-latest-news")
def analyze_latest_news():
    with open("mock_data.json", "r") as f:
        data = json.load(f)
    
    latest_news = random.choice(data)
    headline = latest_news["headline"]
    summary = latest_news["summary"]
    text = headline + " " + summary

    theme = classify_theme(text)
    sentiment = sentiment_analyzer.analyze_sentiment(text)
    
    insert_article(headline, summary, theme)

    heat = compute_heat_index(theme)
    disruption = disruption_score(text, sentiment)
    direction = detect_macro_direction(text)
    alert = alert_level(heat, disruption)

    debate = generate_agent_debate(headline, summary)

    # Mock domino_chain for now
    domino_chain = ["CPI Beats", "Fed Holds", "USD Strengthens", "EM FX Drops"]

    bull_argument = next((arg.argument for arg in debate.debate if arg.agent_name == "Bull"), "N/A")
    bear_argument = next((arg.argument for arg in debate.debate if arg.agent_name == "Bear"), "N/A")
    risk_implications = next((arg.argument for arg in debate.debate if arg.agent_name == "Risk Manager"), [])

    return {
        "event_text": headline,
        "summary": summary,
        "theme": theme,
        "metrics": {
            "heat_index": heat,
            "disruption_score": disruption,
            "alert_level": alert,
        },
        "debate_room": {
            "bull_argument": bull_argument,
            "bear_argument": bear_argument,
            "risk_implications": risk_implications,
        },
        "domino_chain": domino_chain,
        "sentiment": sentiment
    }

@app.get("/themes")
def get_theme_heat():

    with open("config.yml", "r") as f:
        config = yaml.safe_load(f)
    THEMES = config["themes"]

    results = []

    for theme in THEMES.keys():
        heat = compute_heat_index(theme)

        results.append({
            "theme": theme,
            "heat_index": heat
        })

    return results

@app.get("/trends/{theme}")
def get_trends(theme: str):
    trend = get_theme_trend(theme)
    return {"theme": theme, "trend": trend}