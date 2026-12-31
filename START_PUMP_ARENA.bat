@echo off
title PUMP // ARENA — Provably Fair Crypto Simulator
color 0A
cls

echo ============================================================================
echo          PUMP // ARENA — PROVABLY FAIR CRYPTO & MEME-COIN SIMULATOR
echo        HMAC-SHA256 Crash + Bonding Curve Arena + Phantom/MetaMask Devnet
echo ============================================================================
echo.

cd /d "%~dp0"

set "PY_EXE="
if exist "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" (
    set "PY_EXE=%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe"
) else (
    py -3 --version >nul 2>&1
    if %errorlevel% equ 0 (
        set "PY_EXE=py -3"
    ) else (
        set "PY_EXE=python"
    )
)

echo Launching PUMP // ARENA on http://127.0.0.1:8098 ...
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://127.0.0.1:8098"
%PY_EXE% -m uvicorn backend.app:app --host 127.0.0.1 --port 8098 --log-level warning
pause
