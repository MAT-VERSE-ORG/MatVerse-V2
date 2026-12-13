@echo off
setlocal
cd /d "%~dp0"
title MAT-VERSE Launcher

echo ========================================
echo             MAT-VERSE
echo       Materials Engineering App
echo ========================================
echo.

REM Check that Python is installed
where py >nul 2>nul
if %errorlevel%==0 (
    set "PY_CMD=py"
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo ERROR: Python was not found.
        echo Install Python 3.10 or newer from https://www.python.org/downloads/
        echo During installation, tick "Add Python to PATH".
        pause
        exit /b 1
    )
    set "PY_CMD=python"
)

REM Create the local virtual environment only once
if not exist ".venv\Scripts\python.exe" (
    echo Creating Python environment for MAT-VERSE...
    %PY_CMD% -m venv .venv
    if errorlevel 1 goto error
)

REM Install required packages if Streamlit is not already installed
.venv\Scripts\python.exe -c "import streamlit" >nul 2>nul
if errorlevel 1 (
    echo Installing required packages. This may take a few minutes...
    .venv\Scripts\python.exe -m pip install --upgrade pip
    if errorlevel 1 goto error
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    if errorlevel 1 goto error
)

echo.
echo Starting MAT-VERSE...
echo Keep this black window open while using the app.
echo Your browser should open automatically.
echo.
.venv\Scripts\python.exe -m streamlit run app.py
if errorlevel 1 goto error
exit /b 0

:error
echo.
echo MAT-VERSE could not start. Read the error message above.
echo Check your internet connection if packages are still being installed.
pause
exit /b 1
