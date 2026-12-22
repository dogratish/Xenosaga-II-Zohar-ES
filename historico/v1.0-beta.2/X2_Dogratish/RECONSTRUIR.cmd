@echo off
setlocal
set "RC=1"
pushd "%~dp0" || exit /b 1
echo X2 - Adaptacion de Episode II sin abrir el juego
py -3 -I -B -S -c "import sys; sys.exit(0 if sys.version_info>=(3,10) and sys.maxsize>2**32 else 1)" >nul 2>&1
if not errorlevel 1 (
  py -3 -I -B -S interno\principal.py reconstruir
  goto resultado
)
python -I -B -S -c "import sys; sys.exit(0 if sys.version_info>=(3,10) and sys.maxsize>2**32 else 1)" >nul 2>&1
if not errorlevel 1 (
  python -I -B -S interno\principal.py reconstruir
  goto resultado
)
echo Hace falta Python 3.10 o posterior de 64 bits. Consulta LEEME.txt.
goto fin
:resultado
set "RC=%errorlevel%"
:fin
popd
pause
exit /b %RC%
