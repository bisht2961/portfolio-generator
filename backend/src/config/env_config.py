import os
from dotenv import load_dotenv
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL  = os.getenv("GROQ_MODEL")
GROQ_MODEL_SMALL  = os.getenv("GROQ_MODEL_SMALL")
GROQ_CREATIVE_MODEL  = os.getenv("GROQ_CREATIVE_MODEL")