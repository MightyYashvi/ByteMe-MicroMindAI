from google import genai
import os

# The genai.Client() automatically looks for the GEMINI_API_KEY environment variable.
client = genai.Client()

print("Available models:")
for model in client.models.list():
    if "generateContent" in model.supported_actions:
        print(model.name)
