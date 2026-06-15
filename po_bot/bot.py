import os
import sys
import time
import pandas as pd
from playwright.sync_api import expect
from d365_automation.base_bot import BasePlaywrightBot
from d365_automation.excel_reader import ExcelReader

# ตั้งค่า encoding ของ stdout ให้เป็น UTF-8 (กัน sys.stdout=None ใน .exe windowed)
try:
    if sys.stdout is not None and sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

class D365PurchaseOrderBot(BasePlaywrightBot):
    """
    คลาสบอท RPA สำหรับสร้างเอกสาร Purchase Order (PO) ใน Dynamics 365 F&O
    """
    def __init__(self, base_url, email, password, company="COM7", slow_mo=1000, headless=False):
        super().__init__(base_url, email, password, slow_mo, headless)
        self.company = company

    def scrape_next_po_id(self):
        """
        สแกนตาราง All Purchase Orders เพื่อหาเลขที่ PO ล่าสุดและคำนวณเลขถัดไป
        แก้ปัญหาระบบ UAT ที่เปิด Manual PO Numbering ไว้
        """
        print("🔍 กำลังสแกนหาเลขที่ PO ล่าสุดจากตาราง...")
        try:
            # ค้นหาค่าเลขที่ PO จากแถวแรกๆ ในกริดตาราง
            po_inputs = self.page.locator("input[name='PurchTable_PurchId']").all()
            po_numbers = []
            for inp in po_inputs[:10]: # เช็ค 10 ตัวแรก
                try:
                    val = inp.input_value()
                    if val and val.strip().startswith("RPO"):
                        po_numbers.append(val.strip())
                except Exception:
                    continue
            
            if not po_numbers:
                # กรณีเช็คจาก input ไม่พบ ให้ลองดึงข้อความดิบจาก span/td
                cells = self.page.locator("span, a, td").all()
                for c in cells[:150]:
                    try:
                        text = c.inner_text().strip()
                        if text.startswith("RPO") and len(text) >= 10:
                            po_numbers.append(text)
                    except Exception:
                        continue
            
            if po_numbers:
                # กรองให้เฉพาะเลขที่ขึ้นต้นด้วย RPO26 และตามด้วยตัวเลข
                import re
                valid_pos = []
                for p in po_numbers:
                    m = re.match(r"(RPO26)(\d+)", p)
                    if m:
                        valid_pos.append(p)
                
                if valid_pos:
                    max_po = max(valid_pos)
                    print(f"📊 เลขที่ PO ล่าสุดที่พบในตารางคือ: {max_po}")
                    
                    # ทำการแยกตัวอักษรและตัวเลขเพื่อบวกค่าขึ้น 1 เช่น RPO26000008 -> RPO26000009
                    match = re.match(r"(RPO26)(\d+)", max_po)
                    prefix = match.group(1)
                    num_str = match.group(2)
                    next_num = int(num_str) + 1
                    next_po = f"{prefix}{str(next_num).zfill(len(num_str))}"
                    print(f"✨ คำนวณเลขที่ PO ถัดไปสำเร็จ: {next_po}")
                    return next_po
        except Exception as e:
            print(f"⚠️ ไม่สามารถดึงเลข PO ล่าสุดได้: {e}")
        
        # หากคำนวณไม่ได้เลย ให้ใช้เลขที่สร้างขึ้นจาก Timestamp เพื่อป้องกันการชนกัน
        fallback_po = f"RPO26{int(time.time() * 10) % 1000000:06d}"
        print(f"⚠️ ใช้เลขสำรองแบบสุ่ม (เนื่องจากแสกนไม่พบ): {fallback_po}")
        return fallback_po

    def create_po_header(self, vendor_account):
        """
        สร้าง Purchase Order Header ในหน้า All Purchase Orders โดยทำการเปิด Dialog, กรอกรหัสผู้ขาย และกดยืนยัน
        """
        print(f"📝 เริ่มสร้าง Purchase Order Header สำหรับ Vendor: {vendor_account}")
        try:
            # 0. ตรวจสอบว่า page ยังเปิดอยู่ (ป้องกัน D365 redirect/close หลัง login)
            self._refresh_active_page()

            # 1. เข้าหน้า All Purchase Orders ด้วย URL ลิงก์ตรง
            po_list_url = f"{self.base_url.split('?')[0]}?cmp={self.company}&mi=PurchTableListPage"
            print(f"🌐 กำลังเปิดหน้า All Purchase Orders: {po_list_url}")
            self.page.goto(po_list_url, timeout=60000)
            self.page.wait_for_load_state("networkidle")
            self.page.wait_for_timeout(3000)

            # สแกนหาเลข PO ถัดไปไว้ล่วงหน้าก่อนกดสร้างใหม่
            next_po_id = self.scrape_next_po_id()

            # 2. คลิกปุ่ม New เพื่อสร้าง PO ใหม่
            btn_new = self.page.locator("button[name='SystemDefinedNewButton']")
            expect(btn_new).to_be_visible(timeout=30000)
            btn_new.click()
            print("✨ คลิกปุ่ม New แล้ว")

            # 3. ระบุหน้าต่าง "Create purchase order" เพื่อความเสถียร
            print("⏳ กำลังรอเปิดหน้าต่าง Create purchase order Dialog...")
            dialog = self.page.locator("div[role='dialog']").filter(has_text="Create purchase order").first
            expect(dialog).to_be_visible(timeout=30000)
            print("🔍 ตรวจพบ Dialog 'Create purchase order' สำเร็จ!")

            # 4. ค้นหาช่องป้อนข้อมูล Vendor Account ใน Dialog
            vendor_input = None
            selectors_to_try = [
                "input[name='PurchTable_OrderAccount']",
                "input[name='VendAccount']",
                "input[name*='VendAccount']",
                "input[aria-label*='Vendor account']",
                "[role='combobox'][aria-label*='Vendor account']",
                "[role='combobox'][aria-label*='Vendor']",
                "input[aria-label*='ผู้ขาย']",
                "[role='combobox']"
            ]
            
            for sel in selectors_to_try:
                try:
                    loc = dialog.locator(sel).first
                    if loc.is_visible(timeout=2000):
                        print(f"🎯 เจอช่องกรอก Vendor ด้วย Selector: {sel}")
                        vendor_input = loc
                        break
                except Exception:
                    continue
            
            if vendor_input is None:
                print("❌ ไม่พบช่องกรอก Vendor ด้วย Selector พื้นฐาน! ลองใช้ Selector ตัวแรกที่เป็น combobox ใน Dialog")
                vendor_input = dialog.locator("[role='combobox']").first
            
            expect(vendor_input).to_be_visible(timeout=10000)
            expect(vendor_input).to_be_enabled(timeout=10000)
            
            print(f"✍️ กำลังกรอกรหัสผู้ขาย (Vendor): {vendor_account}")
            vendor_input.clear()
            vendor_input.focus()
            vendor_input.press_sequentially(vendor_account, delay=100)
            vendor_input.press("Tab") 
            self.page.wait_for_timeout(2000)

            # 5. ตรวจสอบว่าหน้าต่าง Dialog บังคับป้อนเลขที่ PO เองหรือไม่
            po_id_input = dialog.locator("input[name='PurchTable_PurchId'], input[name*='PurchId']").first
            try:
                if po_id_input.is_visible(timeout=2000) and po_id_input.is_enabled():
                    print(f"✍️ หน้าต่าง Dialog เปิด Manual PO ID: กำลังกรอกเลขที่ {next_po_id} อัตโนมัติ...")
                    po_id_input.clear()
                    po_id_input.focus()
                    po_id_input.press_sequentially(next_po_id, delay=50)
                    po_id_input.press("Tab")
                    self.page.wait_for_timeout(1000)
            except Exception as e:
                print(f"👉 ข้ามการป้อนเลข PO ID ใน Dialog (ระบบอาจใช้ Auto-numbering สำเร็จ): {e}")

            # 6. กดยืนยันเพื่อสร้าง PO Header
            btn_ok = dialog.locator("button[name='OkButton'], button[id*='OkButton'], button:has-text('OK'), button[id*='ok']").first
            expect(btn_ok).to_be_enabled(timeout=15000)
            btn_ok.click()
            print("💾 คลิกปุ่ม OK เพื่อสร้าง PO Header แล้ว")
            
            # 7. รอเปลี่ยนไปยังหน้า Details และดึงเลขเอกสาร PO ที่สร้างขึ้น
            print("⏳ กำลังรอระบบโหลดหน้า Details ของ Purchase Order...")
            self.page.wait_for_timeout(6000)
            
            po_id_header = self.page.locator("input[name='PurchTable_PurchId']").first
            expect(po_id_header).to_be_visible(timeout=30000)
            po_number = po_id_header.input_value()
            print(f"✅ สร้าง PO Header สำเร็จ! 🆔 เลขที่เอกสาร: {po_number}\n")
            return po_number

        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในขั้นตอนสร้าง PO Header: {str(e)}")
            return None

    def add_po_line(self, item_number, quantity, unit_price):
        """
        เพิ่มรายการสินค้าลงในตาราง PO Lines และบันทึกข้อมูล
        """
        print(f"📦 กำลังเพิ่มรายการสินค้า: {item_number} | จำนวน: {quantity} | ราคาหน่วยละ: {unit_price}")
        try:
            # 1. รอให้หน้าจอพร้อมและมีปุ่ม Save ปรากฏ
            btn_save = self.page.locator("button[name='SystemDefinedSaveButton']").first
            expect(btn_save).to_be_visible(timeout=30000)

            # 2. ตรวจสอบปุ่ม Add Line เพื่อเปิดแถวป้อนข้อมูลแถวใหม่
            btn_add_line = self.page.locator("button[name='PurchLine_AddLine']").first
            if btn_add_line.is_visible():
                btn_add_line.click()
                self.page.wait_for_timeout(2000)

            # 3. ค้นหาช่องป้อนรหัสสินค้า (Item ID) ของแถวล่าสุดที่เพิ่งสร้าง
            item_input = self.page.locator("input[name='ItemId']").last
            expect(item_input).to_be_visible(timeout=15000)
            item_input.click()
            item_input.press_sequentially(str(item_number), delay=100)
            item_input.press("Tab")
            
            print(f"⏳ รอระบบดึงรายละเอียดสินค้า: {item_number}...")
            self.page.wait_for_timeout(4000) # รอระบบดึงข้อมูลชื่อหน่วยและรายละเอียดสินค้าอัตโนมัติ

            # 4. ค้นหาช่องป้อนจำนวน (Quantity)
            qty_input = self.page.locator("input[name='PurchQty']").last
            expect(qty_input).to_be_visible(timeout=10000)
            qty_input.click()
            qty_input.fill(str(quantity))
            qty_input.press("Tab")
            self.page.wait_for_timeout(1000)

            # 5. ค้นหาช่องป้อนราคาต่อหน่วย (UnitPrice / PurchPrice)
            price_input = self.page.locator("input[name='PurchPrice']").last
            expect(price_input).to_be_visible(timeout=10000)
            price_input.click()
            price_input.fill(str(unit_price))
            price_input.press("Tab")
            self.page.wait_for_timeout(1000)

            # 6. กดบันทึกข้อมูลสินค้าลงตาราง
            print("💾 กำลังบันทึกข้อมูลรายการสินค้า (Save)...")
            btn_save.click()
            self.page.wait_for_load_state("networkidle")
            self.page.wait_for_timeout(3000)
            
            print(f"✅ บันทึกรายการ {item_number} ลงใน PO สำเร็จ!\n")
            print("-" * 30)
            return True

        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการเพิ่มรายการสินค้า {item_number}: {str(e)}")
            return False

    def run_flow(self, excel_file):
        """
        ทำงานครบวงจร: อ่าน Excel -> ล็อกอิน -> วนซ้ำสร้าง PO ตามรายชื่อคู่ค้า (Vendor) ในไฟล์
        """
        print("=== เริ่มการรันระบบ PO Creation Bot (OOP Architecture) ===")
        
        # 1. อ่านและแยกแยะข้อมูล Excel
        records = ExcelReader.read_data(excel_file)
        if not records:
            print("⚠️ ดึงข้อมูลล้มเหลว หรือไฟล์ข้อมูลว่างเปล่า หยุดการทำงาน")
            return
            
        df = pd.DataFrame(records)
        grouped = df.groupby('VendorAccount')

        # 2. เริ่มกระบวนการล็อกอินเข้าสู่ระบบ
        login_success = self.login_microsoft()
        if not login_success:
            print("❌ ไม่สามารถล็อกอินระบบได้ สิ้นสุดการทำงาน")
            self.close()
            return

        # 3. จัดกลุ่มการป้อนข้อมูลแยกตาม Vendor
        for vendor_account, group in grouped:
            try:
                print(f"\n🌟 เริ่มสร้าง PO สำหรับ Vendor: {vendor_account} (รวม {len(group)} รายการ)")
                
                # สร้าง PO Header ครั้งเดียว ได้เลขที่ PO คืนกลับมา
                po_number = self.create_po_header(vendor_account)
                
                if po_number:
                    # เพิ่มสินค้าทีละบรรทัดลงในเลขที่ PO เดียวกัน
                    for idx, row in group.iterrows():
                        self.add_po_line(row['ItemNumber'], row['Quantity'], row['UnitPrice'])
                    print(f"🎉 สร้างเอกสาร PO เลขที่ {po_number} สำเร็จเสร็จสมบูรณ์!\n")
                else:
                    print(f"⚠️ ไม่สามารถสร้าง Header ได้สำหรับ Vendor: {vendor_account} ข้ามกลุ่มการบันทึกรายการนี้")
                    
            except Exception as e:
                print(f"❌ เกิดความผิดพลาดขึ้นในการประมวลผล Vendor {vendor_account}: {e}")

        # 4. สิ้นสุดการทำงานทั้งหมด ปิดบอทอย่างปลอดภัย
        print("\n🎉 บอทได้ทำการประมวลผลข้อมูลครบตามไฟล์เรียบร้อยแล้ว!")
        print("🔌 บอทจะทำการปิดเบราว์เซอร์ลงอัตโนมัติภายใน 10 วินาที...")
        time.sleep(10)
        self.close()
