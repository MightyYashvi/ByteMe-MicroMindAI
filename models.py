from pydantic import BaseModel
from typing import Dict, List, Union, Optional

class MacroEvent(BaseModel):
    location: str
    event: str
    chain_reaction: List[str] = []

class RiskImplication(BaseModel):
    risk: str
    severity: float

class NewsInput(BaseModel):
    headline: str
    summary: str

class ScoreResponse(BaseModel):
    theme: str
    direction: str
    heat_index: float
    disruption_score: float
    alert_level: str
    risk_implications: Union[List[RiskImplication], List[Dict[str, float]]]
    sentiment: Dict[str, float]
    global_macro_events: Optional[List[MacroEvent]] = None