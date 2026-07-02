@echo off
setlocal

set PROJECT_DIR=%~dp0
set PYTHON_EXE=C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe

if "%ISCC_EXE%"=="" if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set ISCC_EXE=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe
if "%ISCC_EXE%"=="" if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set ISCC_EXE=%ProgramFiles%\Inno Setup 6\ISCC.exe
if "%ISCC_EXE%"=="" if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set ISCC_EXE=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe
if "%ISCC_EXE%"=="" for %%I in (ISCC.exe) do set ISCC_EXE=%%~$PATH:I

if not exist "%PYTHON_EXE%" (
  echo Python venv not found: %PYTHON_EXE%
  exit /b 1
)

if "%ISCC_EXE%"=="" (
  echo Inno Setup 6 was not found.
  echo Install it from: https://jrsoftware.org/isinfo.php
  echo.
  echo If it is already installed, run this command with the real ISCC.exe path:
  echo set "ISCC_EXE=C:\Path\To\Inno Setup 6\ISCC.exe"
  echo build_installer.bat
  exit /b 1
)

cd /d "%PROJECT_DIR%"
"%PYTHON_EXE%" make_icon.py
if errorlevel 1 exit /b 1

"%PYTHON_EXE%" -m PyInstaller --noconsole --onefile --clean --name TrayTranslator --icon "%PROJECT_DIR%assets\tray_translator.ico" app.py
if errorlevel 1 exit /b 1

"%PYTHON_EXE%" prepare_inno_script.py
if errorlevel 1 exit /b 1

"%ISCC_EXE%" "%PROJECT_DIR%installer\TrayTranslator.iss"
if errorlevel 1 exit /b 1

echo.
echo Installer created:
echo "%PROJECT_DIR%installer-output\TrayTranslatorSetup.exe"
