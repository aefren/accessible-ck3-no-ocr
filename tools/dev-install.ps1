param(
    [string]$GameRoot,
    [string]$UserDir,
    [switch]$CollectionProbe,
    [switch]$TransportTrace,
    [switch]$CharacterProbe,
    [switch]$WindowProbe,
    # 0.18.3: mide el coste de enviar la vista entera de F1 (tools/view_probe.py).
    [switch]$ViewProbe,
    # 1.13.5: genera aunque nada haya cambiado.
    [switch]$Rebuild,
    # 1.13.5: solo deja la generación lista (out/dev-payload); no instala, así que vale con CK3 abierto.
    [switch]$PrepareOnly
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/dev-common.ps1"
try {
    if ($script:DevRelease -and ($Rebuild -or $PrepareOnly)) { throw 'The release already includes the generated mod.' }
    if (-not $PrepareOnly -and (Get-RunningCk3)) { throw 'Close CK3 before installing or updating. It will not be closed automatically. To generate the mod now and only copy it later, run dev_prepare.bat.' }
    $GameRoot = Resolve-DevGameRoot $GameRoot
    Write-Output "CK3 folder: $GameRoot"
    if (-not $PrepareOnly) { $UserDir = Resolve-DevPreferredUserDir $UserDir }
    $repo = Split-Path $PSScriptRoot -Parent
    $python = Resolve-DevPython
    if ($script:DevRelease) {
        # 0.9.1: la release trae el mod ya generado (app/payload). Solo se copia si el juego es exactamente
        # aquel para el que se generó: la versión y los archivos contratados.
        if ($CollectionProbe -or $CharacterProbe -or $TransportTrace -or $WindowProbe -or $ViewProbe) { throw 'The release does not include the development probes.' }
        $payload = Join-Path $repo 'payload'
        $manifestPath = Join-Path $payload 'aac-manifest.json'
        if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) { throw 'The mod is missing from the release. Extract the complete release again.' }
        Write-Output 'Checking the CK3 version.'
        # El motivo lo escribe launch_manifest.py en la consola; aquí solo se detiene la instalación.
        $null = & $python.Exe @($python.Flags) "$PSScriptRoot/launch_manifest.py" --manifest $manifestPath --game $GameRoot --mode normal --installer $script:DevInstaller --release
        if ($LASTEXITCODE -ne 0) { throw 'Nothing was installed.' }
    } else {
        # 1.13.5: como install.bat, se copia una generación ya hecha si nada de lo que la produjo cambió
        # (dev_payload.py: tools/, opciones y archivos del juego leídos); si cambió, se genera otra vez.
        $buildArguments = @($python.Flags) + @("$PSScriptRoot/dev_payload.py", '--game', $GameRoot)
        if (-not $PrepareOnly) {
            $payload = Join-Path $repo ('out/dev-builds/' + [Guid]::NewGuid().ToString())
            $buildArguments += @('--output', $payload)
        }
        if ($Rebuild) { $buildArguments += '--rebuild' }
        if ($WindowProbe) { $buildArguments += '--window-probe' }
        if ($ViewProbe) { $buildArguments += '--view-probe' }
        if ($TransportTrace) { $buildArguments += '--transport-trace' }
        if ($CollectionProbe) { $buildArguments += '--collection-probe' }
        if ($CharacterProbe) { $buildArguments += '--character-probe' }
        & $python.Exe @buildArguments
        if ($LASTEXITCODE -ne 0) { throw 'The mod could not be generated; nothing was installed.' }
        if ($PrepareOnly) {
            Write-Output 'The mod is ready. Run dev_install.bat with CK3 closed; it will only check and copy it.'
            return
        }
    }
    Install-DevPayload -Payload $payload -Repo $repo -UserDir $UserDir -GameRoot $GameRoot
    $manifest = Get-Content -LiteralPath (Join-Path $payload 'aac-manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($CharacterProbe) {
        Write-Output 'Loading and Alt+D probe installed on disk. Loading in CK3 is not verified yet.'
    } elseif ($CollectionProbe) {
        Write-Output 'To start the probe with the screen reader companion: dev_start_collection_probe.bat.'
        Write-Output 'Collection probe installed. In New Game it will publish identities and change the scenario once; it never starts a campaign.'
    } elseif ($script:DevRelease) {
        Write-Output "Installation finished: Accessible CK3 (No OCR) $($manifest.version) for CK3 $($manifest.game_version). To play, open your screen reader and run start.bat."
    } else {
        Write-Output "Installed $($manifest.version) for CK3 $($manifest.game_version). To start: dev_start.bat (debug mode) or start.bat."
    }
} catch { Exit-DevError $_ } finally {
    # 0.11.0: la instalación copia el mod al perfil, así que la generación sobra. Sin borrarla,
    # out/dev-builds acumuló 470 generaciones de unos 150 MB (43 GB).
    if (-not $script:DevRelease -and $payload -and (Test-Path -LiteralPath $payload)) {
        Remove-Item -LiteralPath $payload -Recurse -Force -ErrorAction SilentlyContinue
    }
}
