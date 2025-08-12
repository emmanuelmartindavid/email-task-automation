import os
import sys
import shutil
from datetime import datetime

def clean_build_folders():
    """Clean previous build folders."""
    folders_to_clean = ['build', 'dist']
    for folder in folders_to_clean:
        if os.path.exists(folder):
            shutil.rmtree(folder)

def create_version_info():
    """Create version info file for Windows."""
    version_info = '''# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'Banco de la Nacion Argentina'),
        StringStruct(u'FileDescription', u'Generador de Correos de Migracion'),
        StringStruct(u'FileVersion', u'1.0.0'),
        StringStruct(u'InternalName', u'email_generator'),
        StringStruct(u'LegalCopyright', u'2024 Banco de la Nacion Argentina'),
        StringStruct(u'OriginalFilename', u'GeneradorCorreos.exe'),
        StringStruct(u'ProductName', u'Generador de Correos'),
        StringStruct(u'ProductVersion', u'1.0.0')])
    ]),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
'''
    with open('version_info.txt', 'w', encoding='utf-8') as f:
        f.write(version_info)

def build_executable():
    """Build the application executable."""
    try:
        # Create version file
        create_version_info()
        
        # Build PyInstaller command
        cmd = f'''pyinstaller --clean --noconfirm --onefile '''
        cmd += f'''--version-file=version_info.txt '''
        cmd += f'''--add-data "config.json;." '''
        cmd += f'''--add-data "sucursales.csv;." '''
        cmd += f'''--name "GeneradorCorreos" '''
        cmd += f'''--hidden-import win32com.client '''
        cmd += f'''--hidden-import PyQt5 '''
        cmd += f'''--hidden-import PyQt5.QtCore '''
        cmd += f'''--hidden-import PyQt5.QtGui '''
        cmd += f'''--hidden-import PyQt5.QtWidgets '''
        cmd += f'''--hidden-import PyQt5.sip '''
        cmd += f'''main.py'''
        
        # Execute command
        os.system(cmd)
        
        # Clean temporary files
        if os.path.exists('version_info.txt'):
            os.remove('version_info.txt')
            
        print("Build completed successfully!")
        
    except Exception as e:
        print(f"Error during build: {e}")
        sys.exit(1)

if __name__ == "__main__":
    clean_build_folders()
    build_executable() 