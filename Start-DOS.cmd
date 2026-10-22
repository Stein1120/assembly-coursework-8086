@echo off
pwsh -NoProfile -File "%~dp0scripts\start-dos.ps1"
if errorlevel 1 pause
