@echo off
cd /d "%~dp0"
set "CONDA=%USERPROFILE%\anaconda3"
if exist "%CONDA%\python.exe" set "PATH=%CONDA%;%CONDA%\Library\bin;%CONDA%\Scripts;%PATH%"
python -m pip install -q -r requirements.txt
python load_data.py
pause
