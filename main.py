from fastapi import FastAPI
from models import NewsInput, ScoreResponse
from theme_classifier import classify_theme, THEMES
from scoring_engine import (
    compute_heat_index,
    disruption_score,
    alert_level,
    generate_risk_implications,
    detect_macro_direction
)

app = FastAPI()

@app.get("/")
def home():
    return {"message": "MacroMind backend is running"}

@app.post("/score")
def score_news(item: NewsInput):

    text = item.headline + " " + item.summary

    theme = classify_theme(text)

    heat = compute_heat_index(theme)
    disruption = disruption_score(text)

    direction = detect_macro_direction(text)

    alert = alert_level(heat, disruption)

    risks = generate_risk_implications(theme, direction)

    return {
        "theme": theme,
        "direction": direction,
        "heat_index": heat,
        "disruption_score": disruption,
        "alert_level": alert,
        "risk_implications": risks
    }

@app.get("/themes")
def get_theme_heat():

    results = []

    for theme in THEMES.keys():
        heat = compute_heat_index(theme)

        results.append({
            "theme": theme,
            "heat_index": heat
        })

    return results