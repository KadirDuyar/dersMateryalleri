@echo off
chcp 65001 >nul
cd /d "%~dp0"
py -3 --version >nul 2>&1 && (py -3 baslat.py %* & goto son)
python --version >nul 2>&1 && (python baslat.py %* & goto son)
echo Python bulunamadi. https://www.python.org/downloads adresinden kur, sonra tekrar dene.
:son
pause
