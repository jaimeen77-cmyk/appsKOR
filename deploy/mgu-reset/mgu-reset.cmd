@echo off
rem Windows: mgu-reset.cmd clean -i C:\Users\me\.ssh\id_rsa
chcp 65001 >nul
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 "%~dp0mgu_reset.py" %*
) else (
    python "%~dp0mgu_reset.py" %*
)
exit /b %errorlevel%
