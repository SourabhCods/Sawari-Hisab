import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# Initialize the Groq client once globally
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
