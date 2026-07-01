@echo off
setlocal

set PYTHON_EXE=C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe

if not exist "%PYTHON_EXE%" (
  echo Python venv not found: %PYTHON_EXE%
  exit /b 1
)

"%PYTHON_EXE%" -m pip install --upgrade "pip<24"
"%PYTHON_EXE%" -m pip install --only-binary=:all: -r "%~dp0requirements.txt"

echo.
echo Done. You can run:
echo "%PYTHON_EXE%" "%~dp0app.py"
