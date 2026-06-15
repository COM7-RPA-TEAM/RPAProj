@echo off
REM เปิดหน้าจอ Invoice Bot จาก source (ใช้ .venv ที่ repo root)
cd /d "%~dp0"
"..\.venv\Scripts\pythonw.exe" ui.py
