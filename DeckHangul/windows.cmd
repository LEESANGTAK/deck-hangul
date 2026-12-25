@echo off
cd /d "%~dp0"
if not exist .win\ready (
  if not exist .win\Scripts\python.exe (
    py -3.12 -m venv .win || goto fail
  )
  .win\Scripts\python.exe -m pip install -r requirements.txt || goto fail
  .win\Scripts\python.exe setup_model.py || goto fail
  echo ok>.win\ready
)
.win\Scripts\python.exe app.py
if not errorlevel 1 exit /b
:fail
echo Check Python 3.12 x64 and internet access.
pause
