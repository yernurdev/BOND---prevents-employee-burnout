@echo off
rem double click on Windows
cd /d "%~dp0src\agent"
if not exist ..\..\.venv\Scripts\python.exe (
  echo BOND is not installed yet. Run once in the project folder: make setup
) else (
  ..\..\.venv\Scripts\python -m bond_agent
)
pause
