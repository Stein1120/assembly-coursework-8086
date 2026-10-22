$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path $PSScriptRoot -Parent
$toolsRoot = Join-Path $repoRoot '.tools'
$cacheRoot = Join-Path $toolsRoot 'archives'
New-Item -ItemType Directory -Force $toolsRoot,$cacheRoot | Out-Null
Add-Type -AssemblyName System.IO.Compression.FileSystem
$lock = Get-Content (Join-Path $PSScriptRoot 'toolchain-lock.json') -Raw | ConvertFrom-Json
for ($i = 0; $i -lt $lock.Count; $i++) {
    $asset = $lock[$i]
    $archive = Join-Path $cacheRoot (@('watcom.exe','dosbox.zip')[$i])
    if (-not (Test-Path -LiteralPath $archive)) {
        Write-Host "Downloading $($asset.name)..."
        Invoke-WebRequest -Uri $asset.url -OutFile $archive
    }
    $actual = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $asset.sha256) { throw "Checksum mismatch: $archive" }
    $destination = Join-Path $toolsRoot (@('watcom','dosbox')[$i])
    $zip = [IO.Compression.ZipFile]::OpenRead($archive)
    try {
        foreach ($entry in $zip.Entries) {
            $entryPath = [IO.Path]::GetFullPath((Join-Path $destination $entry.FullName))
            $safeRoot = [IO.Path]::GetFullPath($destination) + [IO.Path]::DirectorySeparatorChar
            if (-not $entryPath.StartsWith($safeRoot,[StringComparison]::OrdinalIgnoreCase)) { throw 'Unsafe archive entry' }
            if ($entry.FullName.EndsWith('/')) {
                New-Item -ItemType Directory -Force $entryPath | Out-Null
            } else {
                New-Item -ItemType Directory -Force (Split-Path $entryPath -Parent) | Out-Null
                [IO.Compression.ZipFileExtensions]::ExtractToFile($entry,$entryPath,$true)
            }
        }
    } finally { $zip.Dispose() }
    Write-Host "Installed $($asset.name)"
}
Write-Host 'Ready. Run scripts/build.ps1, then scripts/start-dos.ps1.'
