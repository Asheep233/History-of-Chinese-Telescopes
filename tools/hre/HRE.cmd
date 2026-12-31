@echo off
cd /d "%~dp0"
if "%~1"=="" (
 python -B -X utf8 -m hre.flow --help
 pause
 exit /b
)
python -B -X utf8 -m hre.flow %*
