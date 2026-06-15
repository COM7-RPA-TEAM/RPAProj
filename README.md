# RPAProj — D365 F&O Automation Bots

Monorepo ของบอท RPA (Python + Playwright) สำหรับงานบน **Dynamics 365 Finance & Operations**
แต่ละบอท = 1 โฟลเดอร์ แยกอิสระ และใช้ **ไลบรารีกลาง `d365_automation/`** ร่วมกัน

> ✅ **invoice_bot** พร้อมใช้งาน (verify กับ UAT แล้ว) · 🚧 **po_bot** ยังเป็น WIP

## 📂 โครงสร้างโปรเจกต์
```
RPAProj/
├─ README.md
├─ requirements.txt          # dependency กลาง
├─ .gitignore
├─ d365_automation/          # 📚 ไลบรารีกลาง (ใช้ร่วมทุกบอท)
│   ├─ base_bot.py           #    BasePlaywrightBot — เปิดเบราว์เซอร์, login SSO, จำ session
│   └─ excel_reader.py       #    ExcelReader — อ่านไฟล์ Excel
│
├─ invoice_bot/              # ✅ บอทดาวน์โหลด Invoice เป็น PDF
│   ├─ bot.py                #    D365InvoiceBot (flow หลัก)
│   ├─ run.py                #    รันแบบ command line
│   ├─ ui.py                 #    หน้าจอ Desktop (Tkinter)
│   ├─ build.spec / build.bat / run_ui.bat
│   ├─ Source/               #    ไฟล์ข้อมูลตัวอย่าง
│   ├─ docs/                 #    คู่มือผู้ใช้ + สคริปต์สร้างคู่มือ
│   └─ README.md
│
├─ po_bot/                   # 🚧 บอทสร้าง Purchase Order (WIP — ยังไม่ verify)
│   ├─ bot.py / run.py / Source/ / README.md
│
└─ _template_bot/            # 📄 แม่แบบสำหรับสร้างบอทใหม่
```

## 🚀 เริ่มต้น (ครั้งแรก)
```powershell
# จาก repo root
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium   # หรือใช้ Edge/Chrome ในเครื่อง
# สร้างไฟล์ .env (ดู invoice_bot/README.md)
```

## 🤖 บอทที่มี

| บอท | สถานะ | คำอธิบาย | เอกสาร |
|-----|:----:|----------|--------|
| **invoice_bot** | ✅ พร้อมใช้ | อ่านเลขที่ Invoice (Excel/พิมพ์เอง) → ดาวน์โหลดใบกำกับภาษีเป็น PDF · มี UI + .exe | [invoice_bot/README.md](invoice_bot/README.md) |
| **po_bot** | 🚧 WIP | สร้าง Purchase Order — ยังไม่ได้ verify กับ UAT | [po_bot/README.md](po_bot/README.md) |

## ➕ เพิ่มบอทใหม่
1. คัดลอกโฟลเดอร์ `_template_bot/` แล้วตั้งชื่อใหม่ (เช่น `journal_bot/`)
2. แก้ `bot.py` (สืบทอด `BasePlaywrightBot` จากไลบรารีกลาง) และ `run.py`
3. แต่ละบอทมี `Source/`, `README.md`, และ (ถ้าต้องการ) `ui.py` / `build.spec` ของตัวเอง
4. ทุก entry point ใส่ bootstrap path ให้ import ไลบรารีกลางได้ (ดูตัวอย่างใน `_template_bot/run.py`)

## 🔑 หลักการที่ใช้ร่วมกัน
- **Login + จำ session:** `BasePlaywrightBot` เก็บ cookie ไว้ที่ `auth_state.json` (ต่อบอท) → ข้าม MFA รอบถัดไป
- **เบราว์เซอร์:** เลือก channel ได้ (`msedge`/`chrome`/chromium) — .exe ใช้ Edge ในเครื่องจึงไม่ต้อง bundle browser
- **ความปลอดภัย:** `.env`, `auth_state.json`, ไฟล์ PDF เอกสารจริง ถูก `.gitignore` ไว้ทั้งหมด
