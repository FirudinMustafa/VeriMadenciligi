@echo off
cd /d "%~dp0"
python -m venv .venv || goto hata
.venv\Scripts\python -m pip install -r requirements.txt || goto hata
.venv\Scripts\python indir.py || goto hata
echo Kurulum tamamlandi.
pause
exit /b 0
:hata
echo Kurulum veya veri indirme hatasi. README.md dosyasina bakin.
pause
exit /b 1
