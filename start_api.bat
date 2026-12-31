@echo off
cd /d "%~dp0services\api"
set BEADLAB_MODEL=%~dp0data\models\sd-turbo
set BEADLAB_VARIANT=fp16
set BEADLAB_DTYPE=float32
set BEADLAB_STEPS=1
set BEADLAB_GUIDANCE=0.0
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
echo.
echo Open http://127.0.0.1:8000/ in browser
pause
