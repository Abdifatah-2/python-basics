@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv || goto fail
)
if not exist ".venv\ready-v2" (
  .venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
  echo installed > .venv\ready-v2
)
.venv\Scripts\python.exe batch.py || goto fail
.venv\Scripts\python.exe app.py || goto fail
exit /b
:fail
echo Check Python 3.12, your connection and the error above.
pause
