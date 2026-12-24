@echo off
rem Runs run_all.ps1 without changing the system script policy.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_all.ps1" %*
