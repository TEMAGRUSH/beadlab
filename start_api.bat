@echo off
cd /d "%~dp0services\api"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
echo.
echo Otkroy http://127.0.0.1:8000/ v brauzere
pause
