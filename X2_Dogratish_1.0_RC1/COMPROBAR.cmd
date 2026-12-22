@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
for %%V in (314 313 312 311) do (
  if exist "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" -I -B -S -c "import sys,tkinter,tomllib; sys.exit(0 if sys.maxsize>2**32 else 1)" >nul 2>&1
    if not errorlevel 1 (
      "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" -I -B -S -X utf8 interno\instalar.py comprobar
      goto salida
    )
  )
)
py -3 -I -B -S -c "import sys,tkinter,tomllib; sys.exit(0 if sys.maxsize>2**32 else 1)" >nul 2>&1
if not errorlevel 1 (
  py -3 -I -B -S -X utf8 interno\instalar.py comprobar
  goto salida
)
python -I -B -S -c "import sys,tkinter,tomllib; sys.exit(0 if sys.maxsize>2**32 else 1)" >nul 2>&1
if not errorlevel 1 (
  python -I -B -S -X utf8 interno\instalar.py comprobar
  goto salida
)
echo Se necesita Python 3.11 o posterior de 64 bits con Tcl/Tk.
popd
pause
exit /b 1
:salida
set "RC=%errorlevel%"
popd
if /i not "%~1"=="/auto" pause
exit /b %RC%
