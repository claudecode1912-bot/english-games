@echo off
cd /d "%~dp0"
echo ============================================
echo   Games voice-over with the textbook voice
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
  echo If the installation worked, close this window and double-click make_games_audio.bat again.
  echo If winget did not work, install Python from python.org and tick "Add python.exe to PATH".
  pause
  exit /b
)
echo Installing edge-tts...
%PY% -m pip install --quiet --upgrade edge-tts
echo.
%PY% make_games_audio.py %*
echo.
echo Packing files for GitHub...
if not exist "games-audio\*.mp3" (
  echo No audio was created. Check that the folder was unpacked from the archive, and send a screenshot of this window to Claude.
  pause
  exit /b
)
powershell -NoProfile -Command "Compress-Archive -Force -Path 'games-audio\*' -DestinationPath 'games-audio.zip'; Compress-Archive -Force -Path '..\chitayu-site\audio\*' -DestinationPath 'chitayu-audio.zip'"
echo games-audio.zip and chitayu-audio.zip are ready.
echo.
pause
