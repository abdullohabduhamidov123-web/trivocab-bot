@echo off
chcp 65001 >nul
title Uch Tilli Lug'at va Tarjimon Bot
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Virtual muhit topilmadi, yaratilmoqda...
    python -m venv .venv
    .\.venv\Scripts\pip install -r requirements.txt
)

echo Bot ishga tushirilmoqda... (To'xtatish uchun Ctrl+C bosing)
.\.venv\Scripts\python.exe main.py
pause
