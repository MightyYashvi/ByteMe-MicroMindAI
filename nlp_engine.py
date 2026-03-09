from google import genai
import os
from pydantic import BaseModel, Field
from typing import List, Union
import json
import time

# The genai.Client() automatically looks for the GEMINI_API_KEY environment variable.
# If you need to use a different key, you can pass it as an argument:
# client = genai.Client(api_key="YOUR_API_KEY")
client = genai.Client()

class RiskImplication(BaseModel):
    risk: str
    severity: float

class AgentArgument(BaseModel):
    agent_name: str
    argument: Union[str, List[RiskImplication]]

class AgentDebate(BaseModel):
    debate: List[AgentArgument]

def generate_agent_debate(news_headline: str, news_summary: str) -> AgentDebate:
    """
    Generates a debate between three AI agents (Bull, Bear, and Risk Manager)
    based on a news headline and summary.
    """
    prompt = f"""
    Based on the following news headline and summary, generate a debate between three AI agents: a Bull, a Bear, and a Risk Manager.

    Headline: {news_headline}
    Summary: {news_summary}

    The output should be a JSON object that conforms to the following Pydantic models.
    For the Bull and Bear agents, the 'argument' field should be a string.
    For the Risk Manager agent, the 'argument' field should be a list of risk-implication objects.

    class RiskImplication(BaseModel):
        risk: str
        severity: float

    class AgentArgument(BaseModel):
        agent_name: str
        argument: Union[str, List[RiskImplication]]

    class AgentDebate(BaseModel):
        debate: List[AgentArgument]

    Example for the Risk Manager:
    {{
        "agent_name": "Risk Manager",
        "argument": [
            {{"risk": "Energy prices may become volatile", "severity": 0.8}},
            {{"risk": "Global trade disruptions possible", "severity": 0.7}}
        ]
    }}

    Provide the JSON object directly.
    """

    primary_model = "gemini-flash-latest"
    fallback_model = "gemini-2.0-flash"
    current_model = primary_model

    for attempt in range(2): # Try primary and then fallback model
        try:
            response = client.models.generate_content(
                model=current_model,
                contents=[prompt]
            )
            break # If successful, break out of the loop
        except genai.errors.ClientError as e:
            if e.status_code == 429 or (e.status_code >= 500 and e.status_code < 600):
                print(f"Model '{current_model}' is under high demand or unavailable (Status: {e.status_code}). Attempting fallback...")
                current_model = fallback_model
                time.sleep(2) # Wait a bit before retrying with fallback
            else:
                raise e # Re-raise other ClientErrors immediately
        except Exception as e:
            raise e # Re-raise any other unexpected exceptions

    # If the loop finishes and response is not set, it means both attempts failed
    if 'response' not in locals():
        print(f"Failed to get a response from both {primary_model} and {fallback_model}.")
        return AgentDebate(
            debate=[
                AgentArgument(agent_name="System", argument="Could not generate debate due to model unavailability."),
                AgentArgument(agent_name="Error", argument="Both primary and fallback models failed to respond."),
            ]
        )

    # Clean the response to extract only the JSON part
    cleaned_response = response.text.strip().replace("```json", "").replace("```", "").strip()

    try:
        # Parse the JSON response
        debate_data = json.loads(cleaned_response)

        # Validate with Pydantic
        agent_debate = AgentDebate.model_validate(debate_data)

        return agent_debate

    except (json.JSONDecodeError, ValueError) as e:
        print(f"Error parsing JSON from model response: {e}")
        # Fallback to a safe default or re-raise the exception
        # For now, returning a default error message in the debate
        return AgentDebate(
            debate=[
                AgentArgument(agent_name="System", argument="Could not parse the debate from the model's response."),
                AgentArgument(agent_name="Error", argument=str(e)),
            ]
        )
