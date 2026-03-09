import json
from datetime import datetime, timedelta
from theme_classifier import classify_theme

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

def load_articles():
    with open("mock_data.json", "r", encoding="utf-8") as f:
        return json.load(f)

def compute_heat_index(theme):
    articles = load_articles()

    timestamps = [datetime.fromisoformat(a["timestamp"]) for a in articles]
    now = max(timestamps)

    last_24h = now - timedelta(hours=24)
    last_7d = now - timedelta(days=7)

    current_count = 0
    previous_count = 0

    for article in articles:
        text = article["headline"] + " " + article["summary"]
        article_theme = classify_theme(text)
        article_time = datetime.fromisoformat(article["timestamp"])

        if article_theme != theme:
            continue

        if article_time >= last_24h:
            current_count += 1
        elif article_time >= last_7d:
            previous_count += 1

    baseline = previous_count / 6 if previous_count > 0 else 0
    raw_score = current_count / (baseline + 1)
    score = min(raw_score * 4, 10)

    return round(score, 2)

def disruption_score(text):
    text = text.lower()

    policy = 0
    for term in POLICY_TERMS:
        if term in text:
            policy += 2

    urgency = 0
    for term in URGENCY_TERMS:
        if term in text:
            urgency += 2

    score = min(policy + urgency, 10)
    return score
def alert_level(heat_index, disruption):

    if heat_index >= 7 or disruption >= 7:
        return "priority"

    if heat_index >= 4 or disruption >= 5:
        return "hot"

    if heat_index >= 2:
        return "warm"

    return "normal"

RISK_MAP = {

 "inflation": [
   {"risk":"Central banks may raise interest rates","severity":0.9},
   {"risk":"Bond yields may increase","severity":0.8},
   {"risk":"Equity markets may face volatility","severity":0.6}
 ],

 "geopolitics": [
   {"risk":"Energy prices may rise","severity":0.8},
   {"risk":"Supply chains may be disrupted","severity":0.7},
   {"risk":"Global market volatility may increase","severity":0.6}
 ],

 "energy": [
   {"risk":"Transportation costs may increase","severity":0.7},
   {"risk":"Inflation pressures may rise","severity":0.8},
   {"risk":"Airline and logistics stocks may decline","severity":0.6}
 ],

 "growth": [
   {"risk":"Recession risk may increase","severity":0.8},
   {"risk":"Equity markets may decline","severity":0.7},
   {"risk":"Central banks may consider easing","severity":0.5}
 ],

 "interest_rates": [
   {"risk":"Borrowing costs may increase","severity":0.8},
   {"risk":"Housing market activity may slow","severity":0.6},
   {"risk":"Bond market volatility may increase","severity":0.7}
 ]
}

def detect_macro_direction(text):

    text = text.lower()

    for word in POSITIVE_WORDS:
        if word in text:
            return "up"

    for word in NEGATIVE_WORDS:
        if word in text:
            return "down"

    return "neutral"
def generate_risk_implications(theme, direction):

    if theme == "inflation":

        if direction == "up":
            return [
                {"risk":"Central banks may raise interest rates","severity":0.9},
                {"risk":"Bond yields may increase","severity":0.8},
                {"risk":"Equity markets may face volatility","severity":0.6}
            ]

        if direction == "down":
            return [
                {"risk":"Central banks may consider rate cuts","severity":0.9},
                {"risk":"Bond yields may fall","severity":0.8},
                {"risk":"Equity markets may rally","severity":0.6}
            ]


    if theme == "interest_rates":

        if direction == "up":
            return [
                {"risk":"Borrowing costs may increase","severity":0.9},
                {"risk":"Housing markets may slow","severity":0.7},
                {"risk":"Equity valuations may decline","severity":0.6}
            ]

        if direction == "down":
            return [
                {"risk":"Credit growth may increase","severity":0.8},
                {"risk":"Housing markets may recover","severity":0.6},
                {"risk":"Equities may rally","severity":0.7}
            ]


    if theme == "geopolitics":

        return [
            {"risk":"Energy prices may become volatile","severity":0.8},
            {"risk":"Global trade disruptions possible","severity":0.7},
            {"risk":"Market volatility may increase","severity":0.6}
        ]


    if theme == "energy":

        if direction == "up":
            return [
                {"risk":"Inflation pressures may rise","severity":0.8},
                {"risk":"Airline and logistics costs may increase","severity":0.7},
                {"risk":"Consumer spending may decline","severity":0.6}
            ]

        if direction == "down":
            return [
                {"risk":"Inflation pressures may ease","severity":0.7},
                {"risk":"Transportation costs may fall","severity":0.6},
                {"risk":"Consumer demand may improve","severity":0.5}
            ]


    if theme == "growth":

        if direction == "down":
            return [
                {"risk":"Recession risk may increase","severity":0.9},
                {"risk":"Equity markets may decline","severity":0.7},
                {"risk":"Central banks may ease policy","severity":0.6}
            ]

        if direction == "up":
            return [
                {"risk":"Corporate earnings may improve","severity":0.7},
                {"risk":"Equity markets may rally","severity":0.8},
                {"risk":"Interest rates may rise","severity":0.5}
            ]


    if theme == "supply_chain":

        return [
            {"risk":"Manufacturing disruptions possible","severity":0.8},
            {"risk":"Shipping costs may increase","severity":0.7},
            {"risk":"Inflation pressures may rise","severity":0.6}
        ]


    if theme == "currency":

        return [
            {"risk":"Exchange rate volatility may increase","severity":0.7},
            {"risk":"Import/export prices may fluctuate","severity":0.6},
            {"risk":"Foreign investment flows may change","severity":0.5}
        ]


    return [
        {"risk":"No major systemic risks detected","severity":0.1}
    ]