THEMES = {
    "inflation": ["inflation", "cpi", "ppi", "prices", "core inflation"],
    "interest_rates": ["rate hike", "rate cut", "fed", "ecb", "boe", "interest rates"],
    "geopolitics": ["war", "sanctions", "conflict", "military", "tensions"],
    "energy": ["oil", "gas", "opec", "crude"],
    "growth": ["gdp", "recession", "slowdown", "growth"],
    "supply_chain": ["shipping", "logistics", "ports", "freight"],
    "currency": ["usd", "dollar", "yen", "euro", "fx"]
}

def classify_theme(text: str):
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