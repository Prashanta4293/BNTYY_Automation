
import os
from dotenv import load_dotenv

load_dotenv()

ADMIN_LOGIN_URL = os.getenv("ADMIN_LOGIN_URL", "").strip()
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "").strip()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "").strip()
ADMIN_CAPTCHA = os.getenv("ADMIN_CAPTCHA", "").strip()

DISTRICT_USERNAME = os.getenv("DISTRICT_USERNAME", "").strip()
DISTRICT_PASSWORD = os.getenv("DISTRICT_PASSWORD", "").strip()
DISTRICT_CAPTCHA = os.getenv("DISTRICT_CAPTCHA", "").strip()