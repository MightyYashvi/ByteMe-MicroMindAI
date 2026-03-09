from pydantic import BaseModel

class NewsInput(BaseModel):
    headline: str
    summary: str

class ScoreResponse(BaseModel):
    theme: str
    heat_index: float
    disruption_score: float