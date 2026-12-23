# -*- mode: python ; coding: utf-8 -*-
# pyinstaller --clean filefinger.spec


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('filefinger/assets/filefinger.ico', 'filefinger/assets')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'unittest', 'pydoc', 'pdb', 'doctest',
        'email', 'http', 'xml',
        'setuptools', 'pip', 'distutils',
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Filefinger',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # True per usare anche la CLI
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='filefinger/assets/filefinger.ico',
)
