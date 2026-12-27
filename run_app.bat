@echo off
cd /d "%~dp0"
"C:\Users\Administrator\AppData\Local\Programs\Python\Python315\python.exe" .\backend\app.py
start "" "http://127.0.0.1:5000/dashboard"
pause
