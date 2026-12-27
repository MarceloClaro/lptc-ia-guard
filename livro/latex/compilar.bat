@echo off
setlocal
cd /d "%~dp0"
set "ARQUIVO=%~1"
if "%ARQUIVO%"=="" set "ARQUIVO=livro.tex"
xelatex -interaction=nonstopmode -halt-on-error "%ARQUIVO%"
if errorlevel 1 exit /b 1
xelatex -interaction=nonstopmode -halt-on-error "%ARQUIVO%"
if errorlevel 1 exit /b 1
endlocal
