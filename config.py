import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# OpenAI / LLM Config
LOCAL_OPENAI_BASE_URL = os.getenv("LOCAL_OPENAI_BASE_URL")
LOCAL_OPENAI_API_KEY = os.getenv("LOCAL_OPENAI_API_KEY")
QWEN_MODEL_NAME = os.getenv("QWEN_MODEL_NAME")

# TTS Config
TTS_API_URL = "http://127.0.0.1:9880"
REF_AUDIO_PATH = "my_voice.wav" # Ensure file exists in root dir
REF_TEXT = "Let's look at this equation carefully, and I will explain the solution to you step by step."
REF_LANG = "en"

# Path Config
ASSETS_DIR = "assets"
DATA_DIR = "data"