"""ตัวรัน PO Bot แบบ command line  (🚧 WIP — ยังไม่ได้ verify กับ UAT)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))      # .../po_bot
ROOT = os.path.dirname(HERE)                            # repo root (มี d365_automation/)
sys.path.insert(0, ROOT)

from dotenv import load_dotenv
from bot import D365PurchaseOrderBot

# ตั้งค่า encoding ของ stdout ให้เป็น UTF-8 (กัน sys.stdout=None ใน .exe windowed)
try:
    if sys.stdout is not None and sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

load_dotenv(os.path.join(ROOT, ".env"))

if __name__ == "__main__":
    D365_URL = os.getenv("D365_URL")
    USER_EMAIL = os.getenv("USER_EMAIL")
    USER_PASSWORD = os.getenv("USER_PASSWORD")
    D365_COMPANY = os.getenv("D365_COMPANY", "COM7")
    excel_file = os.path.join(HERE, "Source", "po_data.xlsx")

    if not all([D365_URL, USER_EMAIL, USER_PASSWORD, D365_COMPANY]):
        print("❌ Error: ไม่สามารถดึงค่าคอนฟิกจากไฟล์ .env ได้ครบถ้วน กรุณาตรวจสอบข้อมูลใน .env")
    else:
        bot = D365PurchaseOrderBot(
            base_url=D365_URL,
            email=USER_EMAIL,
            password=USER_PASSWORD,
            company=D365_COMPANY,
            slow_mo=1000,
            headless=False,
        )
        bot.run_flow(excel_file)
