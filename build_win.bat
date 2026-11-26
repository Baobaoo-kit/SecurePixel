@echo off
REM ============================================================
REM  SecurePixel Desktop — Build Script (Windows)
REM  Mode    : --onedir  (folder dist\SecurePixel\)
REM  Python  : 3.12
REM  Dibuat  : Tahap 5 Packaging & Deployment
REM ============================================================

SETLOCAL

SET "PROJECT_DIR=%~dp0"
SET "SPEC_FILE=%PROJECT_DIR%SecurePixel.spec"
SET "DIST_DIR=%PROJECT_DIR%dist"
SET "BUILD_DIR=%PROJECT_DIR%build"

echo.
echo =========================================
echo   SecurePixel Desktop - Build Process
echo =========================================
echo.

REM Pastikan berada di direktori proyek
cd /d "%PROJECT_DIR%"

REM Periksa Python
python --version 2>NUL
IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python tidak ditemukan. Pastikan Python 3.12+ terinstal.
    pause
    EXIT /B 1
)

REM Periksa PyInstaller
python -m PyInstaller --version 2>NUL
IF %ERRORLEVEL% NEQ 0 (
    echo [INFO] Menginstal PyInstaller...
    pip install pyinstaller
    IF %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Gagal menginstal PyInstaller.
        pause
        EXIT /B 1
    )
)

REM Periksa dependency utama
echo [INFO] Memeriksa dependency...
pip show pycryptodome >NUL 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [INFO] Menginstal pycryptodome...
    pip install pycryptodome
)

pip show pillow >NUL 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [INFO] Menginstal Pillow...
    pip install Pillow
)

pip show numpy >NUL 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [INFO] Menginstal NumPy...
    pip install numpy
)

REM Hapus folder build dan dist lama (opsional, nonaktifkan jika tidak perlu)
IF EXIST "%BUILD_DIR%" (
    echo [INFO] Menghapus folder build lama...
    rmdir /S /Q "%BUILD_DIR%"
)
IF EXIST "%DIST_DIR%\SecurePixel" (
    echo [INFO] Menghapus folder dist lama...
    rmdir /S /Q "%DIST_DIR%\SecurePixel"
)

REM Jalankan PyInstaller dengan spec file
echo.
echo [BUILD] Menjalankan PyInstaller...
echo.
python -m PyInstaller "%SPEC_FILE%" --clean --noconfirm

IF %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Build gagal! Periksa output di atas.
    pause
    EXIT /B 1
)

echo.
echo =========================================
echo   Build BERHASIL!
echo =========================================
echo.
echo   Executable : %DIST_DIR%\SecurePixel\SecurePixel.exe
echo   Folder dist: %DIST_DIR%\SecurePixel\
echo.
echo   Untuk menjalankan aplikasi:
echo   %DIST_DIR%\SecurePixel\SecurePixel.exe
echo.

REM Buka folder dist hasil build
explorer "%DIST_DIR%\SecurePixel"

pause
ENDLOCAL
