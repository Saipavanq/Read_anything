@echo off
cd /d "%~dp0"
rem CI/tests: set QT_QPA_PLATFORM=offscreen before launching to run headlessly.
start "Read Aloud (PySide6)" ".venv\Scripts\pythonw.exe" "src_pyside\main.py"
