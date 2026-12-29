# Requiere dev-common.ps1. Solo reinicia registros conocidos; no recorre subcarpetas.
function Reset-DevLogs([string]$UserDir) {
    if (Get-RunningCk3) {
        throw 'Close CK3 before its logs are reset. A log in use is not changed.'
    }
    $profileRoot = Resolve-DevUserDir $UserDir
    $gameLogs = Join-Path $profileRoot 'logs'
    $auditDir = Join-Path $profileRoot 'aac-dev-logs/current'
    $targets = @(
        (Join-Path $gameLogs 'debug.log'),
        (Join-Path $gameLogs 'error.log'),
        (Join-Path $gameLogs 'game.log'),
        (Join-Path $gameLogs 'system.log'),
        (Join-Path $gameLogs 'gui_warnings.log'),
        (Join-Path $auditDir 'reader.jsonl'),
        (Join-Path $auditDir 'reader.stderr.txt'),
        (Join-Path $auditDir 'session.json'),
        (Join-Path $auditDir 'character-probe-manifest.json'),
        (Join-Path $auditDir 'character-probe-install.json')
    )
    foreach ($path in $targets) {
        Assert-NoLinks $path
        if ((Test-Path -LiteralPath $path) -and -not (Test-Path -LiteralPath $path -PathType Leaf)) {
            throw "Expected a log file: $path"
        }
    }
    [IO.Directory]::CreateDirectory($gameLogs) | Out-Null
    [IO.Directory]::CreateDirectory($auditDir) | Out-Null
    $streams = [Collections.Generic.List[IO.FileStream]]::new()
    try {
        # Abrir todos sin truncar: si alguno sigue bloqueado, conservar los existentes.
        # No cargar logs grandes en memoria ni borrar directorios de diagnósticos.
        foreach ($path in $targets) {
            $streams.Add([IO.File]::Open($path, [IO.FileMode]::OpenOrCreate,
                [IO.FileAccess]::Write, [IO.FileShare]::None))
        }
        foreach ($stream in $streams) { $stream.SetLength(0) }
    } finally {
        foreach ($stream in $streams) { $stream.Dispose() }
    }
    Clear-ConsoleHistory $profileRoot
    return @{ AuditDir=$auditDir; DebugLog=(Join-Path $gameLogs 'debug.log') }
}
# CK3 añade a console_history.txt cada comando de la consola y nunca lo recorta. El mod envía así cada mensaje,
# con 8 KB de relleno: 1,1 GB en 419 sesiones (0.18.4). No es un registro de diagnóstico: si no se puede vaciar
# (OneDrive puede retenerlo mientras lo sube), se avisa y el juego arranca igual.
function Clear-ConsoleHistory([string]$ProfileRoot) {
    $path = Join-Path $ProfileRoot 'console_history.txt'
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { return }
    try {
        Assert-NoLinks $path
        $stream = [IO.File]::Open($path, [IO.FileMode]::Open, [IO.FileAccess]::Write, [IO.FileShare]::ReadWrite)
        try { $stream.SetLength(0) } finally { $stream.Dispose() }
    } catch {
        Write-Warning "The CK3 console history could not be emptied. The game starts anyway. $($_.Exception.Message)"
    }
}
