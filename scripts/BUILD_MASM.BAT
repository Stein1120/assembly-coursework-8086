@echo off
rem Run from the project root in a DOS environment with MASM and LINK on PATH.
rem All assembly programs use only 8086 instructions and MASM small model.
if not exist build mkdir build
if not exist bin mkdir bin
copy src\common\io.inc build\io.inc >nul
copy src\common\io_data.inc build\io_data.inc >nul
copy src\01_hello\*.asm build\ >nul
copy src\02_ascii\*.asm build\ >nul
copy src\03_sum\*.asm build\ >nul
copy src\extra_conversion\*.asm build\ >nul
cd build
for %%f in (hello hellomov ascloop ascjcc sumreg sumdata sumstack suminput hexdec dechex) do call ..\scripts\MASM_ONE.BAT %%f
cd ..
