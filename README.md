# RPAProj — D365 F&O Automation Bots

ชุดบอท RPA (Python + Playwright) สำหรับงานบน **Dynamics 365 Finance & Operations**
แกนกลางคือแพ็กเกจ **`d365_automation/`** ที่จัดการ login Microsoft SSO, จำ session,
และเปิดเบราว์เซอร์ — ให้บอทแต่ละตัวสืบทอดไปใช้ต่อ

> **สถานะปัจจุบัน:** ✅ Invoice → PDF Bot พร้อมใช้งาน (verify กับ UAT แล้ว) ·
> 🚧 PO Bot ยังเป็น WIP (ดู[ส่วนท้าย](#-ส่วนที่ยังไม่พร้อมใช้งาน-wip))

---

## 📦 แพ็กเกจหลัก `d365_automation/`

| ไฟล์ | สถานะ | หน้าที่ |
|------|:----:|---------|
| `base_bot.py` | ✅ | `BasePlaywrightBot` — เปิดเบราว์เซอร์, login Microsoft SSO, **จำ session (storage_state) ข้าม MFA**, เลือก browser channel (Edge/Chrome/Chromium) |
| `invoice_bot.py` | ✅ | `D365InvoiceBot` — flow ดาวน์โหลด Invoice เป็น PDF (ตัวหลักของโปรเจกต์) |
| `excel_reader.py` | ✅ | `ExcelReader` — อ่านรายการจากไฟล์ Excel |
| `po_bot.py` | 🚧 | `D365PurchaseOrderBot` — สร้าง Purchase Order (**ยังไม่พร้อมใช้** ดูท้ายไฟล์) |

---

## ✅ Invoice → PDF Bot (พร้อมใช้งาน)

อ่านรายการ Invoice (จากไฟล์ Excel หรือพิมพ์เอง) → Filter ใน D365 (Invoice journal) →
View Invoice Form → Export เป็น PDF ลงเครื่องอัตโนมัติ ทำได้ทีละหลายใบในครั้งเดียว

### ไฟล์ที่เกี่ยวข้อง
- `invoice_bot_ui.py` — **หน้าจอ Desktop (Tkinter)** สำหรับผู้ใช้ทั่วไป
- `rpa_invoice_bot.py` — ตัวรันแบบ command line (อ่าน config จาก `.env`)
- `run_invoice_ui.bat` — เปิด UI จาก source
- `build_invoice_ui.spec` / `build_invoice_ui.bat` — build เป็น `dist/InvoiceBot.exe`
- `Source/invoice_data.xlsx` — ไฟล์ข้อมูลตัวอย่าง (ต้องมีคอลัมน์ `InvoiceNumber`)
- `InvoiceBot_UserGuide_TH.pdf` — คู่มือผู้ใช้ (ภาษาไทย, มี screenshot)

### เริ่มต้นใช้งาน (Setup สำหรับรันจาก source)
```powershell
# 1) สร้าง virtual env + ติดตั้ง dependency
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install playwright pandas openpyxl python-dotenv
.\.venv\Scripts\python.exe -m playwright install chromium   # หรือใช้ Edge/Chrome ในเครื่อง

# 2) สร้างไฟล์ .env (ดูหัวข้อ "ค่าปรับแต่ง")
# 3) รัน
.\.venv\Scripts\python.exe rpa_invoice_bot.py     # โหมด command line
# หรือ
run_invoice_ui.bat                                 # โหมดหน้าจอ
```

### โหมดใช้งาน

**A) Desktop UI (แนะนำสำหรับผู้ใช้ทั่วไป)** — เปิดด้วย `run_invoice_ui.bat` หรือ `python invoice_bot_ui.py`
- ใส่ **D365 URL** ได้เอง (flexible — สลับ UAT/Production)
- เลือกแหล่ง Invoice: **นำเข้าไฟล์ Excel** หรือ **พิมพ์เลขที่เอง** (บรรทัดละ 1 เลข)
- เลือก **โฟลเดอร์ปลายทาง** สำหรับเก็บ PDF
- ตัวเลือกขั้นสูง: Menu item, View option, เบราว์เซอร์, Headless, จำ session
- ปุ่ม Run/Stop + แถบความคืบหน้า + log สด · จำค่าล่าสุดใน `invoice_ui_settings.json` (ไม่บันทึกรหัสผ่าน)

**Build เป็น .exe:** รัน `build_invoice_ui.bat` → ได้ `dist/InvoiceBot.exe`
นำไปวางเครื่องไหนก็ได้ที่มี **Microsoft Edge** (ไม่ต้องติดตั้ง Playwright browser)

> ⚠️ ใน .exe เลือกเบราว์เซอร์ได้เฉพาะ **Microsoft Edge** หรือ **Google Chrome** เท่านั้น
> (ใช้เบราว์เซอร์ในเครื่อง) — ตัวเลือก "Chromium (Playwright)" ใช้ไม่ได้เพราะไม่ได้ฝัง browser ไว้
> · ตรวจสุขภาพด้วย `InvoiceBot.exe --selftest` → ดูผลใน `selftest_result.txt`

**B) Command line (`rpa_invoice_bot.py`)** — อ่านค่าจาก `.env` เหมาะกับการตั้ง schedule/อัตโนมัติ
1. เตรียม `Source/invoice_data.xlsx` ให้มีคอลัมน์ `InvoiceNumber` (เช่น `SI24000001`)
2. ตรวจ `.env` ให้มี `D365_URL`, `USER_EMAIL`, `USER_PASSWORD`
3. รัน `.\.venv\Scripts\python.exe rpa_invoice_bot.py`
4. ครั้งแรกยืนยัน MFA ในเบราว์เซอร์ → session ถูกบันทึกที่ `auth_state.json` รอบถัดไปข้าม login/MFA
5. ไฟล์ PDF ออกที่ `Downloads/Invoices/Invoice_<เลขที่>.pdf`

### ค่าปรับแต่ง (`.env` — มีค่าปริยายให้แล้ว)
| ตัวแปร | ค่าปริยาย | ความหมาย |
|--------|-----------|----------|
| `D365_URL` | — | URL ของ D365 (จำเป็น) |
| `USER_EMAIL` / `USER_PASSWORD` | — | บัญชีเข้า D365 (จำเป็น) |
| `D365_COMPANY` | `gi` | บริษัท (cmp) |
| `INVOICE_MENU_ITEM` | `CustInvoiceJournal` | Menu item ของ List page |
| `INVOICE_COLUMN` | `InvoiceNumber` | คอลัมน์เลขที่ Invoice ใน Excel |
| `FILTER_FIELD` | `Invoice` | คอลัมน์ในตารางที่ใช้ Quick Filter |
| `DOWNLOAD_DIR` | `Downloads/Invoices` | โฟลเดอร์เก็บ PDF |
| `INVOICE_EXCEL` | `Source/invoice_data.xlsx` | ไฟล์ข้อมูลนำเข้า |
| `AUTH_STATE` | `auth_state.json` | ไฟล์เก็บ session (ตั้ง `""` เพื่อปิด) |
| `DEBUG` | `1` | `1` = เก็บ screenshot/HTML ที่ `Downloads/Invoices/_debug` |

> View option ค่าปริยายคือ `"Invoice/Receipt (GI)"` — เปลี่ยนได้ที่ UI หรือ constructor ของ `D365InvoiceBot`

### ขั้นตอนการทำงาน (flow ที่ verify แล้วกับ UAT)
1. อ่าน `InvoiceNumber` ทั้งหมด → Login (หรือใช้ session เดิม)
2. เปิด List page: `?cmp=gi&mi=CustInvoiceJournal`
3. แต่ละใบ:
   - Quick Filter (`QuickFilter_Input`) ด้วยเลขที่ Invoice → Enter
   - เลือกแถวจากกริด (cell `CustInvoiceJour_InvoiceNum_Grid`)
   - Action Pane แท็บ **Invoice** → ปุ่ม **View** → เลือก **Invoice/Receipt (GI)**
   - รอ dialog "Processing operation" จน generate เสร็จ
   - ใน SSRS HTML Report Viewer กด **Export → PDF** → ดักไฟล์ด้วย `context.on("download")`
   - กลับหน้า List ทำใบถัดไป
4. สรุปผลสำเร็จ/ล้มเหลว

### หมายเหตุทางเทคนิค
- D365 render grid cell เป็น `<input>` ดังนั้น `get_by_text` หาไม่เจอ — ต้องจับด้วย control name + อ่าน attribute `value` (ดู `_row_exists`)
- รับไฟล์ด้วย event listener `context.on("download")` แทน `expect_download` เพื่อเลี่ยง race กับ dialog "Processing operation"
- โหมด Headless **ใช้กับขั้น Export ไม่ได้** (SSRS viewer render ไม่ครบ) — ต้องเปิดหน้าต่างเบราว์เซอร์

---

## 🚧 ส่วนที่ยังไม่พร้อมใช้งาน (WIP)

| ไฟล์ | สถานะ | หมายเหตุ |
|------|:----:|----------|
| `d365_automation/po_bot.py` (`D365PurchaseOrderBot`) | 🚧 ยังไม่พร้อม | สร้าง Purchase Order ใน D365 — **ยังไม่ได้ verify กับ UAT** selector อาจไม่ตรง/ใช้งานไม่ได้ |
| `rpa_po_bot.py` | 🚧 ยังไม่พร้อม | ตัวรัน PO bot ข้างต้น |
| `Source/po_data.xlsx` | — | ข้อมูลตัวอย่างของ PO bot |

> โค้ดส่วนนี้ยังคงไว้เป็นฐานสำหรับพัฒนาต่อ แต่ **ยังไม่แนะนำให้ใช้งานจริง**
> หากจะนำมาใช้ ต้องทดสอบและปรับ selector กับ D365 จริงก่อน (เหมือนที่ทำกับ Invoice bot)
