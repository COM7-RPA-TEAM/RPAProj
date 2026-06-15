"""
แม่แบบคลาสบอทใหม่ — สืบทอดไลบรารีกลาง BasePlaywrightBot
(คัดลอกโฟลเดอร์ _template_bot/ ไปตั้งชื่อใหม่ แล้วแก้ไฟล์นี้ตามงาน)
"""
import sys

from d365_automation.base_bot import BasePlaywrightBot
from d365_automation.excel_reader import ExcelReader  # ลบได้ถ้าไม่ต้องอ่าน Excel

# กัน sys.stdout=None ใน .exe windowed
try:
    if sys.stdout is not None and sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


class MyNewBot(BasePlaywrightBot):
    """อธิบายว่าบอทนี้ทำอะไร"""

    def __init__(self, base_url, email, password, company="gi",
                 slow_mo=1000, headless=False, auth_state_path=None, channel=None):
        super().__init__(base_url, email, password, slow_mo, headless,
                         auth_state_path=auth_state_path, channel=channel)
        self.company = company

    def run_flow(self, excel_file=None):
        print("=== เริ่มการทำงานของบอท (แม่แบบ) ===")
        # 1) Login (หรือใช้ session เดิม)
        if not self.login_microsoft():
            print("❌ login ไม่สำเร็จ")
            self.close()
            return

        # 2) TODO: เขียน flow ของบอทที่นี่
        #    ใช้ self.page (Playwright Page) ทำงานบนหน้า D365
        #    เปิดหน้าด้วย deep link เช่น:
        #    url = f"{self.base_url.split('?')[0]}?cmp={self.company}&mi=<MenuItem>"
        #    self.page.goto(url)

        # 3) ปิดเบราว์เซอร์
        self.close()
