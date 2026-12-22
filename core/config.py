
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str | None = os.getenv("BOT_TOKEN")

CHANNEL_ID = int(os.getenv("CHANNEL_ID"))

DATABASE_PATH = "users.db"

# Invitation link expiration in hours
INVITE_EXPIRY_HOURS = 48
