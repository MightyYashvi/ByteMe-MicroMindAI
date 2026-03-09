from fastapi import FastAPI
from models import NewsInput, ScoreResponse, MacroEvent, RiskImplication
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
from nlp_engine import generate_agent_debate, AgentDebate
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
        "sentiment": sentiment,
        "global_macro_events": debate.global_macro_events
    }

@app.get("/api/analyze-latest-news")
def analyze_latest_news():
    with open("mock_data.json", "r") as f:
        data = json.load(f)
    
    results = []
    for news in data:
        headline = news["headline"]
        summary = news["summary"]
        text = headline + " " + summary

        theme = classify_theme(text)
        sentiment = sentiment_analyzer.analyze_sentiment(text)
        
        insert_article(headline, summary, theme)

        heat = compute_heat_index(theme)
        disruption = disruption_score(text, sentiment)
        direction = detect_macro_direction(text)
        alert = alert_level(heat, disruption)

        results.append({
            "headline": headline,
            "summary": summary,
            "theme": theme,
            "metrics": {
                "heat_index": heat,
                "disruption_score": disruption,
                "alert_level": alert,
            },
            "sentiment": sentiment,
            "direction": direction
        })

    # Sort results by alert level priority and disruption score
    # priority order: critical > priority > hot > warm > normal
    alert_priority = {"critical": 0, "priority": 1, "hot": 2, "warm": 3, "normal": 4}
    results.sort(key=lambda x: (alert_priority.get(x["metrics"]["alert_level"], 5), -x["metrics"]["disruption_score"]))

    return results

@app.post("/api/analyze-story")
def analyze_story(news: NewsInput):
    headline = news.headline
    summary = news.summary
    
    debate = generate_agent_debate(headline, summary)

    # Mock domino_chain for now
    domino_chain = ["CPI Beats", "Fed Holds", "USD Strengthens", "EM FX Drops"]

    bull_argument = "N/A"
    bear_argument = "N/A"
    risk_implications = []

    for arg in debate.debate:
        name_lower = arg.agent_name.lower()
        if "bull" in name_lower:
            bull_argument = arg.argument
        elif "bear" in name_lower:
            bear_argument = arg.argument
        elif "risk" in name_lower:
            risk_implications = arg.argument

    if bull_argument == "N/A" and bear_argument == "N/A":
        str_args = [arg.argument for arg in debate.debate if isinstance(arg.argument, str)]
        if len(str_args) >= 1: bull_argument = str_args[0]
        if len(str_args) >= 2: bear_argument = str_args[1]

    return {
        "debate_room": {
            "bull_argument": bull_argument,
            "bear_argument": bear_argument,
            "risk_implications": risk_implications,
        },
        "domino_chain": domino_chain,
        "global_macro_events": debate.global_macro_events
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