# PyInstaller spec — D365 Invoice → PDF UI
# Build:   pyinstaller build_invoice_ui.spec
# Result:  dist/InvoiceBot.exe
#
# หมายเหตุ:
# - ใช้เบราว์เซอร์ Microsoft Edge ที่ติดตั้งในเครื่อง (channel="msedge")
#   จึงไม่ต้อง bundle ตัว Chromium ของ Playwright (ขนาดเล็กลงมาก)
# - collect_all('playwright') จะรวม driver ของ Playwright ที่จำเป็นเข้าไปด้วย
# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all, collect_submodules

block_cipher = None

pw_datas, pw_binaries, pw_hidden = collect_all('playwright')

hiddenimports = (
    pw_hidden
    + collect_submodules('openpyxl')
    + ['pandas', 'dotenv']
)

a = Analysis(
    ['invoice_bot_ui.py'],
    pathex=[],
    binaries=pw_binaries,
    datas=pw_datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='InvoiceBot',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,                 # ตั้ง True ชั่วคราวถ้าต้องการดู error ตอน debug
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='app.ico',
)
