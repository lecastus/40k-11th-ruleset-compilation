@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PY=python"
where.exe py >nul 2>&1 && set "PY=py -3"
%PY% -c "import sys,sqlite3;sys.exit(sys.version_info < (3,10))"
if errorlevel 1 (
  echo E necessario o Python 3.10 ou mais recente com SQLite.
  goto fail
)
%PY% -u wh40k.py atualizar
if errorlevel 1 goto fail
%PY% wh40k.py verificar
if errorlevel 1 goto fail
echo Acervo verificado. Confira as pendencias no manifesto.
echo Para consultar, use por exemplo: %PY% wh40k.py ficha "Hearthkyn Warriors"
popd
pause
exit /b 0
:fail
echo Falha na rotina. Confira a mensagem acima antes de repetir.
popd
pause
exit /b 1
