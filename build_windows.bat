@echo off
setlocal
pushd "%~dp0"

echo [1/4] Checking Python...
py -3 --version
if errorlevel 1 (
    echo Python 3 was not found. Install Python 3.10+ from python.org.
    pause
    exit /b 1
)

echo [2/4] Installing PyInstaller...
py -3 -m pip install --upgrade pyinstaller
if errorlevel 1 goto error

echo [3/4] Building Finance CLI...
py -3 -m PyInstaller --noconfirm --clean --onefile --windowed --name FinanceCLI --paths src gui.py
if errorlevel 1 goto error

echo [4/4] Copying sample data...
if exist "data" xcopy "data" "dist\data\" /E /I /Y >nul

echo.
echo Build complete: dist\FinanceCLI.exe
echo Keep the dist\data folder beside the EXE if you want the sample transactions.
pause
exit /b 0

:error
echo Build failed. Read the error messages above.
pause
exit /b 1
