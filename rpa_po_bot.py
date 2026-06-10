import os
import sys
from dotenv import load_dotenv
from d365_automation import D365PurchaseOrderBot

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
    D365_COMPANY = os.getenv("D365_COMPANY", "COM7")
    excel_file = "Source/po_data.xlsx"

    if not all([D365_URL, USER_EMAIL, USER_PASSWORD, D365_COMPANY]):
        print("❌ Error: ไม่สามารถดึงค่าคอนฟิกจากไฟล์ .env ได้ครบถ้วน กรุณาตรวจสอบข้อมูลใน .env")
    else:
        # สร้างอินสแตนซ์ของบอท PO ด้วยการเขียนโครงสร้างแบบ OOP 
        # ใช้ slow_mo=1000 และ headless=False (เปิดหน้าต่างเบราว์เซอร์จริง) เพื่อรักษาระบบป้องกันสแปมและรองรับ MFA
        bot = D365PurchaseOrderBot(
            base_url=D365_URL,
            email=USER_EMAIL,
            password=USER_PASSWORD,
            company=D365_COMPANY,
            slow_mo=1000,
            headless=False
        )
        
        # รันโปรเซสสร้าง Purchase Order แบบอัตโนมัติจนจบกระบวนการ
        bot.run_flow(excel_file)