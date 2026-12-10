@echo off
rem Spelling Wheel of Fortune: get the latest version, then play.
rem Double-click this file (or its Desktop shortcut).
cd /d "%~dp0"
echo Getting the latest Spelling Wheel of Fortune from GitHub...
git pull --ff-only
if errorlevel 1 echo Could not get the update right now. Starting the game you already have.
set "PY=C:\Program Files\Python314\python.exe"
if not exist "%PY%" set "PY=python"
echo Starting Spelling Wheel of Fortune...
"%PY%" spelling_wheel_of_fortune.py
