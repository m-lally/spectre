@echo off
REM Spectre OSINT Tool Installation Script for Windows
REM This script installs the package in editable mode for development
REM Uses --user flag for user-level installation (no admin required)

echo Installing Spectre OSINT Tool...

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

REM Install the package in editable mode for current user
echo Installing Python package in editable mode (user installation)...
pip install --user -e .

echo.
echo Installation complete!
echo.
echo The 'spectre' command is now available for your user account.
echo.
echo If the command is not found, add Python Scripts to your PATH:
echo   1. Run: python -m site --user-base
echo   2. Add the Scripts subdirectory to your PATH
echo   3. Restart your terminal
echo.
echo To get started:
echo   1. Run 'spectre config-setup' to configure API keys
echo   2. Run 'spectre --help' to see available commands
echo   3. Run 'spectre list-modules' to see available OSINT modules
echo.
echo Example usage:
echo   spectre search --email user@example.com
echo   spectre search --phone +1234567890
echo   spectre search --name "John Doe"
echo.

pause
