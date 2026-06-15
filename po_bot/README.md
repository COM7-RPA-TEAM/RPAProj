# po_bot — D365 Purchase Order  🚧 WIP

บอทสร้างเอกสาร **Purchase Order (PO)** ใน D365 F&O จากไฟล์ Excel

> ⚠️ **สถานะ: ยังไม่พร้อมใช้งานจริง**
> โค้ดยังไม่ได้ verify กับ D365 UAT — selector / flow อาจไม่ตรงและใช้งานไม่ได้
> เก็บไว้เป็นฐานสำหรับพัฒนาต่อ ต้องทดสอบและปรับ selector กับระบบจริงก่อน
> (เหมือนกระบวนการที่ทำกับ `invoice_bot`)

## ไฟล์ในโฟลเดอร์นี้
| ไฟล์ | หน้าที่ |
|------|---------|
| `bot.py` | คลาส `D365PurchaseOrderBot` (สืบทอด `BasePlaywrightBot`) |
| `run.py` | ตัวรันแบบ command line |
| `Source/po_data.xlsx` | ข้อมูลตัวอย่าง (คอลัมน์ `VendorAccount`, `ItemNumber`, `Quantity`, `UnitPrice`) |

## วิธีรัน (สำหรับพัฒนา/ทดสอบ)
1. สร้าง `.env` ที่ repo root (`D365_URL`, `USER_EMAIL`, `USER_PASSWORD`, `D365_COMPANY`)
2. `..\.venv\Scripts\python.exe run.py`

## สิ่งที่ต้องทำก่อนใช้จริง
- [ ] verify selector ของหน้า All Purchase Orders / Create dialog กับ UAT
- [ ] ทดสอบ flow สร้าง header + เพิ่ม line จริง
- [ ] เพิ่มการจัดการ error / session reuse เหมือน invoice_bot
