import os
from dotenv import load_dotenv
from anthropic import Anthropic


load_dotenv()


API_KEY = os.getenv("ANTHROPIC_API_KEY")
if not API_KEY:
    raise RuntimeError("Missing ANTHROPIC_API_KEY!")

client = Anthropic(api_key=API_KEY)

MODEL_NAME = "claude-opus-4-6"
