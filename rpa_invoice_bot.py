import os
import sys
from dotenv import load_dotenv
from d365_automation import D365InvoiceBot

# ตั้งค่า encoding ของ stdout ให้เป็น UTF-8 เพื่อป้องกัน UnicodeEncodeError ใน Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# โหลดข้อมูลจากไฟล์ .env
load_dotenv()

if __name__ == "__main__":
    D365_URL = os.getenv("D365_URL")
    USER_EMAIL = os.getenv("USER_EMAIL")
    USER_PASSWORD = os.getenv("USER_PASSWORD")

    # ----- ค่าปรับแต่งได้ (อ่านจาก .env ถ้ามี ไม่งั้นใช้ค่าปริยาย) -----
    D365_COMPANY = os.getenv("D365_COMPANY", "gi")
    # Menu item ของ List page; ค่าปริยาย = posted customer/sales invoice journal
    INVOICE_MENU_ITEM = os.getenv("INVOICE_MENU_ITEM", "CustInvoiceJournal")
    INVOICE_COLUMN = os.getenv("INVOICE_COLUMN", "InvoiceNumber")
    FILTER_FIELD = os.getenv("FILTER_FIELD", "Invoice")
    DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR", "Downloads/Invoices")
    excel_file = os.getenv("INVOICE_EXCEL", "Source/invoice_data.xlsx")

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
            debug=os.getenv("DEBUG", "1") == "1",  # เก็บ screenshot/HTML ไว้วิเคราะห์
            # จำ session ไว้เพื่อข้าม MFA ในรอบถัดไป (ตั้ง AUTH_STATE="" เพื่อปิด)
            auth_state_path=os.getenv("AUTH_STATE", "auth_state.json"),
        )

        # รันกระบวนการ: อ่าน Excel -> Filter Invoice -> View -> Download PDF
        bot.run_flow(excel_file)
