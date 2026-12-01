"""List the Gemini models your API key can use for text generation.

Run from the project root:
    python -m agent.list_models
"""

from agent.agent import client

for model in client.models.list():
    if "generateContent" in (model.supported_actions or []):
        print(model.name)
