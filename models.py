from pydantic import BaseModel
from typing import Dict, List

class NewsInput(BaseModel):
    headline: str
    summary: str

class ScoreResponse(BaseModel):
    theme: str
    direction: str
    heat_index: float
    disruption_score: float
    alert_level: str
    risk_implications: List[Dict[str, float]]
    sentiment: Dict[str, float]