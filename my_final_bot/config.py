import os
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("BOT_TOKEN")
API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL")