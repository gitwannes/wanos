<#
================================================================================
WANOS Sync Script (PowerShell)
--------------------------------------------------------------------------------
ASCII-only file on purpose: Windows PowerShell 5.1 reads .ps1 as system ANSI
unless a UTF-8 BOM is present. UTF-8 arrows/dashes/ellipsis become mojibake and
can inject smart-quotes that break parsing.

Four jobs (rsync over SSH -- no Samba/Z:):

1) MIRROR JOB  - Local repo (or \_lcd-agent / be90webserver)  -->  Pi root (rsync --delete + excludes)
2) STATS / PULL JOB  - Pi  -->  Local (repo YAML Pi-wins; telemetry to StatsDest) [main WanOS only]
3) LOG PULL JOB  - Pi logs  -->  StatsDest (or StatsDest\<LocalLogSubdir>)
4) SESSIONLOG PULL  - Pi RemoteRoot/sessionlog/*  -->  StatsDest (flat) [main WanOS only]

Optional:
   -Lcd       Mirror/pull for LCD Pi only (skip stats/sessionlog; source = \_lcd-agent)
   -Wlw       Mirror/pull for WLW portal on main Pi (skip stats/sessionlog; source = be90webserver)
   -LogCopy   After log pull, copy pulled logs into git docs\logs (main / \_lcd-agent / be90).
              Always on for modes run, pull, and logcopy; dry-run preview with test -Direction pull.

Includes / excludes: helpers/wanos-sync.config.txt
Paths (repo, StatsDest, WLW source): in this .ps1.
Remote host/paths: [PiSsh] / [LcdPiSsh] / [WlwPiSsh] (+ [WlwExtraLogFiles]) in config.

Modes:
   test | run | push | pull | logcopy | codeimport | diff

Switches:
   -Direction <both|push|pull> With run: limit sync scope. With test: both/push = mirror
                               dry-run only; pull = dry-run stats/log/state (no mirror).
   -VerboseSync              Extra diagnostics; LogCopy per-file; WLW STATE every path
   -Wanos                    Main WanOS target (required unless -Lcd or -Wlw; not a default)
   -Lcd                      LCD Pi target (diff / test / run / push / pull / logcopy)
   -Wlw                      WLW / be90webserver target (diff / test / run / push / pull / logcopy)
   -LogCopy                  Git log mirror (forced on for run / pull / logcopy)
   -CodeImportPath <folder>  Required for mode codeimport
   -DiffFile <relpath>       Required for mode diff (repo-relative path)

Usage (prefer helpers\wanos-sync.bat — lists all combinations):
   powershell ... -File helpers\wanos-sync.ps1 -Mode test -Wanos
   powershell ... -File helpers\wanos-sync.ps1 -Mode test -Wanos -Direction push
   powershell ... -File helpers\wanos-sync.ps1 -Mode test -Wanos -Direction pull
   powershell ... -File helpers\wanos-sync.ps1 -Mode push -Wanos
   powershell ... -File helpers\wanos-sync.ps1 -Mode pull -Wanos
   powershell ... -File helpers\wanos-sync.ps1 -Mode run -Wanos -LogCopy
   powershell ... -File helpers\wanos-sync.ps1 -Mode logcopy -Wanos
   powershell ... -File helpers\wanos-sync.ps1 -Mode codeimport -CodeImportPath C:\data\git\wanos\code-import
   powershell ... -File helpers\wanos-sync.ps1 -Mode diff -Wanos -DiffFile automations.auto.yaml
================================================================================
#>

param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("test", "run", "push", "pull", "logcopy", "codeimport", "diff")]
    [string]$Mode,

    [ValidateSet("both", "push", "pull")]
    [string]$Direction = "both",

    [string]$CodeImportPath = "",

    [string]$DiffFile = "",

    # Named VerboseSync (not -Verbose) to avoid clashing with PS common parameters.
    [switch]$VerboseSync,

    [switch]$Wanos,

    [switch]$Lcd,

    [switch]$Wlw,

    [switch]$LogCopy
)

# test: mirror dry-run by default (both/push). Pull jobs only when Direction=pull.
# run: bidirectional unless Direction limits scope. push/pull modes are one-way.
$DoPush = ($Mode -eq "push") `
    -or (($Mode -eq "run") -and ($Direction -in @("both", "push"))) `
    -or (($Mode -eq "test") -and ($Direction -ne "pull"))
$DoPull = ($Mode -eq "pull") `
    -or (($Mode -eq "run") -and ($Direction -in @("both", "pull"))) `
    -or (($Mode -eq "test") -and ($Direction -eq "pull"))

# run and pull always include the git docs\logs copy after log pull
if ($Mode -eq "run" -or $Mode -eq "pull" -or $Mode -eq "logcopy") {
    $LogCopy = $true
}

$ErrorActionPreference = "Stop"
$script:VerboseSync = [bool]$VerboseSync

function Write-SyncVerbose {
    param([string]$Message)
    if ($script:VerboseSync) {
        Write-Host $Message -ForegroundColor DarkGray
    }
}

function Write-SyncJobHeader {
    param([string]$Message)
    Write-Host $Message -ForegroundColor White
}

function Write-SyncSection {
    param([string]$Message)
    Write-Host $Message -ForegroundColor Cyan
}

function Write-SyncDone {
    param([string]$Message)
    Write-Host $Message -ForegroundColor Green
}

function Write-SyncFileLine {
    param([string]$Line)
    if ($Line -match '^deleting |Delete:|\[DRY\] Delete:') {
        Write-Host $Line -ForegroundColor Red
    } else {
        Write-Host $Line -ForegroundColor Yellow
    }
}

# =============================================================================
# PATHS (machine-local)
# =============================================================================

$MirrorSource = "C:\data\git\wanos"
$StatsDest    = "C:\data\OneDrive\data\professional\wanos\logs"
$SyncConfigPath = Join-Path $PSScriptRoot "wanos-sync.config.txt"

# =============================================================================
# CONFIG LOADER
# =============================================================================

function Read-WanosSyncConfig {
    param([string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        throw "Sync config missing: $Path"
    }

    $sectionLists = @{
        "MirrorBootstrapFiles"   = New-Object System.Collections.Generic.List[string]
        "MirrorExcludeDirs"      = New-Object System.Collections.Generic.List[string]
        "MirrorExcludeFiles"     = New-Object System.Collections.Generic.List[string]
        "LfNormalizeExtensions"  = New-Object System.Collections.Generic.List[string]
        "LfNormalizeBasenames"   = New-Object System.Collections.Generic.List[string]
        "StatsInclude"           = New-Object System.Collections.Generic.List[string]
        "StatsRepoPull"          = New-Object System.Collections.Generic.List[string]
    }
    $piSsh = @{
        Host           = "10.32.251.30"
        User           = "wannes"
        RemoteRoot     = "/home/wannes/wanos"
        RemoteLogDir   = "/var/log/wanos"
        LocalLogSubdir = ""
        RemoteGlob     = "wanos*"
    }
    $lcdPiSsh = @{
        Host           = "10.32.251.51"
        User           = "wannes"
        RemoteRoot     = "/home/wannes/wanos"
        RemoteLogDir   = "/var/log/wanos"
        LocalLogSubdir = "lcd-agent"
        RemoteGlob     = "wanos*"
    }
    $wlwPiSsh = @{
        Host           = "10.32.251.30"
        User           = "wannes"
        RemoteRoot     = "/home/wannes/be90webserver"
        RemoteLogDir   = "/var/log/wlw"
        LocalLogSubdir = "wlw"
        RemoteGlob     = "wlw*"
    }
    $wlwExtraLogFiles = New-Object System.Collections.Generic.List[string]
    $wlwSqlitePullFiles = New-Object System.Collections.Generic.List[string]
    $current = $null

    $lineNo = 0
    foreach ($raw in Get-Content -LiteralPath $Path) {
        $lineNo++
        $line = $raw.Trim()
        if ($line.Length -eq 0) { continue }
        if ($line.StartsWith("#")) { continue }

        if ($line -match '^\[([A-Za-z0-9_]+)\]$') {
            $name = $Matches[1]
            if ($name -eq "PiSsh" -or $name -eq "LcdPiSsh" -or $name -eq "WlwPiSsh") {
                $current = $name
                continue
            }
            if ($name -eq "WlwExtraLogFiles") {
                $current = $name
                continue
            }
            if ($name -eq "WlwSqlitePullFiles") {
                $current = $name
                continue
            }
            if (-not $sectionLists.ContainsKey($name)) {
                throw "Unknown config section [$name] at line $lineNo in $Path"
            }
            $current = $name
            continue
        }

        if ($null -eq $current) {
            throw "Config value before any [Section] at line $lineNo in $Path : $line"
        }

        if ($line -match '^(.*?)\s+#') {
            $line = $Matches[1].Trim()
            if ($line.Length -eq 0) { continue }
        }

        if ($current -eq "PiSsh" -or $current -eq "LcdPiSsh" -or $current -eq "WlwPiSsh") {
            if ($line -notmatch '^([A-Za-z0-9_]+)=(.*)$') {
                throw "$current expects key=value at line $lineNo in $Path : $line"
            }
            $key = $Matches[1]
            $val = $Matches[2].Trim()
            $target = if ($current -eq "PiSsh") {
                $piSsh
            } elseif ($current -eq "LcdPiSsh") {
                $lcdPiSsh
            } else {
                $wlwPiSsh
            }
            if (-not $target.ContainsKey($key)) {
                throw "Unknown $current key '$key' at line $lineNo in $Path"
            }
            $target[$key] = $val
            continue
        }

        if ($current -eq "WlwExtraLogFiles") {
            [void]$wlwExtraLogFiles.Add($line)
            continue
        }

        if ($current -eq "WlwSqlitePullFiles") {
            [void]$wlwSqlitePullFiles.Add($line)
            continue
        }

        [void]$sectionLists[$current].Add($line)
    }

    foreach ($key in @(
            "MirrorExcludeDirs",
            "MirrorExcludeFiles",
            "LfNormalizeExtensions",
            "LfNormalizeBasenames",
            "StatsInclude",
            "StatsRepoPull"
        )) {
        if ($sectionLists[$key].Count -eq 0) {
            throw "Config section [$key] is empty in $Path"
        }
    }

    if ([string]::IsNullOrWhiteSpace($piSsh.RemoteRoot)) {
        throw "PiSsh RemoteRoot is required in $Path"
    }
    if ([string]::IsNullOrWhiteSpace($lcdPiSsh.RemoteRoot)) {
        throw "LcdPiSsh RemoteRoot is required in $Path"
    }
    if ([string]::IsNullOrWhiteSpace($wlwPiSsh.RemoteRoot)) {
        throw "WlwPiSsh RemoteRoot is required in $Path"
    }

    return @{
        MirrorBootstrapFiles  = @($sectionLists["MirrorBootstrapFiles"])
        MirrorExcludeDirs     = @($sectionLists["MirrorExcludeDirs"])
        MirrorExcludeFiles    = @($sectionLists["MirrorExcludeFiles"])
        LfNormalizeExtensions = @($sectionLists["LfNormalizeExtensions"])
        LfNormalizeBasenames  = @($sectionLists["LfNormalizeBasenames"])
        StatsInclude          = @($sectionLists["StatsInclude"])
        StatsRepoPull         = @($sectionLists["StatsRepoPull"])
        PiSsh                 = $piSsh
        LcdPiSsh              = $lcdPiSsh
        WlwPiSsh              = $wlwPiSsh
        WlwExtraLogFiles      = @($wlwExtraLogFiles)
        WlwSqlitePullFiles    = @($wlwSqlitePullFiles)
    }
}

Write-SyncVerbose "Loading sync config: $SyncConfigPath"
$SyncConfig = Read-WanosSyncConfig -Path $SyncConfigPath
$MirrorBootstrapFiles   = $SyncConfig.MirrorBootstrapFiles
$MirrorExcludeDirs      = $SyncConfig.MirrorExcludeDirs
$MirrorExcludeFiles     = $SyncConfig.MirrorExcludeFiles
$LfNormalizeExtensions  = $SyncConfig.LfNormalizeExtensions
$LfNormalizeBasenames   = $SyncConfig.LfNormalizeBasenames
$StatsInclude           = $SyncConfig.StatsInclude
$StatsRepoPull          = $SyncConfig.StatsRepoPull
$PiSsh                  = $SyncConfig.PiSsh
$LcdPiSsh               = $SyncConfig.LcdPiSsh
$WlwPiSsh               = $SyncConfig.WlwPiSsh
$WlwExtraLogFiles       = $SyncConfig.WlwExtraLogFiles
$WlwSqlitePullFiles     = $SyncConfig.WlwSqlitePullFiles

# P2: main / lcd / wlw all use [MirrorExcludeDirs] / [MirrorExcludeFiles] from config.
# Pi helpers/wlw-sync.sh reads the same file. No bare "bootstrap" exclude.
# P4: [LfNormalizeExtensions] / [LfNormalizeBasenames] — PC-only; one set for all repos.

$LcdMirrorSource = Join-Path $MirrorSource "_lcd-agent"
# Sibling repo (not under wanos). Product locks: be90webserver docs/wlw-sync.md
$WlwMirrorSource = "C:\data\git\be90webserver"
$GitLogCopyDestMain = Join-Path $MirrorSource "docs\logs"
$GitLogCopyDestLcd  = Join-Path $LcdMirrorSource "docs\logs"
$GitLogCopyDestWlw  = Join-Path $WlwMirrorSource "docs\logs"

Write-SyncVerbose ("  MirrorBootstrapFiles: {0}" -f $MirrorBootstrapFiles.Count)
Write-SyncVerbose ("  MirrorExcludeDirs : {0}" -f $MirrorExcludeDirs.Count)
Write-SyncVerbose ("  MirrorExcludeFiles: {0}" -f $MirrorExcludeFiles.Count)
Write-SyncVerbose ("  LfNormalizeExtensions: {0}" -f $LfNormalizeExtensions.Count)
Write-SyncVerbose ("  LfNormalizeBasenames: {0}" -f $LfNormalizeBasenames.Count)
Write-SyncVerbose ("  StatsInclude      : {0}" -f $StatsInclude.Count)
Write-SyncVerbose ("  StatsRepoPull     : {0}" -f $StatsRepoPull.Count)
Write-SyncVerbose ("  PiSsh             : {0}@{1}:{2}" -f $PiSsh.User, $PiSsh.Host, $PiSsh.RemoteRoot)
Write-SyncVerbose ("  LcdPiSsh          : {0}@{1}:{2}" -f $LcdPiSsh.User, $LcdPiSsh.Host, $LcdPiSsh.RemoteRoot)
Write-SyncVerbose ("  WlwPiSsh          : {0}@{1}:{2}" -f $WlwPiSsh.User, $WlwPiSsh.Host, $WlwPiSsh.RemoteRoot)
Write-SyncVerbose ("  WlwExtraLogFiles  : {0}" -f $WlwExtraLogFiles.Count)
Write-SyncVerbose ("  WlwSqlitePullFiles: {0}" -f $WlwSqlitePullFiles.Count)
Write-SyncVerbose ("  Lcd / Wlw / LogCopy : {0} / {1} / {2}" -f [bool]$Lcd, [bool]$Wlw, [bool]$LogCopy)
Write-SyncVerbose ""

# =============================================================================
# PATH / TOOL HELPERS
# =============================================================================

function Assert-PathExists {
    param(
        [string]$Path,
        [string]$Description,
        [int]$ExitCode = 10
    )
    if (-not (Test-Path -LiteralPath $Path)) {
        Write-Error "Required path missing: $Description --> $Path"
        exit $ExitCode
    }
}

function Ensure-Directory {
    param(
        [string]$Path,
        [switch]$DryRun
    )
    if (Test-Path -LiteralPath $Path) { return }
    if ($DryRun) {
        Write-SyncVerbose "[DRY] Would create directory: $Path"
    } else {
        New-Item -ItemType Directory -Path $Path -Force | Out-Null
        Write-SyncVerbose "Created directory: $Path"
    }
}

function Get-RelativePath {
    param(
        [string]$Root,
        [string]$FullPath
    )
    $rootNorm = $Root.TrimEnd("\", "/")
    $fullNorm = $FullPath
    if ($fullNorm.Length -le $rootNorm.Length) { return "" }
    return $fullNorm.Substring($rootNorm.Length).TrimStart("\", "/")
}

function Test-NameMatchesAny {
    param(
        [string]$Name,
        [string[]]$Patterns
    )
    foreach ($pattern in $Patterns) {
        if ($Name -like $pattern) { return $true }
    }
    return $false
}

function Test-MirrorExcluded {
    param(
        [string]$RelativePath,
        [string]$FileName,
        [string[]]$ExcludeDirPatterns,
        [string[]]$ExcludeFilePatterns
    )

    if ($FileName -and (Test-NameMatchesAny -Name $FileName -Patterns $ExcludeFilePatterns)) {
        return $true
    }

    $segments = $RelativePath -split "[\\/]" | Where-Object { $_ -ne "" }
    foreach ($segment in $segments) {
        if (Test-NameMatchesAny -Name $segment -Patterns $ExcludeDirPatterns) {
            return $true
        }
    }
    return $false
}

function Get-ItemOrNull {
    param([string]$Path)
    return Get-Item -LiteralPath $Path -ErrorAction SilentlyContinue
}

# C:\data\foo -> /c/data/foo  (MSYS2 / Scoop rsync-msys2)
function ConvertTo-RsyncLocalPath {
    param([string]$WindowsPath)

    $full = [System.IO.Path]::GetFullPath($WindowsPath)
    if ($full -match '^([A-Za-z]):\\(.*)$') {
        $drive = $Matches[1].ToLowerInvariant()
        $rest = ($Matches[2] -replace '\\', '/')
        return "/{0}/{1}" -f $drive, $rest.TrimEnd('/')
    }
    return ($full -replace '\\', '/')
}

function Initialize-RsyncEnvironment {
    $candidates = @(
        (Join-Path $env:USERPROFILE "scoop\shims"),
        (Join-Path $env:USERPROFILE "scoop\apps\git\current\usr\bin")
    )
    foreach ($dir in $candidates) {
        if (Test-Path -LiteralPath $dir) {
            # Always prepend. If git usr\bin is already later on PATH, Windows
            # OpenSSH in System32 stays first and MSYS rsync resets the stream.
            $env:Path = "{0};{1}" -f $dir, $env:Path
        }
    }
    # Avoid MSYS rewriting Windows paths / eating drive letters in args
    $env:MSYS_NO_PATHCONV = "1"
}

function Get-RsyncSshExe {
    # Scoop git usr\bin ssh -- same MSYS runtime as rsync-msys2.
    # Windows OpenSSH (System32) + MSYS rsync: safe_read 4 bytes / connection reset.
    if ($script:RsyncSshExe -and (Test-Path -LiteralPath $script:RsyncSshExe)) {
        return $script:RsyncSshExe
    }
    $candidate = Join-Path $env:USERPROFILE "scoop\apps\git\current\usr\bin\ssh.exe"
    if (-not (Test-Path -LiteralPath $candidate)) {
        Write-Error ("MSYS ssh not found (required by rsync-msys2). Expected: {0}. See docs\wanos-sync.md." -f $candidate)
        exit 21
    }
    $script:RsyncSshExe = $candidate
    return $script:RsyncSshExe
}

function Assert-RsyncAvailable {
    Initialize-RsyncEnvironment
    $cmd = Get-Command rsync -ErrorAction SilentlyContinue
    if (-not $cmd) {
        Write-Error "rsync not found on PATH. See docs\wanos-sync.md (Scoop rsync-msys2 + Git usr\bin)."
        exit 20
    }
    $ssh = Get-RsyncSshExe
    Write-SyncVerbose ("rsync: {0}" -f $cmd.Source)
    Write-SyncVerbose ("ssh:   {0}" -f $ssh)
}

function Get-SshRsyncShellArg {
    # Full path: do not let rsync -e ssh pick Windows OpenSSH.
    # LogLevel=ERROR hides OpenSSH post-quantum banner noise on LAN.
    $sshUnix = ConvertTo-RsyncLocalPath -WindowsPath (Get-RsyncSshExe)
    if ($sshUnix -match '\s') {
        $sshUnix = '"{0}"' -f $sshUnix
    }
    return "{0} -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -o LogLevel=ERROR" -f $sshUnix
}

function Get-RemoteSpec {
    param(
        [hashtable]$Ssh,
        [string]$RemotePath
    )
    $path = $RemotePath.TrimEnd("/")
    return "{0}@{1}:{2}" -f $Ssh.User, $Ssh.Host, $path
}

function Test-RemoteFileExists {
    param(
        [hashtable]$Ssh,
        [string]$RemoteFilePath
    )
    $remote = "{0}@{1}" -f $Ssh.User, $Ssh.Host
    # Single remote argv: test -f '<path>' (path embedded; Pi paths have no single quotes)
    $script = "test -f '$RemoteFilePath' && echo yes || echo no"
    $out = & (Get-RsyncSshExe) -o BatchMode=yes -o ConnectTimeout=10 -o LogLevel=ERROR $remote $script 2>$null
    return ($out -match "yes")
}

function Test-RemoteDirExists {
    param(
        [hashtable]$Ssh,
        [string]$RemoteDirPath
    )
    $remote = "{0}@{1}" -f $Ssh.User, $Ssh.Host
    $script = "test -d '$RemoteDirPath' && echo yes || echo no"
    $out = & (Get-RsyncSshExe) -o BatchMode=yes -o ConnectTimeout=10 -o LogLevel=ERROR $remote $script 2>$null
    return ($out -match "yes")
}

function Test-RemoteGlobHasMatches {
    param(
        [hashtable]$Ssh,
        [string]$RemoteDirPath,
        [string]$Glob
    )
    # Empty dir or no matches: rsync link_stat on the glob fails - soft-skip instead.
    $remote = "{0}@{1}" -f $Ssh.User, $Ssh.Host
    $dir = $RemoteDirPath.TrimEnd("/")
    $pattern = "{0}/{1}" -f $dir, $Glob
    # If the glob matches nothing, $1 stays the literal pattern and -e fails.
    $script = ('set -- {0}; if [ -e "$1" ]; then echo yes; else echo no; fi' -f $pattern)
    $out = & (Get-RsyncSshExe) -o BatchMode=yes -o ConnectTimeout=10 -o LogLevel=ERROR $remote $script 2>$null
    return ($out -match "yes")
}

function Get-RemoteGlobFiles {
    param(
        [hashtable]$Ssh,
        [string]$RemoteGlobPath
    )
    # Expand a remote shell glob to absolute paths (one per line). No matches -> empty.
    $remote = "{0}@{1}" -f $Ssh.User, $Ssh.Host
    $pattern = $RemoteGlobPath.Trim()
    # If the glob matches nothing, $1 stays the literal pattern - treat as empty.
    # Use echo (not printf "%s\n"): Windows OpenSSH + PowerShell often eats the backslash,
    # so remote output became "...sqln/var/lib/..." (literal n between paths).
    $script = ('set -- {0}; if [ -e "$1" ]; then for f; do echo "$f"; done; fi' -f $pattern)
    $out = & (Get-RsyncSshExe) -o BatchMode=yes -o ConnectTimeout=10 -o LogLevel=ERROR $remote $script 2>$null
    $files = @()
    if ($null -eq $out) { return $files }
    # ssh may return string[] or one multi-line string; also repair legacy "extn/" joins.
    $lines = @()
    foreach ($chunk in @($out)) {
        if ($null -eq $chunk) { continue }
        $text = [string]$chunk
        # Repair: .sqln/ .zipn/ .jsonn/ .sqliten/ -> extension + real path boundary
        $text = [regex]::Replace($text, '\.(sqlite|sql|zip|json)n/', '.$1/')
        $parts = @()
        if ($text.Contains("`n") -or $text.Contains("`r")) {
            $parts = @($text -split "`r?`n")
        } elseif ($text -match '/var/.+/var/') {
            # Still concatenated absolute paths - split before each /var/
            $parts = [regex]::Split($text, '(?=/var/)')
        } else {
            $parts = @($text)
        }
        foreach ($part in $parts) {
            if (-not [string]::IsNullOrWhiteSpace($part)) {
                $lines += $part
            }
        }
    }
    foreach ($line in $lines) {
        $p = [string]$line
        if ([string]::IsNullOrWhiteSpace($p)) { continue }
        $files += $p.Trim()
    }
    return $files
}

function Assert-SshAvailable {
    Initialize-RsyncEnvironment
    Get-RsyncSshExe | Out-Null
}

function Get-SafeDiffRelativePath {
    param([string]$RelativePath)

    if ([string]::IsNullOrWhiteSpace($RelativePath)) {
        throw "Diff path is required (repo-relative file path)."
    }

    $trimmed = $RelativePath.Trim()
    if ($trimmed -match '^[a-zA-Z]:[\\/]' -or $trimmed.StartsWith("\\")) {
        throw "Diff path must be repo-relative, not absolute: $RelativePath"
    }
    if ($trimmed -match '\.\.') {
        throw "Diff path must not contain '..': $RelativePath"
    }

    return ($trimmed -replace '\\', '/').TrimStart('/')
}

function Test-PathUnderRoot {
    param(
        [string]$FullPath,
        [string]$RootPath
    )
    $full = [System.IO.Path]::GetFullPath($FullPath)
    $root = [System.IO.Path]::GetFullPath($RootPath).TrimEnd('\', '/')
    if ($full -eq $root) { return $true }
    $prefix = $root + [System.IO.Path]::DirectorySeparatorChar
    return $full.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)
}

function Test-IsBinaryDiffFile {
    param(
        [string]$FileName,
        [byte[]]$Bytes
    )

    $binaryExtensions = @(
        ".db", ".pyc", ".pyo", ".zip", ".gz", ".png", ".jpg", ".jpeg", ".gif",
        ".ico", ".woff", ".woff2", ".exe", ".dll", ".so", ".pdf", ".bin"
    )
    $lowerName = $FileName.ToLowerInvariant()
    foreach ($ext in $binaryExtensions) {
        if ($lowerName.EndsWith($ext)) { return $true }
    }

    if ($null -eq $Bytes -or $Bytes.Length -eq 0) { return $false }

    $scan = [Math]::Min($Bytes.Length, 8192)
    for ($i = 0; $i -lt $scan; $i++) {
        if ($Bytes[$i] -eq 0) { return $true }
    }
    return $false
}

function Get-NormalizedTextFromBytes {
    param([byte[]]$Bytes)

    if ($null -eq $Bytes -or $Bytes.Length -eq 0) {
        return ""
    }

    try {
        $text = [System.Text.Encoding]::UTF8.GetString($Bytes)
    } catch {
        $text = [System.Text.Encoding]::Default.GetString($Bytes)
    }

    if ($text.Length -gt 0 -and [int][char]$text[0] -eq 0xFEFF) {
        $text = $text.Substring(1)
    }

    return ($text -replace "`r`n", "`n" -replace "`r", "`n")
}

function Get-RemoteFileBytes {
    param(
        [hashtable]$Ssh,
        [string]$RemoteFilePath
    )

    $remote = "{0}@{1}" -f $Ssh.User, $Ssh.Host
    $script = "cat '$RemoteFilePath'"
    $sshExe = Get-RsyncSshExe

    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $sshExe
    $psi.Arguments = "-o BatchMode=yes -o ConnectTimeout=10 -o LogLevel=ERROR $remote $script"
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true

    $proc = [System.Diagnostics.Process]::Start($psi)
    if ($null -eq $proc) {
        throw "Failed to start ssh for remote read: $RemoteFilePath"
    }

    $stdout = $proc.StandardOutput.BaseStream
    $ms = New-Object System.IO.MemoryStream
    $stdout.CopyTo($ms)
    $proc.WaitForExit()

    $stderr = $proc.StandardError.ReadToEnd()
    if ($proc.ExitCode -ne 0) {
        throw ("Remote read failed for {0} (ssh exit {1}): {2}" -f $RemoteFilePath, $proc.ExitCode, $stderr.Trim())
    }

    return $ms.ToArray()
}

function Invoke-WanosFileDiff {
    param(
        [string]$RelativePath,
        [string]$LocalRoot,
        [hashtable]$Ssh
    )

    Write-SyncJobHeader "=== DIFF (PC vs Pi, normalized text) ==="

    $rel = Get-SafeDiffRelativePath -RelativePath $RelativePath
    $localPath = Join-Path $LocalRoot ($rel -replace '/', '\')
    $remoteRoot = $Ssh.RemoteRoot.TrimEnd("/")
    $remotePath = "{0}/{1}" -f $remoteRoot, $rel

    Write-SyncVerbose ("Local root : {0}" -f $LocalRoot)
    Write-SyncVerbose ("Local file : {0}" -f $localPath)
    Write-SyncVerbose ("Remote     : {0}@{1}:{2}" -f $Ssh.User, $Ssh.Host, $remotePath)

    if (-not (Test-PathUnderRoot -FullPath $localPath -RootPath $LocalRoot)) {
        throw "Diff path escapes local root: $RelativePath"
    }

    $localExists = Test-Path -LiteralPath $localPath -PathType Leaf
    $remoteExists = Test-RemoteFileExists -Ssh $Ssh -RemoteFilePath $remotePath

    if (-not $localExists -and -not $remoteExists) {
        Write-Host ("Missing from both: {0}" -f $rel) -ForegroundColor DarkYellow
        Write-Host ("  PC : {0}" -f $localPath)
        Write-Host ("  Pi : {0}" -f $remotePath)
        return 0
    }
    if ($localExists -and -not $remoteExists) {
        Write-Host ("Only on PC: {0}" -f $rel) -ForegroundColor Cyan
        Write-Host ("  Local: {0}" -f $localPath)
        return 0
    }
    if (-not $localExists -and $remoteExists) {
        Write-Host ("Only on Pi: {0}" -f $rel) -ForegroundColor Cyan
        Write-Host ("  Remote: {0}" -f $remotePath)
        return 0
    }

    $localBytes = [System.IO.File]::ReadAllBytes($localPath)
    $remoteBytes = Get-RemoteFileBytes -Ssh $Ssh -RemoteFilePath $remotePath
    $fileName = Split-Path -Leaf $localPath

    $localBinary = Test-IsBinaryDiffFile -FileName $fileName -Bytes $localBytes
    $remoteBinary = Test-IsBinaryDiffFile -FileName $fileName -Bytes $remoteBytes
    if ($localBinary -or $remoteBinary) {
        $sameBytes = ($localBytes.Length -eq $remoteBytes.Length)
        if ($sameBytes -and $localBytes.Length -gt 0) {
            for ($i = 0; $i -lt $localBytes.Length; $i++) {
                if ($localBytes[$i] -ne $remoteBytes[$i]) {
                    $sameBytes = $false
                    break
                }
            }
        }
        Write-Host ("Binary - not diffed: {0}" -f $rel) -ForegroundColor Yellow
        Write-Host ("  PC size : {0} bytes" -f $localBytes.Length)
        Write-Host ("  Pi size : {0} bytes" -f $remoteBytes.Length)
        if ($sameBytes) {
            Write-Host "  Same byte content." -ForegroundColor Green
            return 0
        }
        Write-Host "  Different byte content." -ForegroundColor Yellow
        return 1
    }

    $localNorm = Get-NormalizedTextFromBytes -Bytes $localBytes
    $remoteNorm = Get-NormalizedTextFromBytes -Bytes $remoteBytes

    if ($localNorm -ceq $remoteNorm) {
        Write-SyncDone ("Same (normalized text): {0}" -f $rel)
        return 0
    }

    Write-Host ("Different (normalized text): {0}" -f $rel) -ForegroundColor Yellow

    $gitCmd = Get-Command git -ErrorAction SilentlyContinue
    if (-not $gitCmd) {
        Write-Host "git not found - cannot show unified diff." -ForegroundColor DarkYellow
        return 1
    }

    $utf8NoBom = [System.Text.UTF8Encoding]::new($false)
    $relForward = $rel -replace '\\', '/'
    $tempRoot = Join-Path $env:TEMP ("wanos-diff-{0}" -f [Guid]::NewGuid().ToString("N"))
    $tempLocal = Join-Path $tempRoot ("PC\{0}" -f ($relForward -replace '/', '\'))
    $tempRemote = Join-Path $tempRoot ("Pi\{0}" -f ($relForward -replace '/', '\'))
    try {
        foreach ($path in @($tempLocal, $tempRemote)) {
            $parent = Split-Path -Parent $path
            if (-not (Test-Path -LiteralPath $parent)) {
                New-Item -ItemType Directory -Path $parent -Force | Out-Null
            }
        }
        [System.IO.File]::WriteAllText($tempLocal, $localNorm, $utf8NoBom)
        [System.IO.File]::WriteAllText($tempRemote, $remoteNorm, $utf8NoBom)
        # git diff --no-index does not support --label on Windows; use PC/ vs Pi/ tree paths.
        $pathPc = "PC/{0}" -f $relForward
        $pathPi = "Pi/{0}" -f $relForward
        $gitArgs = @(
            "-c", "core.autocrlf=false",
            "diff", "--no-index",
            "--no-prefix",
            "--",
            $pathPc,
            $pathPi
        )
        Push-Location -LiteralPath $tempRoot
        try {
            & git @gitArgs 2>&1 | ForEach-Object {
                if ($_ -is [System.Management.Automation.ErrorRecord]) {
                    Write-Host $_.ToString()
                } else {
                    Write-Host $_
                }
            }
        } finally {
            Pop-Location
        }
        # git diff exits 1 when files differ; ignore that exit code here.
    } finally {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }

    return 1
}

function ConvertTo-RsyncExcludeArgs {
    param(
        [string[]]$ExcludeDirs,
        [string[]]$ExcludeFiles
    )

    # Use --exclude=PATTERN (one argv). Bare "*" / "*.db" as separate argv is
    # expanded by MSYS runtime and breaks rsync ("Unexpected remote arg").
    $args = New-Object System.Collections.Generic.List[string]
    foreach ($d in $ExcludeDirs) {
        if ($d -match '[\*\?\[]') {
            [void]$args.Add(("--exclude={0}" -f $d))
        } else {
            [void]$args.Add(("--exclude={0}/" -f $d.TrimEnd('/', '\')))
        }
    }
    foreach ($f in $ExcludeFiles) {
        [void]$args.Add(("--exclude={0}" -f $f))
    }
    return @($args)
}

function Test-RsyncNoiseLine {
    param([string]$Line)

    if ([string]::IsNullOrWhiteSpace($Line)) { return $true }
    if ($Line -match '^\*\*') { return $true }
    if ($Line -match 'post-quantum|store now, decrypt|server may need to be upgraded') { return $true }
    if ($Line -match '^(sending|receiving) incremental file list') { return $true }
    if ($Line -match '^receiving file list') { return $true }
    if ($Line -match '^sent \d+') { return $true }
    if ($Line -match '^total size is') { return $true }
    if ($Line -eq './') { return $true }
    # Directory-only markers from rsync -a (keep "deleting dir/" though)
    if ($Line -match '/$' -and $Line -notmatch '^deleting ') { return $true }
    return $false
}

function Invoke-Rsync {
    param(
        [string[]]$RsyncArgs,
        [string]$FailMessage,
        # When set: do not print transfer file lines (caller decides). Noise still goes to verbose.
        # Returns string[] of non-noise transfer lines (empty if none). Only returns when CaptureOnly
        # so PS does not echo the array again after Write-SyncFileLine (duplicate lines).
        [switch]$CaptureOnly
    )

    Write-SyncVerbose ("rsync {0}" -f ($RsyncArgs -join " "))
    $raw = & rsync.exe @RsyncArgs 2>&1
    $rc = $LASTEXITCODE

    # Dedupe: MSYS rsync under 2>&1 can yield the same name on stdout and as ErrorRecord.
    $seen = @{}
    $transferLines = New-Object System.Collections.Generic.List[string]
    foreach ($item in @($raw)) {
        if ($null -eq $item) { continue }
        $text = if ($item -is [System.Management.Automation.ErrorRecord]) {
            $item.ToString()
        } else {
            "$item"
        }
        $text = $text.TrimEnd()
        $isNoise = Test-RsyncNoiseLine -Line $text
        if ($isNoise) {
            if ($script:VerboseSync) {
                Write-Host $text -ForegroundColor DarkGray
            }
            continue
        }
        if ($seen.ContainsKey($text)) { continue }
        $seen[$text] = $true
        [void]$transferLines.Add($text)
        if (-not $CaptureOnly) {
            Write-SyncFileLine -Line $text
        }
    }

    if ($rc -ne 0) {
        throw ("{0} (rsync exit {1})" -f $FailMessage, $rc)
    }
    if ($CaptureOnly) {
        return ,@($transferLines.ToArray())
    }
}

# =============================================================================
# NORMALIZE text (CRLF --> LF, UTF-8 no BOM)
# =============================================================================

# Returns $true when the file needed CRLF-->LF (converted, or would convert on dry-run).
function ConvertTo-LfTextFileIfNeeded {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    $bytes = [System.IO.File]::ReadAllBytes($Path)

    try {
        $text = [System.Text.Encoding]::UTF8.GetString($bytes)
    } catch {
        $text = [System.Text.Encoding]::Default.GetString($bytes)
    }

    if ($text.Length -gt 0 -and [int][char]$text[0] -eq 0xFEFF) {
        $text = $text.Substring(1)
    }

    $newText = $text -replace "`r`n", "`n" -replace "`r", "`n"

    if ($newText -ne $text) {
        if ($script:VerboseSync) {
            Write-Host "Converted CRLF-->LF: $Path" -ForegroundColor Yellow
        }
        if (-not $script:DryRun) {
            [System.IO.File]::WriteAllText($Path, $newText, [System.Text.UTF8Encoding]::new($false))
        }
        return $true
    }

    Write-SyncVerbose "Already LF: $Path"
    return $false
}

function Normalize-LfDeployText {
    param(
        [string[]]$Dirs,
        [string[]]$Extensions,
        [string[]]$Basenames,
        # Same patterns as the rsync mirror - skip docs/logs and other non-deploy paths.
        [string[]]$ExcludeDirs,
        [string[]]$ExcludeFiles,
        [switch]$Recurse
    )

    $extLabel = ($Extensions | ForEach-Object {
            $e = $_.ToLowerInvariant()
            if (-not $e.StartsWith(".")) { $e = "." + $e }
            "*" + $e
        }) -join ", "
    $baseLabel = if ($Basenames -and $Basenames.Count -gt 0) {
        " + basenames " + (($Basenames) -join ", ")
    } else {
        ""
    }
    if ($script:VerboseSync) {
        Write-Host ("=== NORMALIZE text (CRLF --> LF): {0}{1} ===" -f $extLabel, $baseLabel) -ForegroundColor White
    } else {
        Write-Host "=== NORMALIZE text (CRLF --> LF) ===" -ForegroundColor White
    }

    $extSet = @{}
    foreach ($e in $Extensions) {
        $key = $e.ToLowerInvariant()
        if (-not $key.StartsWith(".")) { $key = "." + $key }
        $extSet[$key] = $true
    }

    $baseSet = @{}
    foreach ($b in $Basenames) {
        if ([string]::IsNullOrWhiteSpace($b)) { continue }
        $baseSet[$b.ToLowerInvariant()] = $true
    }

    if ($null -eq $ExcludeDirs) { $ExcludeDirs = @() }
    if ($null -eq $ExcludeFiles) { $ExcludeFiles = @() }

    $changed = 0
    foreach ($dir in $Dirs) {
        if (-not (Test-Path -LiteralPath $dir)) {
            Write-Warning "Skipping missing directory: $dir"
            continue
        }

        $root = (Resolve-Path -LiteralPath $dir).Path
        $childArgs = @{
            LiteralPath = $root
            File        = $true
            ErrorAction = "SilentlyContinue"
        }
        if ($Recurse) { $childArgs["Recurse"] = $true }

        foreach ($file in @(Get-ChildItem @childArgs)) {
            $relative = Get-RelativePath -Root $root -FullPath $file.FullName
            if (Test-MirrorExcluded -RelativePath $relative -FileName $file.Name `
                    -ExcludeDirPatterns $ExcludeDirs -ExcludeFilePatterns $ExcludeFiles) {
                Write-SyncVerbose ("Skip normalize (mirror exclude): {0}" -f $relative)
                continue
            }

            $ext = $file.Extension.ToLowerInvariant()
            $nameKey = $file.Name.ToLowerInvariant()
            if (-not $extSet.ContainsKey($ext) -and -not $baseSet.ContainsKey($nameKey)) {
                continue
            }

            if (ConvertTo-LfTextFileIfNeeded -Path $file.FullName) {
                $changed++
            }
        }
    }

    if ($script:DryRun) {
        Write-Host ("Would normalize {0} file(s) (CRLF-->LF)." -f $changed) -ForegroundColor Yellow
    } else {
        Write-Host ("Normalized {0} file(s) (CRLF-->LF)." -f $changed) -ForegroundColor Yellow
    }
}

# =============================================================================
# LOCAL MIRROR (codeimport only -- no SSH)
# =============================================================================

function Invoke-WanosLocalMirrorJob {
    param(
        [string]$Source,
        [string]$Dest,
        [string[]]$ExcludeDirs,
        [string[]]$ExcludeFiles,
        [switch]$DryRun
    )

    Write-SyncJobHeader "=== LOCAL MIRROR (Local --> CodeImport folder) ==="
    Write-SyncVerbose "Source: $Source"
    Write-SyncVerbose "Dest:   $Dest"

    if (-not (Test-Path -LiteralPath $Source)) {
        throw "Mirror source missing: $Source"
    }

    Ensure-Directory -Path $Dest -DryRun:$DryRun
    if ($DryRun -and -not (Test-Path -LiteralPath $Dest)) {
        Write-Host "[DRY] Dest missing - skipping walk" -ForegroundColor DarkYellow
        return
    }

    $sourceRoot = (Resolve-Path -LiteralPath $Source).Path
    $destRoot   = (Resolve-Path -LiteralPath $Dest).Path

    Get-ChildItem -LiteralPath $sourceRoot -Recurse -File -Force -ErrorAction SilentlyContinue | ForEach-Object {
        $src = $_
        $relative = Get-RelativePath -Root $sourceRoot -FullPath $src.FullName

        if (Test-MirrorExcluded -RelativePath $relative -FileName $src.Name `
                -ExcludeDirPatterns $ExcludeDirs -ExcludeFilePatterns $ExcludeFiles) {
            return
        }

        $destPath = Join-Path $destRoot $relative
        $destFile = Get-ItemOrNull -Path $destPath
        $shouldCopy = $true
        if ($destFile) {
            $delta = ($src.LastWriteTimeUtc - $destFile.LastWriteTimeUtc).TotalSeconds
            $shouldCopy = ($delta -gt 2)
        }

        if ($shouldCopy) {
            if ($DryRun) {
                Write-SyncFileLine -Line ("[DRY] Copy: {0}" -f $relative)
            } else {
                $destDir = Split-Path -Parent $destPath
                if (-not (Test-Path -LiteralPath $destDir)) {
                    New-Item -ItemType Directory -Path $destDir -Force | Out-Null
                }
                Copy-Item -LiteralPath $src.FullName -Destination $destPath -Force
                Write-SyncFileLine -Line ("Copy: {0}" -f $relative)
            }
        }
    }

    if (-not (Test-Path -LiteralPath $destRoot)) { return }

    Get-ChildItem -LiteralPath $destRoot -Recurse -File -Force -ErrorAction SilentlyContinue | ForEach-Object {
        $dest = $_
        $relative = Get-RelativePath -Root $destRoot -FullPath $dest.FullName

        if (Test-MirrorExcluded -RelativePath $relative -FileName $dest.Name `
                -ExcludeDirPatterns $ExcludeDirs -ExcludeFilePatterns $ExcludeFiles) {
            return
        }

        $srcPath = Join-Path $sourceRoot $relative
        if (-not (Test-Path -LiteralPath $srcPath)) {
            if ($DryRun) {
                Write-SyncFileLine -Line ("[DRY] Delete: {0}" -f $relative)
            } else {
                Remove-Item -LiteralPath $dest.FullName -Force
                Write-SyncFileLine -Line ("Delete: {0}" -f $relative)
            }
        }
    }
}

# =============================================================================
# JOB 0 - BOOTSTRAP (Local --> Pi when remote file missing)
# =============================================================================

function Invoke-WanosBootstrapPushJob {
    param(
        [string]$Source,
        [hashtable]$Ssh,
        [string[]]$BootstrapFiles,
        [switch]$DryRun
    )

    if ($BootstrapFiles.Count -eq 0) {
        return
    }

    Write-SyncJobHeader "=== BOOTSTRAP (Local --> Pi when missing) ==="
    $remoteRoot = $Ssh.RemoteRoot.TrimEnd("/")
    $sshShell = Get-SshRsyncShellArg
    $repoLocal = ConvertTo-RsyncLocalPath -WindowsPath $Source
    if (-not $repoLocal.EndsWith("/")) { $repoLocal = $repoLocal + "/" }

    foreach ($name in $BootstrapFiles) {
        $localPath = Join-Path $Source $name
        if (-not (Test-Path -LiteralPath $localPath)) {
            Write-Host ("Bootstrap skip (missing locally): {0}" -f $name) -ForegroundColor DarkYellow
            continue
        }

        $remoteFilePath = "{0}/{1}" -f $remoteRoot, $name
        if (Test-RemoteFileExists -Ssh $Ssh -RemoteFilePath $remoteFilePath) {
            Write-SyncVerbose ("Bootstrap skip (exists on Pi): {0}" -f $name)
            continue
        }

        $remoteFile = Get-RemoteSpec -Ssh $Ssh -RemotePath $remoteFilePath
        $args = New-Object System.Collections.Generic.List[string]
        [void]$args.Add("-avz")
        if ($DryRun) { [void]$args.Add("-n") }
        [void]$args.Add("-e")
        [void]$args.Add($sshShell)
        [void]$args.Add((ConvertTo-RsyncLocalPath -WindowsPath $localPath))
        [void]$args.Add($remoteFile)

        Write-SyncSection ("** BOOTSTRAP: {0} --> Pi" -f $name)
        Invoke-Rsync -RsyncArgs @($args) -FailMessage ("Bootstrap push failed for {0}" -f $name)
        Write-SyncDone ("* BOOTSTRAP: {0} done" -f $name)
        Write-Host ""
    }
}

# =============================================================================
# JOB 1 - MIRROR (Local --> Pi via rsync)
# =============================================================================

function Invoke-WanosRsyncMirrorJob {
    param(
        [string]$Source,
        [hashtable]$Ssh,
        [string[]]$ExcludeDirs,
        [string[]]$ExcludeFiles,
        [switch]$DryRun,
        # Match Pi helpers/wlw-sync.sh (-a --checksum --no-times --delete). P4: all repos.
        [switch]$ContentChecksum
    )

    Write-SyncJobHeader "=== MIRROR JOB (Local --> Pi via rsync/SSH) ==="

    $local = ConvertTo-RsyncLocalPath -WindowsPath $Source
    if (-not $local.EndsWith("/")) { $local = $local + "/" }
    $remote = (Get-RemoteSpec -Ssh $Ssh -RemotePath $Ssh.RemoteRoot)
    if (-not $remote.EndsWith("/")) { $remote = $remote + "/" }

    Write-SyncVerbose "Source: $local"
    Write-SyncVerbose "Dest:   $remote"

    $rsyncArgs = New-Object System.Collections.Generic.List[string]
    [void]$rsyncArgs.Add("-avz")
    if ($DryRun) { [void]$rsyncArgs.Add("-n") }
    if ($ContentChecksum) {
        # Same compare posture as helpers/wlw-sync.sh (not size+mtime).
        [void]$rsyncArgs.Add("--checksum")
        [void]$rsyncArgs.Add("--no-times")
    }
    [void]$rsyncArgs.Add("--delete")
    [void]$rsyncArgs.Add("-e")
    [void]$rsyncArgs.Add((Get-SshRsyncShellArg))

    foreach ($ex in (ConvertTo-RsyncExcludeArgs -ExcludeDirs $ExcludeDirs -ExcludeFiles $ExcludeFiles)) {
        [void]$rsyncArgs.Add($ex)
    }

    [void]$rsyncArgs.Add($local)
    [void]$rsyncArgs.Add($remote)

    Write-SyncSection "** rsync mirror Local --> Pi (see list below)"
    Invoke-Rsync -RsyncArgs @($rsyncArgs) -FailMessage "Mirror push failed"
    Write-Host ""
    Write-SyncDone "MIRROR: done"
}

# =============================================================================
# JOB 2 - STATS / PULL (Pi --> Local via rsync)
# =============================================================================

function Invoke-WanosRsyncStatsJob {
    param(
        [hashtable]$Ssh,
        [string]$StatsDest,
        [string]$RepoDest,
        [string[]]$IncludePatterns,
        [string[]]$RepoPullPatterns,
        [string[]]$SkipDirPatterns,
        [switch]$DryRun
    )

    Write-SyncJobHeader "=== STATS / PULL JOB (Pi --> Local via rsync/SSH) ==="

    Ensure-Directory -Path $StatsDest -DryRun:$DryRun
    Ensure-Directory -Path $RepoDest -DryRun:$DryRun

    $remoteRoot = $Ssh.RemoteRoot.TrimEnd("/")
    $sshShell = Get-SshRsyncShellArg
    $repoLocal = ConvertTo-RsyncLocalPath -WindowsPath $RepoDest
    if (-not $repoLocal.EndsWith("/")) { $repoLocal = $repoLocal + "/" }
    $statsLocal = ConvertTo-RsyncLocalPath -WindowsPath $StatsDest
    if (-not $statsLocal.EndsWith("/")) { $statsLocal = $statsLocal + "/" }

    # --- Repo pull: Pi wins (ignore times) ---
    $repoIndex = 0
    foreach ($name in $RepoPullPatterns) {
        $repoIndex++
        $remoteFilePath = "{0}/{1}" -f $remoteRoot, $name
        if (-not (Test-RemoteFileExists -Ssh $Ssh -RemoteFilePath $remoteFilePath)) {
            Write-Host ("* REPO{0}: skip (missing on Pi): {1}" -f $repoIndex, $name) -ForegroundColor DarkYellow
            Write-Host ""
            continue
        }
        $remoteFile = Get-RemoteSpec -Ssh $Ssh -RemotePath $remoteFilePath
        $args = New-Object System.Collections.Generic.List[string]
        [void]$args.Add("-avz")
        if ($DryRun) { [void]$args.Add("-n") }
        [void]$args.Add("--ignore-times")
        [void]$args.Add("-e")
        [void]$args.Add($sshShell)
        [void]$args.Add($remoteFile)
        [void]$args.Add($repoLocal)

        Write-SyncSection ("** REPO{0}: {1} --> {2}" -f $repoIndex, $name, $RepoDest)
        Invoke-Rsync -RsyncArgs @($args) -FailMessage ("Repo pull failed for {0}" -f $name)
        Write-SyncDone ("* REPO{0}: done" -f $repoIndex)
        Write-Host ""
    }

    # --- Telemetry pull: include-only, update (skip if local newer) ---
    $telemetryPatterns = @($IncludePatterns | Where-Object {
        -not (Test-NameMatchesAny -Name $_ -Patterns $RepoPullPatterns) -and
        $_ -ne $null -and $_.Length -gt 0
    })

    if ($telemetryPatterns.Count -eq 0) {
        Write-SyncVerbose "No telemetry patterns after removing repo-pull names"
        return
    }

    $args2 = New-Object System.Collections.Generic.List[string]
    [void]$args2.Add("-avzu")
    if ($DryRun) { [void]$args2.Add("-n") }
    [void]$args2.Add("-e")
    [void]$args2.Add($sshShell)

    foreach ($d in $SkipDirPatterns) {
        if ($d -match '[\*\?\[]') {
            [void]$args2.Add(("--exclude={0}" -f $d))
        } else {
            [void]$args2.Add(("--exclude={0}/" -f $d.TrimEnd('/', '\')))
        }
    }

    # Include directories for traversal, then named patterns, then exclude everything else.
    # One argv per flag (= form) so MSYS does not glob "*" / "*.db".
    [void]$args2.Add("--include=*/")
    foreach ($p in $telemetryPatterns) {
        [void]$args2.Add(("--include={0}" -f $p))
    }
    [void]$args2.Add("--exclude=*")
    [void]$args2.Add("--prune-empty-dirs")

    $remoteTree = (Get-RemoteSpec -Ssh $Ssh -RemotePath $remoteRoot)
    if (-not $remoteTree.EndsWith("/")) { $remoteTree = $remoteTree + "/" }
    [void]$args2.Add($remoteTree)
    [void]$args2.Add($statsLocal)

    Write-SyncSection ("** STATS: telemetry --> {0}" -f $StatsDest)
    Invoke-Rsync -RsyncArgs @($args2) -FailMessage "Stats/telemetry pull failed"
    Write-SyncDone "* STATS: done"
}

# =============================================================================
# JOB 3 - LOG PULL (Pi /var/log/wanos/wanos* --> StatsDest via rsync)
# =============================================================================

function Invoke-WanosRsyncLogPullJob {
    param(
        [hashtable]$Ssh,
        [string]$StatsDest,
        [switch]$DryRun,
        # When set, missing RemoteLogDir is a soft skip (WLW before bootstrap).
        [switch]$SkipIfRemoteDirMissing
    )

    Write-SyncJobHeader "=== LOG PULL JOB (Pi logs --> Local via rsync/SSH) ==="

    $subdir = if ($null -eq $Ssh.LocalLogSubdir) { "" } else { [string]$Ssh.LocalLogSubdir }
    $subdir = $subdir.Trim().Trim('\', '/')
    $localDir = if ([string]::IsNullOrWhiteSpace($subdir)) {
        $StatsDest
    } else {
        Join-Path $StatsDest $subdir
    }
    Ensure-Directory -Path $localDir -DryRun:$DryRun

    $remoteDir = $Ssh.RemoteLogDir.TrimEnd("/")
    if ($SkipIfRemoteDirMissing -and -not (Test-RemoteDirExists -Ssh $Ssh -RemoteDirPath $remoteDir)) {
        Write-Host ("LOG skip (missing on Pi): {0}" -f $remoteDir) -ForegroundColor DarkYellow
        $script:LastLogPullDir = $localDir
        return
    }

    $glob = [string]$Ssh.RemoteGlob
    if (-not (Test-RemoteGlobHasMatches -Ssh $Ssh -RemoteDirPath $remoteDir -Glob $glob)) {
        Write-Host ("LOG skip (no files matching {0}/{1}): empty or not yet written" -f $remoteDir, $glob) -ForegroundColor DarkYellow
        $script:LastLogPullDir = $localDir
        return
    }

    $localRsync = ConvertTo-RsyncLocalPath -WindowsPath $localDir
    if (-not $localRsync.EndsWith("/")) { $localRsync = $localRsync + "/" }

    $remoteSpec = "{0}@{1}:{2}/{3}" -f $Ssh.User, $Ssh.Host, $remoteDir, $glob

    Write-SyncVerbose "Remote: $remoteSpec"
    Write-SyncVerbose "Local:  $localRsync"

    $args = New-Object System.Collections.Generic.List[string]
    [void]$args.Add("-avz")
    if ($DryRun) { [void]$args.Add("-n") }
    [void]$args.Add("-e")
    [void]$args.Add((Get-SshRsyncShellArg))
    [void]$args.Add($remoteSpec)
    [void]$args.Add($localRsync)

    Write-SyncSection ("** rsync logs: {0} --> {1}" -f $remoteSpec, $localDir)
    Invoke-Rsync -RsyncArgs @($args) -FailMessage "Log pull failed"
    Write-SyncDone ("* LOG: done --> {0}" -f $localDir)

    # Expose last local log dir for optional logcopy
    $script:LastLogPullDir = $localDir
}

# =============================================================================
# WLW extra log pull (explicit Nginx paths + optional .log.1; skip missing / .gz)
# =============================================================================

function Invoke-WlwExtraLogPullJob {
    param(
        [hashtable]$Ssh,
        [string]$StatsDest,
        [string[]]$ExtraLogFiles,
        [switch]$DryRun
    )

    Write-SyncJobHeader "=== WLW EXTRA LOG PULL (Nginx vhost files --> Local) ==="

    $subdir = if ($null -eq $Ssh.LocalLogSubdir) { "" } else { [string]$Ssh.LocalLogSubdir }
    $subdir = $subdir.Trim().Trim('\', '/')
    $localDir = if ([string]::IsNullOrWhiteSpace($subdir)) {
        $StatsDest
    } else {
        Join-Path $StatsDest $subdir
    }
    Ensure-Directory -Path $localDir -DryRun:$DryRun

    $localRsync = ConvertTo-RsyncLocalPath -WindowsPath $localDir
    if (-not $localRsync.EndsWith("/")) { $localRsync = $localRsync + "/" }

    if ($null -eq $ExtraLogFiles -or $ExtraLogFiles.Count -eq 0) {
        Write-Host "WLW EXTRA LOG: no [WlwExtraLogFiles] entries" -ForegroundColor DarkYellow
        return
    }

    foreach ($remotePath in $ExtraLogFiles) {
        $path = [string]$remotePath
        if ([string]::IsNullOrWhiteSpace($path)) { continue }
        $path = $path.Trim()
        # Skip compressed archives by policy (v1)
        if ($path -like "*.gz") {
            Write-SyncVerbose ("Skip .gz (policy): {0}" -f $path)
            continue
        }

        $candidates = @($path)
        # Uncompressed rotated sibling: access.log.1 / error.log.1
        if ($path -match '\.log$') {
            $candidates += ($path + ".1")
        }

        foreach ($candidate in $candidates) {
            if (-not (Test-RemoteFileExists -Ssh $Ssh -RemoteFilePath $candidate)) {
                Write-Host ("WLW EXTRA LOG skip (missing): {0}" -f $candidate) -ForegroundColor DarkYellow
                continue
            }

            $remoteSpec = "{0}@{1}:{2}" -f $Ssh.User, $Ssh.Host, $candidate
            $args = New-Object System.Collections.Generic.List[string]
            [void]$args.Add("-avz")
            if ($DryRun) { [void]$args.Add("-n") }
            [void]$args.Add("-e")
            [void]$args.Add((Get-SshRsyncShellArg))
            [void]$args.Add($remoteSpec)
            [void]$args.Add($localRsync)

            Write-SyncSection ("** rsync extra log: {0} --> {1}" -f $remoteSpec, $localDir)
            Invoke-Rsync -RsyncArgs @($args) -FailMessage ("WLW extra log pull failed for {0}" -f $candidate)
        }
    }

    Write-SyncDone ("* WLW EXTRA LOG: done --> {0}" -f $localDir)
    $script:LastLogPullDir = $localDir
}

function Invoke-WlwSqlitePullJob {
    param(
        [hashtable]$Ssh,
        [string]$StatsDest,
        [string[]]$SqliteFiles,
        [switch]$DryRun
    )

    Write-SyncJobHeader "=== WLW STATE PULL (Pi /var/lib/wlw --> Local state/) ==="

    $subdir = if ($null -eq $Ssh.LocalLogSubdir) { "" } else { [string]$Ssh.LocalLogSubdir }
    $subdir = $subdir.Trim().Trim('\', '/')
    $baseDir = if ([string]::IsNullOrWhiteSpace($subdir)) {
        $StatsDest
    } else {
        Join-Path $StatsDest $subdir
    }
    $localDir = Join-Path $baseDir "state"
    Ensure-Directory -Path $localDir -DryRun:$DryRun

    $localRsync = ConvertTo-RsyncLocalPath -WindowsPath $localDir
    if (-not $localRsync.EndsWith("/")) { $localRsync = $localRsync + "/" }

    if ($null -eq $SqliteFiles -or $SqliteFiles.Count -eq 0) {
        Write-Host "WLW STATE: no [WlwSqlitePullFiles] entries" -ForegroundColor DarkYellow
        return
    }

    # Expand globs (budget*.sql / budget*.zip / budget/*.sqlite / budget/*.json) to concrete paths.
    $resolved = New-Object System.Collections.Generic.List[string]
    foreach ($remotePath in $SqliteFiles) {
        $path = [string]$remotePath
        if ([string]::IsNullOrWhiteSpace($path)) { continue }
        $path = $path.Trim()
        if ($path -like "*.env*" -or $path.EndsWith("/.env") -or $path.EndsWith("\.env")) {
            Write-Host ("WLW STATE skip (refused .env): {0}" -f $path) -ForegroundColor Red
            continue
        }
        if ($path.Contains("*") -or $path.Contains("?")) {
            $matches = @(Get-RemoteGlobFiles -Ssh $Ssh -RemoteGlobPath $path)
            if ($matches.Count -eq 0) {
                Write-Host ("WLW STATE skip (no glob matches): {0}" -f $path) -ForegroundColor DarkYellow
                continue
            }
            foreach ($m in $matches) {
                [void]$resolved.Add($m)
            }
            continue
        }
        [void]$resolved.Add($path)
    }

    # P3: normal = list only when something actually transferred; verbose = every path header.
    $transferredCount = 0
    foreach ($remotePath in $resolved) {
        $path = [string]$remotePath
        if ([string]::IsNullOrWhiteSpace($path)) { continue }
        $path = $path.Trim()
        if ($path -like "*.env*" -or $path.EndsWith("/.env") -or $path.EndsWith("\.env")) {
            Write-Host ("WLW STATE skip (refused .env): {0}" -f $path) -ForegroundColor Red
            continue
        }
        # Allowed: live DBs, SQL dumps, budget zip archives, JSON credentials - never .env.
        $isSqlite = $path -like "*.sqlite"
        $isSqlDump = ($path -like "*.sql") -and (-not $isSqlite)
        $isZip = $path -like "*.zip"
        $isJson = $path -like "*.json"
        if (-not $isSqlite -and -not $isSqlDump -and -not $isZip -and -not $isJson) {
            Write-Host ("WLW STATE skip (not .sqlite/.sql/.zip/.json): {0}" -f $path) -ForegroundColor DarkYellow
            continue
        }

        if (-not (Test-RemoteFileExists -Ssh $Ssh -RemoteFilePath $path)) {
            Write-Host ("WLW STATE skip (missing): {0}" -f $path) -ForegroundColor DarkYellow
            continue
        }

        $remoteSpec = "{0}@{1}:{2}" -f $Ssh.User, $Ssh.Host, $path
        $args = New-Object System.Collections.Generic.List[string]
        [void]$args.Add("-avz")
        if ($DryRun) { [void]$args.Add("-n") }
        [void]$args.Add("-e")
        [void]$args.Add((Get-SshRsyncShellArg))
        [void]$args.Add($remoteSpec)
        [void]$args.Add($localRsync)

        $header = ("** rsync state: {0} --> {1}" -f $remoteSpec, $localDir)
        if ($script:VerboseSync) {
            Write-SyncSection $header
        }
        $lines = @(Invoke-Rsync -RsyncArgs @($args) -FailMessage ("WLW state pull failed for {0}" -f $path) -CaptureOnly)
        # Real transfer = rsync named this leaf (ignore blank / unrelated stderr crumbs).
        $leaf = Split-Path -Path $path -Leaf
        $named = @($lines | Where-Object {
            $t = ([string]$_).Trim()
            (-not [string]::IsNullOrWhiteSpace($t)) -and (
                ($t -eq $leaf) -or $t.EndsWith("/" + $leaf) -or $t.EndsWith("\" + $leaf)
            )
        })
        if ($named.Count -gt 0) {
            $transferredCount += 1
            if (-not $script:VerboseSync) {
                Write-SyncSection $header
            }
            foreach ($line in $named) {
                Write-SyncFileLine -Line $line
            }
        } elseif ($script:VerboseSync) {
            Write-SyncVerbose ("(no transfer): {0}" -f $path)
            foreach ($line in $lines) {
                Write-SyncVerbose ("  rsync out: {0}" -f $line)
            }
        }
    }

    Write-SyncDone ("* WLW STATE: done ({0} transferred) --> {1}" -f $transferredCount, $localDir)
}

function Invoke-WlwLogPullJobs {
    param(
        [hashtable]$Ssh,
        [string]$StatsDest,
        [string[]]$ExtraLogFiles,
        [string[]]$SqliteFiles,
        [switch]$DryRun
    )

    Invoke-WanosRsyncLogPullJob `
        -Ssh $Ssh `
        -StatsDest $StatsDest `
        -DryRun:$DryRun `
        -SkipIfRemoteDirMissing
    Write-Host ""
    Invoke-WlwExtraLogPullJob `
        -Ssh $Ssh `
        -StatsDest $StatsDest `
        -ExtraLogFiles $ExtraLogFiles `
        -DryRun:$DryRun
    Write-Host ""
    Invoke-WlwSqlitePullJob `
        -Ssh $Ssh `
        -StatsDest $StatsDest `
        -SqliteFiles $SqliteFiles `
        -DryRun:$DryRun
}

function Copy-WlwLogSnapshots {
    param(
        [string]$SourceDir,
        [string]$DestDir,
        [switch]$DryRun
    )

    # App/bridge + Nginx vhost names (flat under StatsDest\wlw)
    Copy-WanosLogSnapshot -SourceDir $SourceDir -DestDir $DestDir -NameGlob "wlw*" -DryRun:$DryRun
    Write-Host ""
    Copy-WanosLogSnapshot -SourceDir $SourceDir -DestDir $DestDir -NameGlob "hofmans.synology.me.*" -DryRun:$DryRun
}

# =============================================================================
# JOB 4 - SESSIONLOG PULL (Pi RemoteRoot/sessionlog/* --> StatsDest flat) [main Pi]
# =============================================================================

function Invoke-WanosRsyncSessionLogPullJob {
    param(
        [hashtable]$Ssh,
        [string]$StatsDest,
        [switch]$DryRun
    )

    Write-SyncJobHeader "=== SESSIONLOG PULL (Pi sessionlog/* --> Local via rsync/SSH) ==="

    Ensure-Directory -Path $StatsDest -DryRun:$DryRun

    $remoteDir = "{0}/sessionlog" -f $Ssh.RemoteRoot.TrimEnd("/")
    if (-not (Test-RemoteDirExists -Ssh $Ssh -RemoteDirPath $remoteDir)) {
        Write-Host ("SESSIONLOG skip (missing on Pi): {0}" -f $remoteDir) -ForegroundColor DarkYellow
        $script:LastSessionLogPullDir = $StatsDest
        return
    }

    $localRsync = ConvertTo-RsyncLocalPath -WindowsPath $StatsDest
    if (-not $localRsync.EndsWith("/")) { $localRsync = $localRsync + "/" }

    # Trailing slash on remote: copy contents into StatsDest (flat), not a nested sessionlog/
    $remoteSpec = "{0}@{1}:{2}/" -f $Ssh.User, $Ssh.Host, $remoteDir

    Write-SyncVerbose "Remote: $remoteSpec"
    Write-SyncVerbose "Local:  $localRsync"

    $args = New-Object System.Collections.Generic.List[string]
    [void]$args.Add("-avz")
    if ($DryRun) { [void]$args.Add("-n") }
    [void]$args.Add("-e")
    [void]$args.Add((Get-SshRsyncShellArg))
    [void]$args.Add($remoteSpec)
    [void]$args.Add($localRsync)

    Write-SyncSection ("** rsync sessionlog: {0} --> {1}" -f $remoteSpec, $StatsDest)
    Invoke-Rsync -RsyncArgs @($args) -FailMessage "Sessionlog pull failed"
    Write-SyncDone ("* SESSIONLOG: done --> {0}" -f $StatsDest)

    $script:LastSessionLogPullDir = $StatsDest
}

# =============================================================================
# LOGCOPY (OneDrive pull dir --> git docs\logs)
# Always after log pull for mode run / mode logcopy; optional dry-run with test -LogCopy
# =============================================================================

function Copy-WanosLogSnapshot {
    param(
        [string]$SourceDir,
        [string]$DestDir,
        [string]$NameGlob = "wanos*",
        [switch]$DryRun
    )

    Write-SyncJobHeader ("=== LOGCOPY ({0} --> {1}) [glob {2}] ===" -f $SourceDir, $DestDir, $NameGlob)

    if (-not (Test-Path -LiteralPath $SourceDir)) {
        Write-Host ("LOGCOPY skip (source missing): {0}" -f $SourceDir) -ForegroundColor DarkYellow
        return
    }

    Ensure-Directory -Path $DestDir -DryRun:$DryRun
    if ($DryRun -and -not (Test-Path -LiteralPath $DestDir)) {
        Write-Host "[DRY] Dest missing - listing would-copy only" -ForegroundColor DarkYellow
    }

    $files = @(Get-ChildItem -LiteralPath $SourceDir -File -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -like $NameGlob })

    if ($files.Count -eq 0) {
        Write-Host ("LOGCOPY: no files matching {0} in {1}" -f $NameGlob, $SourceDir) -ForegroundColor DarkYellow
        return
    }

    # P3: normal = count + done only; verbose = per-file LogCopy lines (main / lcd / wlw).
    $copiedCount = 0
    foreach ($f in $files) {
        $destPath = Join-Path $DestDir $f.Name
        if ($DryRun) {
            $copiedCount++
            if ($script:VerboseSync) {
                Write-SyncFileLine -Line ("[DRY] LogCopy: {0}" -f $f.Name)
            }
        } else {
            try {
                Copy-Item -LiteralPath $f.FullName -Destination $destPath -Force -ErrorAction Stop
                $copiedCount++
                if ($script:VerboseSync) {
                    Write-SyncFileLine -Line ("LogCopy: {0}" -f $f.Name)
                }
            } catch {
                # Locked / in-use dest (or other copy failure): warn and continue
                $reason = $_.Exception.Message
                if ($_.Exception.InnerException) {
                    $reason = $_.Exception.InnerException.Message
                }
                Write-Host ("LOGCOPY warn (skipped): {0} - {1}" -f $f.Name, $reason) -ForegroundColor Red
            }
        }
    }
    Write-Host ("LOGCOPY: {0} files" -f $copiedCount) -ForegroundColor Yellow
    Write-SyncDone ("* LOGCOPY: done --> {0}" -f $DestDir)
}

function Copy-WanosMainLogSnapshots {
    param(
        [string]$SourceDir,
        [string]$DestDir,
        [switch]$DryRun
    )

    # App syslog captures + sauna session CSVs + sauna_sessions.db (flat under StatsDest on main)
    Copy-WanosLogSnapshot -SourceDir $SourceDir -DestDir $DestDir -NameGlob "wanos*" -DryRun:$DryRun
    Write-Host ""
    Copy-WanosLogSnapshot -SourceDir $SourceDir -DestDir $DestDir -NameGlob "sauna_session_*.csv" -DryRun:$DryRun
    Write-Host ""
    Copy-WanosLogSnapshot -SourceDir $SourceDir -DestDir $DestDir -NameGlob "sauna_sessions.db" -DryRun:$DryRun
}

# =============================================================================
# VALIDATION + DISPATCH
# =============================================================================

# Mode banner is printed by wanos-sync.bat; keep only in verbose when run via .ps1 alone
Write-SyncVerbose "Mode: $Mode"
Write-SyncVerbose "Timestamp: $(Get-Date)"
Write-SyncVerbose ""

$repoSwitches = 0
if ($Wanos) { $repoSwitches++ }
if ($Lcd) { $repoSwitches++ }
if ($Wlw) { $repoSwitches++ }
if ($Mode -eq "codeimport") {
    if ($repoSwitches -ne 0) {
        Write-Error "Mode codeimport does not take -Wanos, -Wlw, or -Lcd."
        exit 14
    }
} elseif ($repoSwitches -ne 1) {
    Write-Error "Repo switch required. Pass exactly one of -Wanos, -Wlw, or -Lcd."
    exit 14
}

if ($Direction -ne "both" -and $Mode -notin @("test", "run")) {
    Write-Error "Switch -Direction can only be used with mode test or run."
    exit 14
}

if ($LogCopy -and -not $DoPull -and $Mode -ne "logcopy") {
    Write-Error "Switch -LogCopy cannot be used when pull is disabled (mode $Mode, direction $Direction)."
    exit 14
}

Assert-PathExists -Path $MirrorSource -Description "Mirror source (repo)" -ExitCode 11

if ($Lcd) {
    Assert-PathExists -Path $LcdMirrorSource -Description "LCD mirror source (_lcd-agent)" -ExitCode 12
}

if ($Wlw) {
    Assert-PathExists -Path $WlwMirrorSource -Description "WLW mirror source (be90webserver)" -ExitCode 12
}

if ($Mode -eq "codeimport") {
    if ([string]::IsNullOrWhiteSpace($CodeImportPath)) {
        Write-Error "Mode codeimport requires -CodeImportPath <windows-folder>. Example: -CodeImportPath C:\data\git\wanos\code-import"
        exit 13
    }
    Ensure-Directory -Path $CodeImportPath -DryRun:($false)
}

if ($Mode -eq "diff") {
    if ([string]::IsNullOrWhiteSpace($DiffFile)) {
        Write-Error "Mode diff requires -DiffFile <repo-relative-path>. Example: -DiffFile automations.auto.yaml"
        exit 13
    }

    Assert-SshAvailable

    if ($Wlw) {
        $diffSsh = $WlwPiSsh
        $diffLocalRoot = $WlwMirrorSource
    } elseif ($Lcd) {
        $diffSsh = $LcdPiSsh
        $diffLocalRoot = $LcdMirrorSource
    } else {
        $diffSsh = $PiSsh
        $diffLocalRoot = $MirrorSource
    }

    Write-Host ""
    $diffExit = Invoke-WanosFileDiff `
        -RelativePath $DiffFile `
        -LocalRoot $diffLocalRoot `
        -Ssh $diffSsh
    Write-Host ""
    exit $diffExit
}

# Normalization dirs: one mirror root per repo word (recursive). codeimport = main tree.
$NormalizeDirs = @()
if ($Lcd) {
    $NormalizeDirs = @($LcdMirrorSource)
} elseif ($Wlw) {
    $NormalizeDirs = @($WlwMirrorSource)
} else {
    $NormalizeDirs = @($MirrorSource)
}

# LF normalize on test/run/push (all repos) and codeimport — same as former WLW test preview.
if (($DoPush -and ($Mode -in @("run", "push", "test"))) -or $Mode -eq "codeimport") {
    foreach ($dir in $NormalizeDirs) {
        Assert-PathExists -Path $dir -Description "Normalization source directory" -ExitCode 15
    }
}

$script:DryRun = ($Mode -eq "test")
$DryRun = $script:DryRun
$script:LastLogPullDir = $null
$script:LastSessionLogPullDir = $null

if ($Mode -ne "codeimport" -and $Mode -ne "diff") {
    Assert-RsyncAvailable
    if ($DoPull -or $Mode -eq "logcopy") {
        Ensure-Directory -Path $StatsDest -DryRun:$DryRun
    }
}

# Normalize CRLF-->LF before mirror writes. logcopy skips normalize.
# P4: one config-backed set for wanos + lcd + wlw; test dry-runs preview (no write).
# Skip [MirrorExclude*] paths (e.g. docs/logs CSVs rewritten by logcopy).
if (($DoPush -and ($Mode -in @("run", "push", "test"))) -or $Mode -eq "codeimport") {
    Normalize-LfDeployText `
        -Dirs $NormalizeDirs `
        -Extensions $LfNormalizeExtensions `
        -Basenames $LfNormalizeBasenames `
        -ExcludeDirs $MirrorExcludeDirs `
        -ExcludeFiles $MirrorExcludeFiles `
        -Recurse
}

if ($Mode -eq "codeimport") {
    Invoke-WanosLocalMirrorJob `
        -Source $MirrorSource `
        -Dest $CodeImportPath `
        -ExcludeDirs $MirrorExcludeDirs `
        -ExcludeFiles $MirrorExcludeFiles `
        -DryRun:$false
} elseif ($Mode -eq "logcopy") {
    # Log pull + sessionlog pull (main) + git docs\logs only (no mirror / stats / normalize)
    Write-Host ""
    if ($Lcd) {
        Invoke-WanosRsyncLogPullJob `
            -Ssh $LcdPiSsh `
            -StatsDest $StatsDest `
            -DryRun:$false
        Write-Host ""
        $logSrc = if ($script:LastLogPullDir) { $script:LastLogPullDir } else {
            Join-Path $StatsDest ([string]$LcdPiSsh.LocalLogSubdir)
        }
        Copy-WanosLogSnapshot `
            -SourceDir $logSrc `
            -DestDir $GitLogCopyDestLcd `
            -DryRun:$false
    } elseif ($Wlw) {
        Invoke-WlwLogPullJobs `
            -Ssh $WlwPiSsh `
            -StatsDest $StatsDest `
            -ExtraLogFiles $WlwExtraLogFiles `
            -SqliteFiles $WlwSqlitePullFiles `
            -DryRun:$false
        Write-Host ""
        $logSrc = if ($script:LastLogPullDir) { $script:LastLogPullDir } else {
            Join-Path $StatsDest ([string]$WlwPiSsh.LocalLogSubdir)
        }
        Copy-WlwLogSnapshots `
            -SourceDir $logSrc `
            -DestDir $GitLogCopyDestWlw `
            -DryRun:$false
    } else {
        Invoke-WanosRsyncLogPullJob `
            -Ssh $PiSsh `
            -StatsDest $StatsDest `
            -DryRun:$false
        Write-Host ""
        Invoke-WanosRsyncSessionLogPullJob `
            -Ssh $PiSsh `
            -StatsDest $StatsDest `
            -DryRun:$false
        Write-Host ""
        $logSrc = if ($script:LastLogPullDir) { $script:LastLogPullDir } else { $StatsDest }
        Copy-WanosMainLogSnapshots `
            -SourceDir $logSrc `
            -DestDir $GitLogCopyDestMain `
            -DryRun:$false
    }
} elseif ($Lcd) {
    if ($DoPush) {
        Write-Host ""
        Invoke-WanosRsyncMirrorJob `
            -Source $LcdMirrorSource `
            -Ssh $LcdPiSsh `
            -ExcludeDirs $MirrorExcludeDirs `
            -ExcludeFiles $MirrorExcludeFiles `
            -ContentChecksum `
            -DryRun:$DryRun
    }
    if ($DoPull) {
        Write-Host ""
        Invoke-WanosRsyncLogPullJob `
            -Ssh $LcdPiSsh `
            -StatsDest $StatsDest `
            -DryRun:$DryRun

        if ($LogCopy) {
            Write-Host ""
            $logSrc = if ($script:LastLogPullDir) { $script:LastLogPullDir } else {
                Join-Path $StatsDest ([string]$LcdPiSsh.LocalLogSubdir)
            }
            Copy-WanosLogSnapshot `
                -SourceDir $logSrc `
                -DestDir $GitLogCopyDestLcd `
                -DryRun:$DryRun
        }
    }
} elseif ($Wlw) {
    if ($DoPush) {
        Write-Host ""
        Invoke-WanosRsyncMirrorJob `
            -Source $WlwMirrorSource `
            -Ssh $WlwPiSsh `
            -ExcludeDirs $MirrorExcludeDirs `
            -ExcludeFiles $MirrorExcludeFiles `
            -ContentChecksum `
            -DryRun:$DryRun
    }
    if ($DoPull) {
        Write-Host ""
        Invoke-WlwLogPullJobs `
            -Ssh $WlwPiSsh `
            -StatsDest $StatsDest `
            -ExtraLogFiles $WlwExtraLogFiles `
            -SqliteFiles $WlwSqlitePullFiles `
            -DryRun:$DryRun

        if ($LogCopy) {
            Write-Host ""
            $logSrc = if ($script:LastLogPullDir) { $script:LastLogPullDir } else {
                Join-Path $StatsDest ([string]$WlwPiSsh.LocalLogSubdir)
            }
            Copy-WlwLogSnapshots `
                -SourceDir $logSrc `
                -DestDir $GitLogCopyDestWlw `
                -DryRun:$DryRun
        }
    }
} else {
    # WanOS main Pi
    if ($DoPush) {
        Invoke-WanosBootstrapPushJob `
            -Source $MirrorSource `
            -Ssh $PiSsh `
            -BootstrapFiles $MirrorBootstrapFiles `
            -DryRun:$DryRun

        Write-Host ""
        Invoke-WanosRsyncMirrorJob `
            -Source $MirrorSource `
            -Ssh $PiSsh `
            -ExcludeDirs $MirrorExcludeDirs `
            -ExcludeFiles $MirrorExcludeFiles `
            -ContentChecksum `
            -DryRun:$DryRun
    }
    if ($DoPull) {
        Write-Host ""
        Invoke-WanosRsyncStatsJob `
            -Ssh $PiSsh `
            -StatsDest $StatsDest `
            -RepoDest $MirrorSource `
            -IncludePatterns $StatsInclude `
            -RepoPullPatterns $StatsRepoPull `
            -SkipDirPatterns $MirrorExcludeDirs `
            -DryRun:$DryRun

        Write-Host ""
        Invoke-WanosRsyncLogPullJob `
            -Ssh $PiSsh `
            -StatsDest $StatsDest `
            -DryRun:$DryRun

        Write-Host ""
        Invoke-WanosRsyncSessionLogPullJob `
            -Ssh $PiSsh `
            -StatsDest $StatsDest `
            -DryRun:$DryRun

        if ($LogCopy) {
            Write-Host ""
            $logSrc = if ($script:LastLogPullDir) { $script:LastLogPullDir } else { $StatsDest }
            Copy-WanosMainLogSnapshots `
                -SourceDir $logSrc `
                -DestDir $GitLogCopyDestMain `
                -DryRun:$DryRun
        }
    }
}

Write-Host ""
Write-SyncDone "--> All done."