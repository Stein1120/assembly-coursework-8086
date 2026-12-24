param([string]$DosBoxPath = '')
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path $PSScriptRoot -Parent
if (-not $DosBoxPath) { $DosBoxPath = Join-Path $repoRoot '.tools/dosbox/mingw-build/mingw/dosbox-x.exe' }
$dosRoot = Join-Path $repoRoot '.local/dos'
New-Item -ItemType Directory -Force $dosRoot | Out-Null
Copy-Item (Join-Path $repoRoot 'bin/*.exe') $dosRoot -Force
Get-ChildItem (Join-Path $repoRoot 'debug') -Recurse -Filter '*.DBG' | Copy-Item -Destination $dosRoot -Force
$config = Join-Path $repoRoot '.local/interactive.conf'
@"
[sdl]
output=surface
autolock=false
[cpu]
core=auto
cputype=auto
cycles=fixed 10000
[midi]
mpu401=none
mididevice=none
[sblaster]
sbtype=none
[autoexec]
@echo off
mount c "$dosRoot"
c:
cls
echo Assembly course - 8086 DOS laboratory
echo Programs: HELLO, ASCLOOP, ASCJCC, SUMREG, SUMDATA, SUMSTACK, SUMINPUT
echo Extra: HEXDEC, DECHEX. Debugger: Z:\DOS\DEBUG.EXE
echo Assignments 4-7: CHECK9, FIB100, CALENDAR, CALMOD
echo Assignments 8-9: SALARY, OVERFLOW. BIOS: BIOKEYS (Shift to exit)
"@ | Set-Content -LiteralPath $config -Encoding ascii
Start-Process -FilePath $DosBoxPath -ArgumentList @('-conf',('"'+$config+'"'),'-fastlaunch','-nopromptfolder') -WorkingDirectory $repoRoot -WindowStyle Normal
