@echo off
masm %1.asm,%1.obj,%1.lst;
if errorlevel 1 goto failed
link %1.obj,%1.exe,%1.map;
if errorlevel 1 goto failed
copy %1.exe ..\bin\%1.exe >nul
goto end
:failed
echo Failed: %1
pause
:end
