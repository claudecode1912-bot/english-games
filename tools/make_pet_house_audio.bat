@echo off
cd /d "%~dp0"
echo ============================================
echo   Pet House: voice-over with the textbook voice
echo ============================================
echo.
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
  python -c "import sys" >nul 2>nul && set "PY=python"
)
if not defined PY (
  echo Python was not found. Installing it with winget...
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  echo.
  echo If the installation worked, close this window and double-click make_pet_house_audio.bat again.
  echo If winget did not work, install Python from python.org and tick "Add python.exe to PATH".
  pause
  exit /b
)
echo Installing edge-tts...
%PY% -m pip install --quiet --upgrade edge-tts
echo.
%PY% make_pet_house_audio.py %*
echo.
pause
