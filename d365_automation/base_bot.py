import os
import sys
import time
from playwright.sync_api import sync_playwright, expect

# ตั้งค่า encoding ของ stdout ให้เป็น UTF-8 เพื่อป้องกัน UnicodeEncodeError ใน Windows
# หมายเหตุ: ใน .exe แบบ windowed (no console) sys.stdout เป็น None จึงต้องกันไว้
try:
    if sys.stdout is not None and sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

class BasePlaywrightBot:
    """
    คลาสพื้นฐานสำหรับการทำงาน RPA ด้วย Playwright บน Dynamics 365 F&O
    สามารถนำไปสืบทอด (Inherit) เพื่อสร้างบอทประเภทอื่นๆ เช่น PR Bot, Journal Bot, Sales Order Bot ได้
    """
    def __init__(self, base_url, email, password, slow_mo=1000, headless=False,
                 auth_state_path=None, channel=None):
        self.base_url = base_url
        self.email = email
        self.password = password
        self.slow_mo = slow_mo
        self.headless = headless
        # ไฟล์เก็บ session (cookies/localStorage) เพื่อข้าม login/MFA ในรอบถัดไป
        self.auth_state_path = auth_state_path
        # channel ของเบราว์เซอร์: None = chromium ที่ Playwright ติดตั้ง,
        # "msedge"/"chrome" = ใช้เบราว์เซอร์ที่ติดตั้งในเครื่อง (เหมาะกับการ build เป็น .exe)
        self.channel = channel

        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def _is_logged_in(self):
        """
        เดาว่าล็อกอินอยู่แล้วหรือไม่ — ต้อง "ไม่อยู่" หน้า login ของ Microsoft
        (เช็คทั้ง URL และช่อง email/password เพราะตอน session หมดอายุบางส่วน
        Microsoft จะข้ามไปหน้า password เลย ซึ่งไม่มีช่อง email)
        """
        try:
            self.page.wait_for_timeout(3000)
            url = (self.page.url or "").lower()
            if any(s in url for s in ("login.microsoftonline.com", "login.live.com")):
                return False
            for sel in ("input[type='email']", "input[type='password']"):
                try:
                    loc = self.page.locator(sel).first
                    if loc.count() > 0 and loc.is_visible():
                        return False
                except Exception:
                    continue
            return True
        except Exception:
            return True

    def _save_auth_state(self):
        """บันทึก session ปัจจุบันลงไฟล์ (ถ้ากำหนด auth_state_path ไว้)"""
        if not self.auth_state_path or not self.context:
            return
        try:
            self.context.storage_state(path=self.auth_state_path)
            print(f"💾 บันทึก session ไว้ที่: {self.auth_state_path} (รอบถัดไปจะข้าม login)")
        except Exception as e:
            print(f"⚠️ บันทึก session ไม่สำเร็จ: {e}")

    def _try_login_with_saved_state(self):
        """
        ลองใช้ session ที่บันทึกไว้เพื่อข้าม login/MFA
        คืนค่า True ถ้าเข้าระบบได้เลยโดยไม่ต้องกรอกรหัส
        """
        if not (self.auth_state_path and os.path.exists(self.auth_state_path)):
            return False
        try:
            print(f"🍪 พบ session เดิม กำลังลองใช้เพื่อข้าม login: {self.auth_state_path}")
            self.context = self.browser.new_context(storage_state=self.auth_state_path)
            self.page = self.context.new_page()
            self.page.goto(self.base_url, timeout=60000)
            self.page.wait_for_load_state("networkidle", timeout=60000)
            if self._is_logged_in():
                self._refresh_active_page()
                print("✅ ใช้ session เดิมเข้าระบบสำเร็จ — ข้าม login/MFA\n")
                return True
            print("👉 session เดิมหมดอายุ ต้อง login ใหม่")
            self.context.close()
        except Exception as e:
            print(f"⚠️ ใช้ session เดิมไม่สำเร็จ ({e}) — จะ login ตามปกติ")
            try:
                if self.context:
                    self.context.close()
            except Exception:
                pass
        return False

    def start(self):
        """เริ่มต้นเปิดเบราว์เซอร์ Playwright"""
        print("🚀 กำลังเตรียมเปิดเบราว์เซอร์...")
        self.playwright = sync_playwright().start()
        launch_kwargs = {"headless": self.headless, "slow_mo": self.slow_mo}
        if self.channel:
            launch_kwargs["channel"] = self.channel
        try:
            self.browser = self.playwright.chromium.launch(**launch_kwargs)
        except Exception as e:
            # ถ้า channel ที่ขอไม่มีในเครื่อง ให้ fallback ไปใช้ chromium ของ Playwright
            if self.channel:
                print(f"⚠️ เปิดเบราว์เซอร์ channel '{self.channel}' ไม่ได้ ({e}) "
                      f"— fallback เป็น chromium")
                self.browser = self.playwright.chromium.launch(
                    headless=self.headless, slow_mo=self.slow_mo
                )
            else:
                raise
        return self

    def _refresh_active_page(self):
        """
        ตรวจสอบว่า self.page ยังใช้งานได้อยู่หรือไม่
        ถ้าไม่ ให้ดึง page ล่าสุดจาก context หรือสร้างใหม่
        """
        if self.context is None:
            print("⚠️ ไม่มี browser context! กำลังสร้างใหม่...")
            self.context = self.browser.new_context()
            self.page = self.context.new_page()
            return

        # ตรวจสอบว่า page ปัจจุบันยังเปิดอยู่
        try:
            self.page.title()  # ถ้า page ถูกปิดไปแล้ว จะ throw error
            return  # page ยังใช้งานได้
        except Exception:
            pass

        # page เดิมถูกปิดแล้ว → ลองหา page อื่นที่ยังเปิดอยู่ใน context
        pages = self.context.pages
        if pages:
            self.page = pages[-1]  # ใช้ page ล่าสุดที่ยังเปิดอยู่
            print(f"🔄 เปลี่ยนไปใช้ page ที่ยังเปิดอยู่ (มี {len(pages)} pages ใน context)")
        else:
            # ไม่มี page เหลือเลย → สร้างใหม่
            print("⚠️ ไม่มี page เหลืออยู่ใน context กำลังสร้าง page ใหม่...")
            self.page = self.context.new_page()

    def login_microsoft(self, max_retries=3):
        """
        ล็อกอินเข้าสู่ระบบ Microsoft Single Sign-On ของ D365 F&O แบบทนทาน (Robust Login with Retry)
        """
        if not self.browser:
            self.start()

        # 0. ลองใช้ session เดิมก่อน (ถ้ามี) เพื่อข้าม login/MFA
        if self._try_login_with_saved_state():
            return True

        for attempt in range(1, max_retries + 1):
            print(f"\n🔄 เริ่มกระบวนการ Login (พยายามครั้งที่ {attempt}/{max_retries})")
            self.context = self.browser.new_context()
            self.page = self.context.new_page()

            try:
                print(f"🌐 กำลังเข้าสู่เว็บไซต์: {self.base_url}")
                self.page.goto(self.base_url, timeout=60000)

                # 1. เช็คและกรอก Email
                email_input = self.page.locator("input[type='email']")
                print("⏳ กำลังรอช่องกรอก Email...")
                expect(email_input).to_be_visible(timeout=30000)
                expect(email_input).to_be_enabled(timeout=10000)

                print("🔑 กำลังพิมพ์ Email...")
                email_input.clear()
                email_input.press_sequentially(self.email, delay=50)

                btn_next = self.page.locator("input[type='submit']")
                expect(btn_next).to_be_visible(timeout=10000)
                btn_next.click()

                # 2. เช็คและกรอก Password
                pwd_input = self.page.locator("input[type='password']")
                print("⏳ กำลังรอระบบสลับหน้าต่างไปยังช่องกรอก Password...")
                expect(pwd_input).to_be_visible(timeout=30000)
                expect(pwd_input).to_be_enabled(timeout=10000)

                print("🔑 กำลังพิมพ์ Password...")
                pwd_input.clear()
                pwd_input.press_sequentially(self.password, delay=50)

                btn_sign_in = self.page.locator("input[type='submit']")
                expect(btn_sign_in).to_be_visible(timeout=10000)
                btn_sign_in.click()

                # 3. จัดการหน้าจอ "Stay signed in?" (ถ้าปรากฏ)
                print("⏳ รอตรวจสอบหน้าจอ Stay signed in...")
                try:
                    btn_yes = self.page.locator("input[id='idSIButton9']")
                    expect(btn_yes).to_be_visible(timeout=10000)
                    btn_yes.click()
                except Exception:
                    print("👉 ไม่มีหน้า Stay signed in ไปต่อได้เลย")

                # 4. รอโหลดหน้า Dashboard
                print("⏳ กำลังรอระบบโหลดหน้า Dashboard ของ D365 F&O...")
                self.page.wait_for_load_state("networkidle", timeout=60000)
                self.page.wait_for_timeout(5000)

                # 5. ตรวจสอบว่า D365 เปิด tab ใหม่หรือ redirect หรือไม่
                #    ถ้า page เดิมถูกปิด ให้ดึง page ล่าสุดจาก context
                self._refresh_active_page()
                print(f"📄 Active page URL: {self.page.url}")

                print("✅ Login สำเร็จ! ระบบพร้อมทำงานแล้ว\n")
                self._save_auth_state()
                return True

            except Exception as e:
                print(f"❌ พบปัญหาในการ Login ครั้งที่ {attempt}: {str(e)}")
                if self.context:
                    self.context.close()
                if attempt == max_retries:
                    print("🚨 พยายามล็อกอินครบตามจำนวนครั้งที่กำหนดแล้ว ยกเลิกการทำงาน")
                    return False
                time.sleep(5)
        return False

    def close(self):
        """ปิดการใช้งานทรัพยากรเบราว์เซอร์และคืนค่าความจำ"""
        print("🔌 กำลังปิดการเชื่อมต่อบอท...")
        try:
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            print("👋 ปิดระบบสำเร็จ บ๊ายบาย")
        except Exception as e:
            print(f"⚠️ เกิดข้อผิดพลาดขณะปิดเบราว์เซอร์: {e}")
