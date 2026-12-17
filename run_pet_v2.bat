@echo off
cd /d "%~dp0"
where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" /B pythonw desktop_pet_v2.py
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        start "MagnetCat" /B python desktop_pet_v2.py
    ) else (
        echo [ERROR] 未找到 Python，请先安装 Python 并勾选 Add to PATH
        pause
    )
)
