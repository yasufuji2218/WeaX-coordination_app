[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$systemNode = Get-Command node.exe -ErrorAction SilentlyContinue
$systemNpm = Get-Command npm.cmd -ErrorAction SilentlyContinue

if ($systemNode -and $systemNpm) {
    $nodeDirectory = Split-Path -Parent $systemNode.Source
} else {
    $nodeVersion = '22.14.0'
    $nodeArchitecture = if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') {
        'arm64'
    } else {
        'x64'
    }
    $archiveName = "node-v$nodeVersion-win-$nodeArchitecture.zip"
    $toolsDirectory = Join-Path $repositoryRoot '.tools'
    $runtimeDirectory = Join-Path $toolsDirectory "node-v$nodeVersion-win-$nodeArchitecture"
    $nodeExecutable = Join-Path $runtimeDirectory 'node.exe'
    $npmExecutable = Join-Path $runtimeDirectory 'npm.cmd'

    if (-not (Test-Path -LiteralPath $nodeExecutable) -or
        -not (Test-Path -LiteralPath $npmExecutable)) {
        New-Item -ItemType Directory -Path $toolsDirectory -Force | Out-Null

        $archivePath = Join-Path $toolsDirectory $archiveName
        $checksumsPath = Join-Path $toolsDirectory "SHASUMS256-$nodeVersion.txt"
        $baseUrl = "https://nodejs.org/dist/v$nodeVersion"

        Write-Host "Node.js is not installed. Downloading Node.js $nodeVersion LTS..."
        Invoke-WebRequest -UseBasicParsing -Uri "$baseUrl/$archiveName" -OutFile $archivePath
        Invoke-WebRequest -UseBasicParsing -Uri "$baseUrl/SHASUMS256.txt" -OutFile $checksumsPath

        $escapedArchiveName = [Regex]::Escape($archiveName)
        $checksumLine = Get-Content -LiteralPath $checksumsPath |
            Where-Object { $_ -match "^[0-9a-fA-F]{64}\s+$escapedArchiveName$" } |
            Select-Object -First 1
        if (-not $checksumLine) {
            throw "The official checksum for $archiveName was not found."
        }

        $expectedHash = ($checksumLine -split '\s+')[0].ToLowerInvariant()
        $actualHash = (Get-FileHash -LiteralPath $archivePath -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actualHash -ne $expectedHash) {
            throw "Node.js archive checksum verification failed."
        }

        Expand-Archive -LiteralPath $archivePath -DestinationPath $toolsDirectory -Force

        $toolsRoot = (Resolve-Path -LiteralPath $toolsDirectory).Path.TrimEnd('\')
        foreach ($temporaryFile in @($archivePath, $checksumsPath)) {
            $resolvedTemporaryFile = (Resolve-Path -LiteralPath $temporaryFile).Path
            if (-not $resolvedTemporaryFile.StartsWith(
                $toolsRoot + '\',
                [System.StringComparison]::OrdinalIgnoreCase
            )) {
                throw "Temporary runtime file escaped .tools: $resolvedTemporaryFile"
            }
            Remove-Item -LiteralPath $resolvedTemporaryFile -Force
        }

        if (-not (Test-Path -LiteralPath $nodeExecutable) -or
            -not (Test-Path -LiteralPath $npmExecutable)) {
            throw 'Node.js extraction did not produce the expected executables.'
        }
    }

    $nodeDirectory = $runtimeDirectory
}

$env:Path = "$nodeDirectory;$env:Path"
Set-Location -LiteralPath $repositoryRoot

Write-Host 'Starting WeaX web frontend...'
& npm.cmd start
exit $LASTEXITCODE
