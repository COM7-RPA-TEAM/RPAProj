# D365 F&O — Invoice → PDF RPA Bot

อ่านรายการ Invoice จากไฟล์ Excel → Filter หาใน D365 F&O (Invoice journal) →
View Invoice Form → Export เป็น PDF ลงเครื่องอัตโนมัติ (วนทีละใบ)

สร้างบนสถาปัตยกรรม OOP เดิม โดยสืบทอดจาก `BasePlaywrightBot` (ใช้ login/MFA, browser ร่วมกับ PO bot)

## โครงสร้างไฟล์
- `d365_automation/invoice_bot.py` — คลาส `D365InvoiceBot` (flow หลัก)
- `d365_automation/base_bot.py` — base + login Microsoft SSO + **จำ session (storage_state)** + เลือก browser channel
- `d365_automation/excel_reader.py` — อ่าน Excel
- `rpa_invoice_bot.py` — ตัวรันแบบ command line (อ่าน config จาก `.env`)
- `invoice_bot_ui.py` — **หน้าจอ Desktop (Tkinter)** สำหรับผู้ใช้ทั่วไป
- `run_invoice_ui.bat` — เปิด UI จาก source
- `build_invoice_ui.spec` / `build_invoice_ui.bat` — build เป็น `dist/InvoiceBot.exe`
- `Source/invoice_data.xlsx` — ไฟล์ข้อมูลนำเข้า (ต้องมีคอลัมน์ `InvoiceNumber`)

## โหมดใช้งาน
มี 2 ทางเลือก:

### A) Desktop UI (แนะนำสำหรับผู้ใช้ทั่วไป)
เปิดด้วย `run_invoice_ui.bat` หรือ `python invoice_bot_ui.py` — มีหน้าจอให้:
- ใส่ **D365 URL** ได้เอง (flexible)
- เลือกแหล่ง Invoice: **นำเข้าไฟล์ Excel** หรือ **พิมพ์เลขที่เอง** (บรรทัดละ 1 เลข)
- เลือก **โฟลเดอร์ปลายทาง** สำหรับเก็บ PDF
- ตัวเลือกขั้นสูง: Menu item, View option, เบราว์เซอร์ (Edge/Chrome/Chromium), Headless, จำ session
- ปุ่ม Run/Stop + แถบความคืบหน้า + log สด
- จำค่าที่ใช้ล่าสุดไว้ใน `invoice_ui_settings.json` (ไม่บันทึกรหัสผ่าน)

**Build เป็น .exe:** รัน `build_invoice_ui.bat` → ได้ `dist/InvoiceBot.exe`
นำ `InvoiceBot.exe` ไปวางเครื่องไหนก็ได้ที่มี **Microsoft Edge** (ค่าปริยายใช้ Edge ในเครื่อง
จึงไม่ต้องติดตั้ง Playwright browser) — ไฟล์ `auth_state.json`/`invoice_ui_settings.json`
จะถูกสร้างข้างๆ ตัว .exe

> ⚠️ **ใน .exe เลือกเบราว์เซอร์ได้เฉพาะ "Microsoft Edge" หรือ "Google Chrome"**
> (ใช้เบราว์เซอร์ที่ติดตั้งในเครื่อง) — ตัวเลือก "Chromium (Playwright)" จะใช้ไม่ได้
> เพราะ .exe ไม่ได้ฝัง browser ของ Playwright ไว้ (เพื่อลดขนาดไฟล์)
>
> ตรวจสุขภาพ .exe ได้ด้วย:  `InvoiceBot.exe --selftest`  → ดูผลใน `selftest_result.txt`

### B) Command line (`rpa_invoice_bot.py`)
อ่านค่าทั้งหมดจาก `.env` เหมาะกับการตั้ง schedule/อัตโนมัติ

## การใช้งาน
1. เตรียม `Source/invoice_data.xlsx` ให้มีคอลัมน์ `InvoiceNumber` (เช่น `SI24000001`)
2. ตรวจ `.env` ให้มี `D365_URL`, `USER_EMAIL`, `USER_PASSWORD`
3. รัน:
   ```powershell
   .\.venv\Scripts\python.exe rpa_invoice_bot.py
   ```
4. ครั้งแรกต้องยืนยัน MFA ในหน้าต่างเบราว์เซอร์ จากนั้น session จะถูกบันทึกไว้
   ที่ `auth_state.json` ทำให้รอบถัดไป **ข้าม login/MFA** อัตโนมัติ
5. ไฟล์ PDF ออกที่ `Downloads/Invoices/Invoice_<เลขที่>.pdf`

## ค่าปรับแต่ง (ตั้งใน `.env` — มีค่าปริยายให้แล้ว)
| ตัวแปร | ค่าปริยาย | ความหมาย |
|--------|-----------|----------|
| `D365_COMPANY` | `gi` | บริษัท (cmp) |
| `INVOICE_MENU_ITEM` | `CustInvoiceJournal` | Menu item ของ List page |
| `INVOICE_COLUMN` | `InvoiceNumber` | คอลัมน์เลขที่ Invoice ใน Excel |
| `FILTER_FIELD` | `Invoice` | คอลัมน์ในตารางที่ใช้ Quick Filter |
| `DOWNLOAD_DIR` | `Downloads/Invoices` | โฟลเดอร์เก็บ PDF |
| `INVOICE_EXCEL` | `Source/invoice_data.xlsx` | ไฟล์ข้อมูลนำเข้า |
| `AUTH_STATE` | `auth_state.json` | ไฟล์เก็บ session (ตั้ง `""` เพื่อปิด, ต้อง login ทุกครั้ง) |
| `DEBUG` | `1` | `1` = เก็บ screenshot/HTML ที่ `Downloads/Invoices/_debug` |

> ตัวเลือกเอกสารที่ View (`view_option`) ค่าปริยายคือ `"Invoice/Receipt (GI)"`
> หากต้องการรูปแบบอื่น (เช่น `Invoice (GI)`, `Original preview`) แก้ที่ constructor ของ `D365InvoiceBot`

## ขั้นตอนการทำงาน (flow ที่ verify แล้วกับ UAT)
1. อ่าน `InvoiceNumber` ทั้งหมดจาก Excel
2. Login (หรือใช้ session เดิม)
3. เปิด List page: `?cmp=gi&mi=CustInvoiceJournal`
4. แต่ละใบ:
   - Quick Filter (`QuickFilter_Input`) ด้วยเลขที่ Invoice → กด Enter
   - เลือกแถวจากกริด (cell `CustInvoiceJour_InvoiceNum_Grid`)
   - Action Pane แท็บ **Invoice** → ปุ่ม **View** → เลือก **Invoice/Receipt (GI)**
   - รอ dialog "Processing operation - Show invoice" จน generate เสร็จ
   - ใน SSRS HTML Report Viewer กดปุ่ม **Export → PDF**
   - ดักไฟล์ผ่าน `context.on("download")` → บันทึกเป็น `Invoice_<เลขที่>.pdf`
   - กลับหน้า List เพื่อทำใบถัดไป
5. สรุปผลสำเร็จ/ล้มเหลว

## หมายเหตุทางเทคนิค
- D365 render grid cell เป็น `<input>` ดังนั้น `get_by_text` หาไม่เจอ ต้องจับด้วย
  control name + อ่าน attribute `value` (ดู `_row_exists`)
- รับไฟล์ด้วย event listener `context.on("download")` แทน `expect_download`
  เพื่อเลี่ยง race กับ dialog "Processing operation" และรองรับทั้งกรณีดาวน์โหลดตรง/แท็บใหม่
