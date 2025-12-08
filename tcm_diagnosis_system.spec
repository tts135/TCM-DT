# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['tcm_diagnosis_system.py'],
    pathex=[],
    binaries=[],
    datas=[('data/*', 'data'), ('tools/*', 'tools'), ('tests/*', 'tests'), ('使用说明.md', '.'), ('README.md', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='tcm_diagnosis_system',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
# First, build the internal directory structure with all dependencies
internal_coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='tcm_diagnosis_system',
)

# Copy documentation files to the root directory
documentation_files = [
    ('使用说明.md', 'dist/tcm_diagnosis_system/'),
    ('README.md', 'dist/tcm_diagnosis_system/')
]

# Execute the copy commands
import shutil
import os

for src, dst in documentation_files:
    if not os.path.exists(dst):
        os.makedirs(dst)
    shutil.copy(src, dst)
