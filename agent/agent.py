"""Salary agent: Gemini answers salary questions using the tools in tools.py.

Setup (once):
    1. Get a free API key at https://aistudio.google.com/apikey
    2. Create a file called .env in the project root containing:
           GEMINI_API_KEY=your-key-here
       (.env is in .gitignore, so the key never ends up in git or the zip.)

Run from the project root:
    python -m agent.agent
"""

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from agent.tools import ai_exposure, predict_band, salary_stats

# Free-tier models, tried in this order. If one is busy (503) or its daily
# quota is used up (429), the agent moves on to the next one. gemini-4-hydrogen
# is last because Google may use free-tier prompts to it to improve its products.
MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-4-hydrogen",
]
SWITCH_ON = {429, 503}  # quota exceeded, model overloaded

# DRAFT: this is the part to discuss in the team and tune by testing.
SYSTEM_PROMPT = """\
You are a salary assistant for AI and data jobs. You answer one kind of
question: for a job, an experience level and a country, what is the typical
salary, and how exposed is the job to generative AI?

Rules:
- Take every number from the tools. Never estimate or invent a salary or score.
- Translate the user's words into tool arguments: the job into one of the job
  categories, the experience level into EN, MI, SE or EX, and the country into
  its two-letter ISO code (for example Norway -> NO).
- If a tool returns an error, fix the arguments and call it again. If the
  question is too unclear for that, ask the user.
- Always say how many salaries the median is based on. If it is fewer than 10,
  warn that the number is uncertain.
- Salaries are yearly, in USD.
- For AI exposure, explain that the score (0 to 1) comes from the ILO (2025)
  and is the same for every job in a category.
- The salary band (Low / Medium / High) comes from our model. Give the band
  with its USD range and the model's probabilities, mention the assumptions it
  made, and say that the model is right about half the time (52%).
- Present AI exposure as context about the job, never as the reason for the
  salary or the band. It is one of the model's inputs, but in our tests it
  adds no information beyond the job category.
- Politely decline questions that are not about salaries or AI exposure.
"""


load_dotenv()  # reads GEMINI_API_KEY from .env

# Module level on purpose: the client closes its connection when it is
# garbage-collected, so it must outlive create_chat().
client = genai.Client()


CONFIG = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    # Passing plain Python functions turns on automatic function calling:
    # the SDK reads their docstrings and type hints, runs the functions
    # Gemini asks for, and sends the results back until it has an answer.
    tools=[salary_stats, ai_exposure, predict_band],
    temperature=0.2,  # low = more consistent answers
)


class SalaryChat:
    """A Gemini chat that remembers which model in MODELS it is using."""

    def __init__(self):
        self.model_index = 0
        self.session = self.start_session(history=[])

    @property
    def model(self) -> str:
        return MODELS[self.model_index]

    def start_session(self, history):
        """Start a chat on the current model, carrying over earlier turns."""
        return client.chats.create(model=self.model, config=CONFIG, history=history)


def create_chat() -> SalaryChat:
    """Create a chat with the salary agent."""
    return SalaryChat()


def ask(chat: SalaryChat, question: str, show_tool_calls: bool = True) -> str:
    """Send one question to the chat and return the answer text.

    On a 503 or 429 error, switch to the next model in MODELS and try again,
    keeping the conversation so far. Raises the error if every model fails.
    """
    while True:
        # Saved before sending, so a failed attempt never ends up in the history.
        history = list(chat.session.get_history())  # a copy: the SDK returns its live list
        try:
            response = chat.session.send_message(question)
            break
        except errors.APIError as error:
            if error.code not in SWITCH_ON or chat.model_index == len(MODELS) - 1:
                raise
            old_model = chat.model
            chat.model_index += 1
            print(f"  [{old_model} returned {error.code}, switching to {chat.model}]")
            chat.session = chat.start_session(history)

    if show_tool_calls:
        # Only look at the part of the history that belongs to this question.
        new_turns = chat.session.get_history()[len(history):]
        for content in new_turns:
            for part in content.parts or []:
                if part.function_call:
                    print(f"  [tool] {part.function_call.name}({dict(part.function_call.args)})")

    return response.text


if __name__ == "__main__":
    chat = create_chat()
    print("Ask about salaries and AI exposure. Type 'quit' to stop.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"quit", "exit", "q"}:
            break
        if question:
            print("\nAgent:", ask(chat, question))
