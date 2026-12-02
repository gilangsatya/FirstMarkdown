@echo off
set "PYTHON_EXE=C:\WINDOWS\system32\markitdown\.venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" (
    echo [ERROR] Python venv markitdown tidak ditemukan di:
    echo %PYTHON_EXE%
    pause
    exit /b 1
)
echo Menyalakan HematTokenAI...
"%PYTHON_EXE%" "%~dp0app.py"
pause
