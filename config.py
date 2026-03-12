import os

EMAIL = os.environ["ALTEA_EMAIL"]
PASSWORD = os.environ["ALTEA_PASSWORD"]

COMMUNITY_ID = os.environ.get("ALTEA_COMMUNITY_ID", "com_6ETcyzRKh3aCzpjKKhdT")
CALENDAR_GROUP = os.environ.get("ALTEA_CALENDAR_GROUP", "Pickleball")

BASE_URL = "https://myaltea.app"
