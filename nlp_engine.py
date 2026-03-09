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

class MacroEvent(BaseModel):
    location: str = Field(description="The geographical location of the event (e.g., USA, China, Europe, Middle East)")
    event: str = Field(description="A brief description of the macro event (e.g., inflation shock, oil conflict)")
    chain_reaction: List[str] = Field(description="A sequence of resulting macro effects (e.g., ['CPI Beats', 'Fed Holds', 'USD Strengthens'])", default_factory=list)

class AgentArgument(BaseModel):
    agent_name: str
    argument: Union[str, List[RiskImplication]]

class AgentDebate(BaseModel):
    debate: List[AgentArgument]
    global_macro_events: List[MacroEvent] = Field(description="Key global macro events identified from the news, with location, event description, and their macro chain reaction")


def generate_agent_debate(news_headline: str, news_summary: str) -> AgentDebate:
    """
    Generates a debate between three AI agents (Bull, Bear, and Risk Manager)
    based on a news headline and summary, and identifies global macro events with chain reactions.
    """
    prompt = f"""
    Based on the following news headline and summary, generate a debate between three AI agents: a Bull, a Bear, and a Risk Manager.
    Additionally, identify key global macro events related to the news, including their geographical location and a macro chain reaction they trigger.

    Headline: {news_headline}
    Summary: {news_summary}

    The output should be a JSON object that conforms to the following Pydantic models.
    For the Bull and Bear agents, the 'argument' field should be a string.
    For the Risk Manager agent, the 'argument' field should be a list of risk-implication objects.

    class RiskImplication(BaseModel):
        risk: str
        severity: float

    class MacroEvent(BaseModel):
        location: str = Field(description="The geographical location of the event (e.g., USA, China, Europe, Middle East)")
        event: str = Field(description="A brief description of the macro event (e.g., inflation shock, oil conflict)")
        chain_reaction: List[str] = Field(description="A sequence of resulting macro effects triggered by this event")

    class AgentArgument(BaseModel):
        agent_name: str
        argument: Union[str, List[RiskImplication]]

    class AgentDebate(BaseModel):
        debate: List[AgentArgument]
        global_macro_events: List[MacroEvent]

    Example for Global Macro Events:
    "global_macro_events": [
        {{
            "location": "USA", 
            "event": "inflation shock",
            "chain_reaction": ["CPI Beats", "Fed Holds", "USD Strengthens", "EM FX Drops"]
        }},
        {{
            "location": "Middle East", 
            "event": "oil conflict",
            "chain_reaction": ["Supply Tightens", "Oil Prices Spike", "Inflation Rises", "Global Slowdown"]
        }},
        {{
            "location": "China", 
            "event": "manufacturing slowdown",
            "chain_reaction": ["PMI Drops", "Demand Weakens", "Commodities Slump", "Global Growth Slows"]
        }},
        {{
            "location": "Europe", 
            "event": "rate cuts",
            "chain_reaction": ["ECB Dovish", "Euro Weakens", "Bond Yields Fall", "Equity Rally"]
        }}
    ]

    Provide the JSON object directly.
    """

    primary_model = "models/gemini-2.5-flash"
    fallback_model = "models/gemini-2.0-flash"
    current_model = primary_model

    for attempt in range(2): # Try primary and then fallback model
        try:
            print(f"Calling Gemini ({current_model})...")
            response = client.models.generate_content(
                model=current_model,
                contents=[prompt]
            )
            print(f"Gemini response received.")
            break # If successful, break out of the loop
        except genai.errors.ClientError as e:
            if e.code == 429 or e.code == 404 or (e.code >= 500 and e.code < 600):
                print(f"Model '{current_model}' failed (Code: {e.code}). Attempting fallback...")
                current_model = fallback_model
                time.sleep(2) # Wait a bit before retrying with fallback
            else:
                raise e # Re-raise other ClientErrors immediately
        except Exception as e:
            raise e # Re-raise any other unexpected exceptions

    # ... (no change to response logic)

    # Clean the response to extract only the JSON part
    print(f"Raw Response: {response.text[:100]}...") # Debug log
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
            ],
            global_macro_events=[] # Default empty list for events
        )
