@echo off
cd /d "%~dp0"
node scripts\local-admin.cjs
if errorlevel 1 pause
