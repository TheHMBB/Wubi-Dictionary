# Wubi-Dictionary silent updater for Weasel (Windows)
# Checks GitHub for a newer wubi86_frost.dict.yaml; if changed, downloads,
# validates, backs up the old file, replaces it and redeploys Weasel.
# No change / any error: logs one line and exits quietly.
# Intended to run hidden at logon via Task Scheduler. Network calls retry
# with backoff: at logon the network (or proxy) may not be ready yet, and a
# single failed check would otherwise wait until the next logon.

$ErrorActionPreference = 'Stop'
$RimeDir   = Join-Path $env:APPDATA 'Rime'
$DictName  = 'wubi86_frost.dict.yaml'
$DictPath  = Join-Path $RimeDir $DictName
$StatePath = Join-Path $RimeDir '.wubi-dict-updater-state'
$LogPath   = Join-Path $RimeDir 'wubi-dict-updater.log'
$ApiUrl    = 'https://api.github.com/repos/TheHMBB/Wubi-Dictionary/contents/wubi86_frost.dict.yaml'
$RawUrl    = 'https://raw.githubusercontent.com/TheHMBB/Wubi-Dictionary/main/wubi86_frost.dict.yaml'

function Write-Log($msg) {
    $line = '{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg
    Add-Content -Path $LogPath -Value $line -Encoding UTF8
    # keep log small
    $lines = Get-Content $LogPath -ErrorAction SilentlyContinue
    if ($lines.Count -gt 200) { $lines | Select-Object -Last 200 | Set-Content $LogPath -Encoding UTF8 }
}

try {
    # Only update when the supplement is actually installed and imported.
    if (-not (Test-Path $DictPath)) { exit 0 }
    $mainDict = Join-Path $RimeDir 'wubi86.dict.yaml'
    if (-not (Select-String -Path $mainDict -Pattern 'wubi86_frost' -Quiet)) { exit 0 }

    $headers = @{ 'User-Agent' = 'Wubi-Dictionary-Updater' }
    $remote = $null
    for ($attempt = 1; $attempt -le 4; $attempt++) {
        try {
            $remote = Invoke-RestMethod -Uri $ApiUrl -Headers $headers -TimeoutSec 30
            break
        } catch {
            if ($attempt -eq 4) { throw }
            Start-Sleep -Seconds (60 * $attempt)
        }
    }
    $remoteSha = $remote.sha
    $localSha = if (Test-Path $StatePath) { (Get-Content $StatePath -Raw).Trim() } else { '' }
    if ($remoteSha -eq $localSha) { exit 0 }   # already up to date

    $tmp = Join-Path $env:TEMP 'wubi86_frost.dict.yaml.new'
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        try {
            Invoke-WebRequest -Uri $RawUrl -Headers $headers -OutFile $tmp -TimeoutSec 60
            break
        } catch {
            if ($attempt -eq 3) { throw }
            Start-Sleep -Seconds (60 * $attempt)
        }
    }

    # Validate before touching the live file: header + sane entry count.
    $content = Get-Content $tmp -Raw -Encoding UTF8
    $entries = ([regex]::Matches($content, "`t")).Count
    if ($content -notmatch 'name:\s*wubi86_frost' -or $entries -lt 20000) {
        Write-Log "downloaded file failed validation (entries=$entries), keeping old dictionary"
        Remove-Item $tmp -Force -ErrorAction SilentlyContinue
        exit 0
    }

    Copy-Item $DictPath "$DictPath.bak" -Force
    Move-Item $tmp $DictPath -Force
    Set-Content $StatePath $remoteSha -Encoding ASCII
    Write-Log "dictionary updated to $remoteSha ($entries entries), redeploying"

    # Redeploy Weasel silently.
    $root = (Get-ItemProperty 'Registry::HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Rime\Weasel' -Name WeaselRoot -ErrorAction SilentlyContinue).WeaselRoot
    if (-not $root) {
        $root = (Get-ItemProperty 'Registry::HKEY_LOCAL_MACHINE\SOFTWARE\Rime\Weasel' -Name WeaselRoot -ErrorAction SilentlyContinue).WeaselRoot
    }
    if ($root -and (Test-Path (Join-Path $root 'WeaselDeployer.exe'))) {
        Start-Process (Join-Path $root 'WeaselDeployer.exe') -ArgumentList '/deploy' -WindowStyle Hidden -Wait
        Write-Log 'redeploy finished'
    } else {
        Write-Log 'WeaselDeployer.exe not found; dictionary replaced, deploy manually'
    }
}
catch {
    try { Write-Log "error: $($_.Exception.Message)" } catch {}
    exit 0
}
