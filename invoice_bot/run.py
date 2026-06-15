"""ตัวรัน Invoice Bot แบบ command line (อ่าน config จาก .env ที่ repo root)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))      # .../invoice_bot
ROOT = os.path.dirname(HERE)                            # repo root (มี d365_automation/)
sys.path.insert(0, ROOT)

from dotenv import load_dotenv
from bot import D365InvoiceBot

# ตั้งค่า encoding ของ stdout ให้เป็น UTF-8 (กัน sys.stdout=None ใน .exe windowed)
try:
    if sys.stdout is not None and sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

# โหลด .env จาก repo root (ถ้ามี) ไม่งั้นใช้ของ cwd
load_dotenv(os.path.join(ROOT, ".env"))

if __name__ == "__main__":
    D365_URL = os.getenv("D365_URL")
    USER_EMAIL = os.getenv("USER_EMAIL")
    USER_PASSWORD = os.getenv("USER_PASSWORD")

    # ----- ค่าปรับแต่งได้ (อ่านจาก .env ถ้ามี ไม่งั้นใช้ค่าปริยายอิงโฟลเดอร์บอท) -----
    D365_COMPANY = os.getenv("D365_COMPANY", "gi")
    INVOICE_MENU_ITEM = os.getenv("INVOICE_MENU_ITEM", "CustInvoiceJournal")
    INVOICE_COLUMN = os.getenv("INVOICE_COLUMN", "InvoiceNumber")
    FILTER_FIELD = os.getenv("FILTER_FIELD", "Invoice")
    DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR", os.path.join(HERE, "Downloads", "Invoices"))
    excel_file = os.getenv("INVOICE_EXCEL", os.path.join(HERE, "Source", "invoice_data.xlsx"))
    AUTH_STATE = os.getenv("AUTH_STATE", os.path.join(HERE, "auth_state.json"))

    if not all([D365_URL, USER_EMAIL, USER_PASSWORD]):
        print("❌ Error: ไม่สามารถดึงค่าคอนฟิกจากไฟล์ .env ได้ครบถ้วน "
              "(ต้องมี D365_URL, USER_EMAIL, USER_PASSWORD)")
    else:
        bot = D365InvoiceBot(
            base_url=D365_URL,
            email=USER_EMAIL,
            password=USER_PASSWORD,
            company=D365_COMPANY,
            menu_item=INVOICE_MENU_ITEM,
            invoice_column=INVOICE_COLUMN,
            filter_field=FILTER_FIELD,
            download_dir=DOWNLOAD_DIR,
            slow_mo=1000,
            headless=False,  # เปิดหน้าต่างจริงเพื่อรองรับ MFA
            debug=os.getenv("DEBUG", "1") == "1",
            auth_state_path=AUTH_STATE,
        )
        # อ่าน Excel -> Filter Invoice -> View -> Download PDF
        bot.run_flow(excel_file)
