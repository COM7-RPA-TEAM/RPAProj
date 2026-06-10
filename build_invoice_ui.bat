@echo off
REM Build InvoiceBot.exe ด้วย PyInstaller (ใช้ .venv ของโปรเจกต์)
cd /d "%~dp0"
echo === ติดตั้ง PyInstaller (ถ้ายังไม่มี) ===
".venv\Scripts\python.exe" -m pip install --quiet pyinstaller
echo === เริ่ม build ===
".venv\Scripts\python.exe" -m PyInstaller --noconfirm build_invoice_ui.spec
echo.
echo === เสร็จแล้ว: dist\InvoiceBot.exe ===
pause
