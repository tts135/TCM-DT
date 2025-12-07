@echo off

REM Copy data files to dist directory
set DIST_DIR=dist\tcm_diagnosis_system

mkdir %DIST_DIR%\data 2>nul
mkdir %DIST_DIR%\tools 2>nul
mkdir %DIST_DIR%\tests 2>nul

copy /Y data\*.json %DIST_DIR%\data\
copy /Y data\*.txt %DIST_DIR%\data\
copy /Y data\*.xlsx %DIST_DIR%\data\

copy /Y tools\*.py %DIST_DIR%\tools\
copy /Y tests\*.py %DIST_DIR%\tests\

REM Copy data files to internal directory as fallback
mkdir %DIST_DIR%\_internal\data 2>nul
copy /Y data\*.json %DIST_DIR%\_internal\data\
copy /Y data\*.txt %DIST_DIR%\_internal\data\
copy /Y data\*.xlsx %DIST_DIR%\_internal\data\

copy /Y tools\*.py %DIST_DIR%\_internal\tools\ 2>nul
copy /Y tests\*.py %DIST_DIR%\_internal\tests\ 2>nul

echo Done! All data files have been copied to:
echo - %DIST_DIR%\data
echo - %DIST_DIR%\tools
echo - %DIST_DIR%\tests
echo - %DIST_DIR%\_internal\data
echo - %DIST_DIR%\_internal\tools
echo - %DIST_DIR%\_internal\tests
echo.
echo Run the application by double-clicking:
set EXE_PATH=%DIST_DIR%\tcm_diagnosis_system.exe
echo %EXE_PATH%
pause