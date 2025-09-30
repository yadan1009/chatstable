@echo off
chcp 65001 >nul
echo.
echo AI Role-Playing Chat + Text-to-Image System - One-Click Startup
echo ================================================================
echo.

REM Check dependencies
echo [1] Checking system dependencies...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found, please install Python 3.10+
    pause
    exit /b 1
)

git --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Git not found, please install Git
    pause
    exit /b 1
)

REM Check config file
if not exist ".env" (
    echo [WARNING] .env config file not found
    if exist "temp_env.txt" (
        echo [INFO] Creating .env from temp_env.txt...
        copy temp_env.txt .env >nul
        echo [OK] .env file created
    ) else (
        echo [ERROR] Please create .env config file first
        pause
        exit /b 1
    )
)

REM Check if SD WebUI is already running
echo [2] Checking SD WebUI status...
netstat -an | findstr :7860 >nul 2>&1
if not errorlevel 1 (
    echo [OK] SD WebUI is already running (port 7860)
    goto START_MAIN
)

echo [3] Starting Stable Diffusion WebUI...
echo [INFO] Location: stable-diffusion-webui
echo [INFO] This may take a few minutes, please wait...
echo.

REM Start SD WebUI in new window
start "SD WebUI" /min cmd /k "cd /d stable-diffusion-webui && webui-user.bat"

echo [4] Waiting for SD WebUI to start...
set /a counter=0

:WAIT_LOOP
timeout /t 5 /nobreak >nul
set /a counter+=1

REM Check if port is listening
netstat -an | findstr :7860 | findstr LISTENING >nul 2>&1
if not errorlevel 1 (
    echo [OK] SD WebUI started successfully!
    goto WAIT_READY
)

if %counter% geq 24 (
    echo [ERROR] SD WebUI startup timeout (2 minutes)
    echo Please check error messages in stable-diffusion-webui directory
    pause
    exit /b 1
)

echo Waiting... (%counter%/24)
goto WAIT_LOOP

:WAIT_READY
echo [5] Waiting for SD WebUI to be fully ready...
timeout /t 10 /nobreak >nul

REM Test API response
powershell -Command "try { Invoke-WebRequest -Uri 'http://127.0.0.1:7860' -TimeoutSec 5 | Out-Null; exit 0 } catch { exit 1 }"
if errorlevel 1 (
    echo [INFO] SD WebUI still starting up, waiting more...
    timeout /t 15 /nobreak >nul
)

:START_MAIN
echo.
echo [6] Starting main application...
echo [URL] http://localhost:8501
echo.
echo [USAGE GUIDE]
echo   1. Configure character and scene in sidebar
echo   2. Click "Test Connection" to test SD connection
echo   3. Initialize character to start chatting
echo   4. Each conversation will generate scene images
echo.
echo [PROMPT LOGGING] Prompts will be displayed in console and saved to prompt_log.txt
echo.
echo Press Ctrl+C to stop the program
echo.

REM Start main program
python run.py

echo.
echo [EXIT] Program has exited
pause