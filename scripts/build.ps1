param([string]$WatcomRoot = '')
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path $PSScriptRoot -Parent
if (-not $WatcomRoot) { $WatcomRoot = Join-Path $repoRoot '.tools/watcom' }
$env:WATCOM = $WatcomRoot
$env:INCLUDE = Join-Path $WatcomRoot 'h'
$env:PATH = (Join-Path $WatcomRoot 'binnt64') + ';' + $env:PATH
$bin = Join-Path $repoRoot 'bin'
$build = Join-Path $repoRoot 'build'
$listing = Join-Path $repoRoot 'evidence/listings'
New-Item -ItemType Directory -Force $bin,$build,$listing | Out-Null
Push-Location $repoRoot
try {
    $sources = Get-ChildItem 'src/01_hello','src/02_ascii','src/03_sum','src/extra_conversion' -Filter '*.asm'
    foreach ($source in $sources) {
        $name = $source.BaseName
        & wasm -q -0 -zcm=masm '-i=src/common' "-fo=build/$name.obj" "-fl=evidence/listings/$name.lst" $source.FullName
        if ($LASTEXITCODE -ne 0) { throw "Assembly failed: $name" }
        & wlink system dos option quiet option stack=512 option "map=build/$name.map" name "bin/$name.exe" file "build/$name.obj"
        if ($LASTEXITCODE -ne 0) { throw "Link failed: $name" }
        & wdis "build/$name.obj" "-l=evidence/listings/$name.dis.txt"
        if ($LASTEXITCODE -ne 0) { throw "Disassembly failed: $name" }
    }
    foreach ($item in @(@('02_ascii/ascii','asciic'), @('03_sum/sum','sumc'))) {
        $source = "src/$($item[0]).c"
        $name = $item[1]
        & wcc -q -0 -ms -bt=dos -od -d1 "-fo=build/$name.obj" $source
        if ($LASTEXITCODE -ne 0) { throw "C compilation failed: $name" }
        & wlink system dos option quiet option "map=build/$name.map" name "bin/$name.exe" file "build/$name.obj"
        if ($LASTEXITCODE -ne 0) { throw "C link failed: $name" }
        & wdis "build/$name.obj" "-l=evidence/listings/$name.dis.txt"
        if ($LASTEXITCODE -ne 0) { throw "Disassembly failed: $name" }
    }
    Write-Host 'Built assignments 1-3 and the conversion exercise.'
    & python (Join-Path $PSScriptRoot 'build_4_7.py')
    if ($LASTEXITCODE -ne 0) { throw 'Assignments 4-7 build failed' }
    & python (Join-Path $PSScriptRoot 'build_8_9.py')
    if ($LASTEXITCODE -ne 0) { throw 'Assignments 8-9 and BIOS build failed' }
} finally { Pop-Location }
