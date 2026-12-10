
import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "").strip()
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
