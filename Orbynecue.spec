# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('.env', '.'),
        ('gen-lang-client-0024685991-8999c8a1267e.json', '.'),
        ('icon.png', '.'),
        ('logo.png', '.'),
        ('orbynecue.ico', '.'),
    ],
    hiddenimports=[
        'pyaudiowpatch',
        'google.cloud.speech',
        'google.oauth2.service_account',
        'openai',
        'PIL',
        'PIL._tkinter_finder',
        'dotenv',
        'numpy',
        'PyPDF2',
        'docx',
        'pptx',
        'requests',
        'tkinter',
        'threading',
        'queue',
        'csv',
        'json',
        'datetime',
        'pathlib',
    ],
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
    name='Orbynecue',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Set to True if you want to see console for debugging
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='orbynecue.ico',
    version_file=None,
)
