"""แม่แบบตัวรันบอทใหม่ (command line)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)          # repo root — ให้ import d365_automation ได้
sys.path.insert(0, ROOT)

from dotenv import load_dotenv
from bot import MyNewBot              # เปลี่ยนชื่อคลาสตามบอทของคุณ

load_dotenv(os.path.join(ROOT, ".env"))

if __name__ == "__main__":
    D365_URL = os.getenv("D365_URL")
    USER_EMAIL = os.getenv("USER_EMAIL")
    USER_PASSWORD = os.getenv("USER_PASSWORD")
    D365_COMPANY = os.getenv("D365_COMPANY", "gi")

    if not all([D365_URL, USER_EMAIL, USER_PASSWORD]):
        print("❌ ต้องมี D365_URL, USER_EMAIL, USER_PASSWORD ใน .env")
    else:
        bot = MyNewBot(
            base_url=D365_URL,
            email=USER_EMAIL,
            password=USER_PASSWORD,
            company=D365_COMPANY,
            headless=False,
            auth_state_path=os.path.join(HERE, "auth_state.json"),
            channel="msedge",
        )
        bot.run_flow()
