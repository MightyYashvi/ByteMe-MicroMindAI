from transformers import pipeline

class SentimentAnalyzer:
    def __init__(self):
        self.sentiment_pipeline = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment")

    def analyze_sentiment(self, text: str) -> dict:
        """
        Analyzes the sentiment of the given text.
        Returns a dictionary with the sentiment label and score.
        """
        result = self.sentiment_pipeline(text)
        return result[0]
