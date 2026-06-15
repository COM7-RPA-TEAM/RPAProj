# _template_bot — แม่แบบสำหรับสร้างบอทใหม่ 📄

ใช้เป็นจุดเริ่มต้นเวลาจะเพิ่มบอท RPA ตัวใหม่ในโปรเจกต์นี้

## วิธีใช้
1. **คัดลอกทั้งโฟลเดอร์** `_template_bot/` ไปตั้งชื่อใหม่ เช่น `journal_bot/`
2. แก้ `bot.py` — เปลี่ยนชื่อคลาส `MyNewBot` และเขียน `run_flow()` ตามงาน
   (ใช้ `self.page` ของ Playwright ทำงานบนหน้า D365)
3. แก้ `run.py` — เปลี่ยน `from bot import MyNewBot` ให้ตรงชื่อคลาสใหม่
4. เพิ่มโฟลเดอร์ย่อยตามต้องการ เช่น `Source/` (ไฟล์ข้อมูล), `docs/`, หรือ `ui.py`
5. (ถ้าต้องการ .exe) คัดลอก `build.spec` / `build.bat` จาก `invoice_bot/` มาปรับ

## หลักสำคัญ
- บอทสืบทอด `BasePlaywrightBot` จากไลบรารีกลาง → ได้ login/MFA, จำ session, เลือกเบราว์เซอร์ ฟรี
- ทุก entry point (`run.py`/`ui.py`) ต้องมี **bootstrap path** เพื่อให้ import `d365_automation` ได้:
  ```python
  import os, sys
  sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
  ```
- เก็บ `.env` ไว้ที่ **repo root** (ใช้ร่วมกันทุกบอท)
