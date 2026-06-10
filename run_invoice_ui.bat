@echo off
REM เปิดหน้าจอ Invoice Bot จาก source (ใช้ .venv ของโปรเจกต์)
cd /d "%~dp0"
".venv\Scripts\pythonw.exe" invoice_bot_ui.py
