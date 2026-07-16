@echo off
rem ============================================================
rem  Skrip build SehatKu menjadi satu berkas EXE (PyInstaller)
rem  Hasil: dist\SehatKu.exe
rem ============================================================
cd /d "%~dp0"

echo [1/3] Membuat ikon aplikasi (icon.ico)...
python buat_icon.py
if errorlevel 1 goto gagal

echo [2/3] Menjalankan PyInstaller...
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name SehatKu ^
    --icon icon.ico ^
    --hidden-import plyer.platforms.win.notification ^
    main.py
if errorlevel 1 goto gagal

echo.
echo [3/3] Selesai! Berkas EXE berada di: dist\SehatKu.exe
echo Database akan dibuat otomatis di folder "data" di samping EXE.
pause
exit /b 0

:gagal
echo.
echo Build GAGAL. Periksa pesan galat di atas.
pause
exit /b 1
