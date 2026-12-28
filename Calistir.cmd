@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe call Kur.cmd
.venv\Scripts\python.exe -u deney.py
if errorlevel 1 echo Islem durdu. Yukaridaki hata iletisini kontrol edin.
pause
